"""Opt-in loading of trusted locally generated synthetic demo pipelines only."""
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import pickle

from ..config import PROJECT_ROOT
from ..constants import CROPS, FACTOR_KEYS
from ..errors import AssessmentError
from ..gis import checksum
from .mock import MockCropModels, MODEL_PATH

TRAINED_MOCK_ROOT = PROJECT_ROOT / "models/mock/generated"


class TrainedMockCropModels:
    def __init__(self, directory):
        try:
            import joblib
            root = (PROJECT_ROOT / directory).resolve()
            if not root.is_relative_to(TRAINED_MOCK_ROOT.resolve()) or root == TRAINED_MOCK_ROOT.resolve():
                raise ValueError("Bundle must be under models/mock/generated/")
            raw = (root / "bundle.json").read_bytes()
            bundle = json.loads(raw)
            self.reference = MockCropModels()
            if (bundle["schema_version"] != 1 or not isinstance(bundle["version"], str) or not bundle["version"]
                    or bundle["kind"] != "synthetic_trained_mock" or bundle["training_scope"] != "synthetic_demo_only"
                    or bundle["simulated"] is not True or bundle["trained"] is not True
                    or bundle["agriculturally_validated"] is not False or bundle["production_activation"] is not False
                    or bundle["feature_order"] != list(FACTOR_KEYS) or bundle["units"] != self.reference.spec["units"]
                    or bundle["fixture_sha256"] != checksum(MODEL_PATH)
                    or set(bundle["selected"]) != {crop[0] for crop in CROPS}):
                raise ValueError("Incompatible synthetic mock bundle")
            for package in ("numpy", "scikit-learn", "joblib", "scipy"):
                if bundle["versions"][package] != version(package):
                    raise ValueError("Demo dependency version changed; regenerate the bundle")
            for name, expected in bundle["artifacts"].items():
                path = (root / name).resolve()
                if not path.is_relative_to(root) or checksum(path) != expected:
                    raise ValueError("Demo artifact integrity failure")
            if "fixture_spec.json" not in bundle["artifacts"]:
                raise ValueError("Demo rules are not checksum covered")
            fixture = json.loads((root / "fixture_spec.json").read_text(encoding="utf-8"))
            self.widths = fixture["numeric_half_widths"]
            if (fixture["scope"] != "synthetic_demo_only" or fixture["spec"] != self.reference.spec
                    or len(self.widths) != 5 or any(type(value) not in (int, float) or not math.isfinite(value) or value <= 0 for value in self.widths)):
                raise ValueError("Invalid fictional demo rules")
            self.pipelines = {}
            for crop, item in bundle["selected"].items():
                # Server-local configuration only. No request can select a pickle path.
                if (item["file"] != f"{crop}.joblib" or item["file"] not in bundle["artifacts"]
                        or item["algorithm"] not in ("random_forest", "svm", "gradient_boosting")):
                    raise ValueError("Invalid selected demo model path")
                pipeline = joblib.load(root / item["file"])
                if pipeline.n_features_in_ != len(FACTOR_KEYS) or set(pipeline.classes_) != {0, 1}:
                    raise ValueError("Invalid classifier feature/classes schema")
                self.pipelines[crop] = pipeline
        except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError, EOFError, pickle.UnpicklingError):
            raise AssessmentError("mock_model_unavailable", "The configured synthetic demo bundle is unavailable or incompatible. Regenerate it with the research dependencies; no fallback was used.", 503) from None
        self.bundle = bundle
        self.version = bundle["version"] + "-" + hashlib.sha256(raw).hexdigest()[:16]

    def predict(self, crop, factors):
        _, comparisons, _ = self.reference.predict(crop, factors)
        expected = self.reference.spec["crops"][crop]["expected"]
        for index, (comparison, target, width) in enumerate(zip(comparisons, expected[:-1], self.widths)):
            comparison["requirement"] = f"Fictional synthetic-training reference only: {target} ± {width}"
            comparison["operator"] = "demo_synthetic_range"
            if comparison["state"] != "unavailable":
                comparison["state"] = "match" if abs(factors[index]["value"] - target) <= width else "fail"
        missing = any(item["state"] == "unavailable" for item in comparisons)
        reference_status = ("insufficient_data" if missing else
                            "fails_one_or_more" if any(item["state"] == "fail" for item in comparisons) else "meets_all")
        prediction = None
        if not missing:
            try:
                import numpy as np
                result = self.pipelines[crop].predict(np.array([[item["value"] for item in factors]], dtype=object))[0]
                if result not in (0, 1):
                    raise ValueError("Unknown demo class")
                prediction = "meets_all" if result == 1 else "fails_one_or_more"
            except (ValueError, TypeError, AttributeError):
                raise AssessmentError("mock_model_unavailable", "The synthetic demo prediction could not be computed.", 503) from None
        return prediction or "insufficient_data", comparisons, {
            "available": True, "version": self.version + "/" + crop, "kind": "synthetic_trained_mock",
            "simulated": True, "trained": True, "training_scope": "synthetic_demo_only",
            "agriculturally_validated": False, "algorithm": self.bundle["selected"][crop]["algorithm"],
            "prediction": prediction, "reference_status": reference_status,
            "agrees_with_demo_reference": prediction == reference_status if prediction is not None else None,
        }
