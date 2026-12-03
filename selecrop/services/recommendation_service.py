"""Real profiles and model readiness; isolated mocks never imply trained inference."""
from uuid import uuid4
from ..constants import CROPS
from ..errors import AssessmentError
from ..validation import validate_request
from .mock_provider import MockProvider


class PracticeAssessment:
    def __init__(self, registry, environment, mock_trained_bundle=None, *, deployment_bundle=None):
        self.registry, self.environment = registry, environment
        self.mock_trained_bundle = mock_trained_bundle
        self.deployment_bundle = deployment_bundle

    def provisional_models(self, release=None):
        if self.deployment_bundle:
            path, digest = self.deployment_bundle
        else:
            selected = self.registry.provisional_selection()
            if not selected:
                return None
            path, digest = selected["path"], selected["sha256"]
        from ..models.provisional import ProvisionalModels
        return ProvisionalModels(self.registry, self.registry.release(release)["id"], path, digest)

    def criteria_reference(self, version=None):
        model = self.provisional_models()
        if model and (version is None or version == model.criteria["version"]):
            from ..models.provisional_rules import describe
            return {"version": model.criteria["version"], "status": "provisional", "expert_reviewed": False,
                    "rules": [{"crop": crop, "factor": key, "rule": item["rule"], "requirement": describe(item["rule"]),
                               "citation": model.criteria["source"]} for crop, factors in model.criteria["crops"].items() for key, item in factors.items()]}
        return self.registry.criteria(version)

    def response(self, payload, assess=False):
        coordinates = validate_request(payload)
        release = self.registry.release(payload.get("release_id"))["id"]
        provider = payload.get("provider", "draft")
        if provider not in ("draft", "mock"):
            raise AssessmentError("invalid_provider", "Select real environmental data or explicit mock fixtures.")
        if provider == "mock":
            location = self.environment.location(coordinates, release)
            try:
                data = MockProvider(self.mock_trained_bundle).assess({**payload, "release_id": MockProvider.RELEASE})
            except AssessmentError as error:
                if error.code == "outside_city_demo":
                    raise AssessmentError("outside_city_demo", "Simulated outside-city error; no assessment was generated. Actual city geometry remains available.", 422)
                raise
            data["location"] = location
            data["provider"] = "mock"
            data["mode"] = "mock"
            data["schema_version"] = "1.1"
            data["configuration_state"] = "mock_only"
            for factor in data["factors"]:
                factor.update(code=None, decoded_label=None, period=None, depth=None, resolution=None, crs=None, cell=None)
            for crop in data["crops"]:
                crop.update(configuration_state="mock_only", qualifier="Temporary mock model - simulated prediction")
                for comparison in crop["comparisons"]:
                    comparison.update(code=None, citation=None)
            data["versions"].update(app="0.3.0", design="0.3.0")
            data["versions"]["environment_release"] = release
            data["versions"]["release"] = release
            if not assess:
                data["crops"] = []; data["recommended_crop_ids"] = []
            return data
        provisional = self.provisional_models(release)
        criteria = ({"version": provisional.criteria["version"], "status": "provisional", "rules": []} if provisional else
                    {"version": None, "status": "not_supplied", "rules": []}
                    if "criteria_version" in payload and payload["criteria_version"] is None
                    else self.registry.criteria(payload.get("criteria_version")))
        location, factors = self.environment.extract(coordinates, release)
        missing = [factor["key"] for factor in factors if not factor["available"]]
        data = {"schema_version": "1.1", "request_id": str(uuid4()), "mode": "draft", "provider": "draft",
                "values_simulated": False, "results_simulated": False, "warning": "Real environmental values. Crop recommendations require a validated trained model. Draft criteria are dataset references only.",
                "location": location, "factors": factors, "complete": not missing, "missing_factors": missing,
                "crops": [], "recommended_crop_ids": [], "configuration_state": "model_configuration_pending", "error": None,
                "recommendation": {"method": "trained_model", "available": False, "status": "not_available",
                                   "criteria_role": "draft_dataset_reference"},
                "versions": {"app": "0.3.0", "design": "0.3.0", "release": release, "environment_release": release,
                             "data": {factor["key"]: factor["version"] for factor in factors}, "criteria": criteria["version"],
                             "crosswalk": {item["key"]: item["metadata"].get("legend_checksum") for item in self.registry.layers(release) if item["metadata"].get("legend_checksum")},
                             "models": {crop[0]: None for crop in CROPS}}}
        if provisional:
            return provisional.assess(data, payload, assess)
        if not assess:
            return data
        for crop_id, name, scientific in CROPS:
            comparisons = []
            for factor in factors:
                comparisons.append({"key": factor["key"], "label": factor["label"], "value": factor["value"], "code": factor["code"], "unit": factor["unit"],
                                    "requirement": "No model inference available. Draft criteria are dataset references only.",
                                    "operator": None, "state": "unavailable" if not factor["available"] else "model_pending",
                                    "source": factor["source"], "citation": None})
            status = "insufficient_data" if missing else None
            data["crops"].append({"id": crop_id, "name": name, "scientific_name": scientific, "criteria_status": status,
                                  "configuration_state": "model_configuration_pending", "qualifier": "Trained model unavailable",
                                  "explanation": "A shared environmental factor is unavailable. Model recommendations are also unavailable." if missing else "Crop recommendations require a validated trained model. Draft criteria are being prepared as references for generating a training dataset; they do not produce recommendations.",
                                  "comparisons": comparisons, "limiting_factors": [],
                                  "model": {"available": False, "version": None, "prediction": None}})
        return data
