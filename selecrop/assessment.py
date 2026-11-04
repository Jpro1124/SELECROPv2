"""Real profiles and model readiness; isolated mocks never imply trained inference."""
import math
from uuid import uuid4
from .services import AssessmentError, MockProvider, validate_request


def compare_rule(factor, rule):
    """Validate draft reference expressions for import, never recommend crops."""
    if not isinstance(rule, dict) or rule.get("unit") != factor["unit"]:
        return None
    value = factor["code"] if rule.get("value_kind") == "code" else factor["value"]
    operator = rule.get("operator")
    if operator == "allowed_categories":
        allowed = rule.get("values")
        return value in allowed if isinstance(allowed, list) and allowed else None
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None
    def numeric(key):
        number = rule.get(key)
        return isinstance(number, (int, float)) and not isinstance(number, bool) and math.isfinite(number)
    if operator == "between" and numeric("minimum") and numeric("maximum") and rule["minimum"] <= rule["maximum"] and isinstance(rule.get("include_minimum"), bool) and isinstance(rule.get("include_maximum"), bool):
        return (value >= rule["minimum"] if rule["include_minimum"] else value > rule["minimum"]) and (value <= rule["maximum"] if rule["include_maximum"] else value < rule["maximum"])
    if operator in ("at_least", "at_most") and numeric("value") and isinstance(rule.get("inclusive"), bool):
        if operator == "at_least":
            return value >= rule["value"] if rule["inclusive"] else value > rule["value"]
        return value <= rule["value"] if rule["inclusive"] else value < rule["value"]
    return None


class PracticeAssessment:
    def __init__(self, registry, environment):
        self.registry, self.environment = registry, environment

    def response(self, payload, assess=False):
        coordinates = validate_request(payload)
        release = self.registry.release(payload.get("release_id"))["id"]
        provider = payload.get("provider", "draft")
        if provider not in ("draft", "mock"):
            raise AssessmentError("invalid_provider", "Select real environmental data or explicit mock fixtures.")
        criteria = ({"version": None, "status": "not_supplied", "rules": []}
                    if "criteria_version" in payload and payload["criteria_version"] is None
                    else self.registry.criteria(payload.get("criteria_version")))
        if provider == "mock":
            location = self.environment.location(coordinates, release)
            try:
                data = MockProvider().assess({**payload, "release_id": MockProvider.RELEASE})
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
                crop.update(configuration_state="mock_only", qualifier="Prototype - simulated fixtures")
                for comparison in crop["comparisons"]:
                    comparison.update(code=None, citation=None)
            data["versions"].update(app="0.3.0", design="0.3.0")
            data["versions"]["environment_release"] = release
            data["versions"]["release"] = release
            if not assess:
                data["crops"] = []; data["recommended_crop_ids"] = []
            return data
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
                             "models": {crop[0]: None for crop in MockProvider.CROPS}}}
        if not assess:
            return data
        for crop_id, name, scientific in MockProvider.CROPS:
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
