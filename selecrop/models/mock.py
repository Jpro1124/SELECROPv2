"""Versioned placeholder predictions; never trained or used with real GIS values."""
import hashlib
import json
import math
from pathlib import Path

from ..constants import CROPS, FACTOR_KEYS
from ..errors import AssessmentError

MODEL_PATH = Path(__file__).resolve().parents[2] / "models/mock/crop_models.json"


class MockCropModels:
    def __init__(self):
        try:
            raw = MODEL_PATH.read_bytes()
            self.spec = json.loads(raw)
            if (not isinstance(self.spec, dict) or self.spec.get("simulated") is not True or self.spec.get("trained") is not False
                    or self.spec.get("kind") != "deterministic_fixture_model"
                    or self.spec.get("feature_order") != list(FACTOR_KEYS)
                    or set(self.spec.get("units", {})) != set(FACTOR_KEYS)
                    or set(self.spec.get("crops", {})) != {crop[0] for crop in CROPS}
                    or not isinstance(self.spec.get("version"), str) or not self.spec["version"]
                    or any(not isinstance(item, dict) or not isinstance(item.get("expected"), list)
                           or len(item["expected"]) != len(FACTOR_KEYS)
                           or any(type(value) not in (int, float) or not math.isfinite(value) for value in item["expected"][:-1])
                           or not isinstance(item["expected"][-1], str) or not item["expected"][-1]
                           for item in self.spec["crops"].values())):
                raise ValueError("Invalid mock model definition")
        except (OSError, ValueError, KeyError, TypeError):
            raise AssessmentError("mock_model_unavailable", "The temporary mock model is unavailable. Real inference has not been activated.", 503) from None
        self.version = self.spec["version"] + "-" + hashlib.sha256(raw).hexdigest()[:16]

    def predict(self, crop, factors):
        """Fictional exact-match model with required-missing precedence, no probabilities."""
        if len(factors) != len(FACTOR_KEYS) or [item["key"] for item in factors] != list(FACTOR_KEYS):
            raise AssessmentError("mock_model_unavailable", "Mock features do not match the temporary model schema.", 503)
        expected = self.spec["crops"][crop]["expected"]
        comparisons = []
        for factor, target in zip(factors, expected):
            if factor["unit"] != self.spec["units"][factor["key"]]:
                raise AssessmentError("mock_model_unavailable", "Mock feature units do not match the temporary model schema.", 503)
            state = ("unavailable" if not factor["available"] or factor["value"] is None else
                     "match" if type(factor["value"]) is type(target) and factor["value"] == target else "fail")
            comparisons.append({"key": factor["key"], "label": factor["label"], "value": factor["value"],
                                "unit": factor["unit"], "requirement": f"Fictional mock model check: equals {target}",
                                "operator": "demo_equals", "state": state, "source": factor["source"]})
        status = ("insufficient_data" if any(item["state"] == "unavailable" for item in comparisons) else
                  "fails_one_or_more" if any(item["state"] == "fail" for item in comparisons) else "meets_all")
        model = {"available": True, "version": self.version + "/" + crop, "kind": self.spec["kind"],
                 "simulated": True, "trained": False,
                 "prediction": None if status == "insufficient_data" else status}
        return status, comparisons, model
