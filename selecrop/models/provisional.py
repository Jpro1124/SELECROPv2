"""Locally selected provisional real-data models; no agricultural approval claim."""
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import pickle

from ..config import PROJECT_ROOT
from ..constants import CROPS, FACTOR_KEYS
from ..errors import AssessmentError
from ..gis import checksum
from .provisional_rules import validate, label, describe


class ProvisionalModels:
    def __init__(self, registry, release, directory, expected_hash=None):
        try:
            root = (PROJECT_ROOT / directory).resolve()
            allowed = PROJECT_ROOT / "models/provisional"
            if not root.is_relative_to(allowed) or root == allowed:
                raise ValueError("Use a trusted local provisional bundle")
            raw = (root / "bundle.json").read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            if expected_hash and digest != expected_hash:
                raise ValueError("Selected provisional bundle changed")
            spec = json.loads(raw)
            if (spec["schema_version"] != 1 or spec["kind"] != "provisional_real_rule_agreement"
                    or spec["simulated"] is not False or spec["expert_reviewed"] is not False or spec["production_activation"] is not False
                    or spec["feature_order"] != list(FACTOR_KEYS) or not isinstance(spec["version"], str)
                    or set(spec["selected"]) != {crop[0] for crop in CROPS}):
                raise ValueError("Invalid provisional model metadata")
            for name, expected in spec["artifacts"].items():
                target = (root / name).resolve()
                if not target.is_relative_to(root) or checksum(target) != expected:
                    raise ValueError("Provisional model artifact integrity failed")
            for name in ("criteria.json", "sources.json", "evaluation.json", "spatial_validation.json"):
                if name not in spec["artifacts"]:
                    raise ValueError("Required metadata lacks an integrity receipt")
            criteria = json.loads((root / "criteria.json").read_text(encoding="utf-8"))
            validate(criteria)
            if criteria["version"] != spec["criteria_version"]:
                raise ValueError("Criteria identity mismatch")
            for key in (*FACTOR_KEYS, "boundary"):
                entry = registry.layer(key, release)
                if entry["status"] != "validated" or entry["checksum"] != spec["source_hashes"][key] or checksum(entry["path"]) != entry["checksum"]:
                    raise ValueError("Model and pinned environmental sources differ")
            for package in ("scikit-learn", "numpy", "joblib", "scipy"):
                if version(package) != spec["versions"][package]:
                    raise ValueError("Model dependency versions differ; rebuild the provisional bundle")
            import joblib
            pipelines = {}
            for crop, item in spec["selected"].items():
                if item["status"] == "not_evaluable":
                    if item["file"] is not None or item["algorithm"] is not None or not item["reason"]:
                        raise ValueError("Invalid unavailable crop model")
                    continue
                if (item["status"] != "evaluated" or item["algorithm"] not in ("random_forest", "svm", "gradient_boosting")
                        or item["file"] != crop + ".joblib" or item["file"] not in spec["artifacts"]):
                    raise ValueError("Invalid selected model artifact")
                pipeline = joblib.load(root / item["file"])
                if pipeline.n_features_in_ != len(FACTOR_KEYS) or set(pipeline.classes_) != {0, 1}:
                    raise ValueError("Invalid fitted model schema")
                pipelines[crop] = pipeline
        except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError, pickle.UnpicklingError, EOFError):
            raise AssessmentError("provisional_configuration_error", "The selected provisional model/criteria bundle is unavailable, changed or incompatible with this environmental release.", 503) from None
        self.spec, self.criteria, self.pipelines = spec, criteria, pipelines
        self.digest = digest
        self.version = spec["version"] + "-" + digest[:16]

    def assess(self, data, payload, assess):
        if "criteria_version" in payload and payload["criteria_version"] != self.criteria["version"]:
            raise AssessmentError("refresh_required", "The provisional criteria changed. Reload the environmental profile.", 409)
        if "model_bundle_version" in payload and payload["model_bundle_version"] != self.version:
            raise AssessmentError("refresh_required", "The provisional model bundle changed. Reload the environmental profile.", 409)
        data.update(provisional=True, configuration_state="provisional_rule_agreement", values_simulated=False, results_simulated=False,
                    warning="Real environmental data. Current crop requirements and rule-agreement models are provisional and have not been agriculturally validated.",
                    recommendation={"method": "provisional_rules_and_classifiers", "available": bool(self.pipelines), "status": "provisional",
                                    "criteria_role": "unvalidated_user_requirements", "policy": "Only crops passing every required rule and the selected classifier are listed; rule and model states are shown separately."})
        data["versions"].update(criteria=self.criteria["version"], model_bundle=self.version,
                                 models={crop: self.version + "/" + crop if crop in self.pipelines else None for crop, _, _ in CROPS})
        if not assess:
            return data
        row = {factor["key"]: factor["value"] for factor in data["factors"]}
        row.update({factor["key"] + "_missing_reason": factor["missing_reason"] for factor in data["factors"]})
        for crop, name, scientific in CROPS:
            state, states = label(row, self.criteria, crop)
            prediction = None
            probabilities = None
            predicted_class_probability = None
            probability_reason = "No selected classifier" if crop not in self.pipelines else "Required environmental data are missing"
            info = self.spec["selected"][crop]
            if state != "insufficient_data" and crop in self.pipelines:
                try:
                    import numpy as np
                    features = np.array([[row[key] for key in FACTOR_KEYS]], dtype=object)
                    pipeline = self.pipelines[crop]
                    value = pipeline.predict(features)[0]
                    if value not in (0, 1):
                        raise ValueError("Invalid class")
                    prediction = "meets_all" if value == 1 else "fails_one_or_more"
                    if hasattr(pipeline, "predict_proba"):
                        estimates = np.asarray(pipeline.predict_proba(features), dtype=float)
                        classes = list(pipeline.classes_)
                        if (estimates.shape != (1, 2) or set(classes) != {0, 1} or not np.isfinite(estimates).all()
                                or np.any(estimates < 0) or np.any(estimates > 1) or not np.isclose(estimates.sum(), 1)):
                            raise ValueError("Invalid class probabilities")
                        probabilities = {"meets_all": float(estimates[0, classes.index(1)]),
                                         "fails_one_or_more": float(estimates[0, classes.index(0)])}
                        predicted_class_probability = probabilities[prediction]
                        probability_reason = None
                    else:
                        probability_reason = "Selected estimator does not expose class probabilities; no score was fabricated"
                except (ValueError, TypeError, AttributeError):
                    raise AssessmentError("provisional_inference_error", "The provisional classifier could not process these values.", 503) from None
            comparisons = [{"key": f["key"], "label": f["label"], "value": f["value"], "code": f["code"], "unit": f["unit"],
                            "requirement": describe(self.criteria["crops"][crop][f["key"]]["rule"]), "state": {"pass": "match", "fail": "fail", "missing": "unavailable"}[states[f["key"]]],
                            "source": f["source"], "citation": "User-supplied provisional requirements; no agricultural review", "missing_reason": f["missing_reason"]} for f in data["factors"]]
            model = {"available": crop in self.pipelines, "version": data["versions"]["models"][crop], "prediction": prediction,
                     "trained": crop in self.pipelines, "simulated": False, "provisional": True, "expert_reviewed": False,
                     "algorithm": info["algorithm"], "status": info["status"], "unavailable_reason": info["reason"],
                     "agreement_with_rules": prediction == state if prediction else None,
                     "probabilities": probabilities, "predicted_class_probability": predicted_class_probability,
                     "probability_calibrated": False, "probability_unavailable_reason": probability_reason,
                     "probability_method": ("Mean of the trees' class-probability estimates after fitted preprocessing" if info["algorithm"] == "random_forest" else
                                            "Selected estimator predict_proba after fitted preprocessing") if probabilities is not None else None,
                     "probability_interpretation": "Uncalibrated model estimates for rule-generated labels, not the probability of crop success or field accuracy"}
            explanation = ("A required environmental value is missing; no classifier was called." if state == "insufficient_data" else
                           "Current provisional requirements were checked against real environmental values. " +
                           ("The selected model predicts agreement with those rules, not field performance." if crop in self.pipelines else "No model could be selected because the geographic partitions lack enough passing and failing examples."))
            data["crops"].append({"id": crop, "name": name, "scientific_name": scientific, "criteria_status": state,
                                  "configuration_state": "provisional_rule_agreement", "qualifier": "Provisional · Unvalidated requirements",
                                  "comparisons": comparisons, "limiting_factors": [key for key, value in states.items() if value == "fail"],
                                  "explanation": explanation, "model": model})
            if state == "meets_all" and prediction == "meets_all":
                data["recommended_crop_ids"].append(crop)
        return data
