"""Isolated fictional fixtures; never use as research or training data."""
from copy import deepcopy
import re
from uuid import uuid4
from ..constants import CROPS
from ..errors import AssessmentError
from ..validation import validate_request

class MockProvider:
    RELEASE = "prototype-001"
    CROPS = CROPS
    FACTORS = [
        ("rainfall", "Annual rainfall", "Climate", "mm/year", 2200),
        ("temperature", "Mean annual air temperature", "Climate", "°C", 26),
        ("elevation", "Elevation", "Terrain", "m above sea level", 180),
        ("slope", "Slope", "Terrain", "degrees (demo only)", 8),
        ("ph", "Soil pH", "Soil", "pH", 6.2),
        ("texture", "Soil texture", "Soil", "category", "Loam"),
        ("drainage", "Soil drainage", "Soil", "category", "Well drained"),
    ]

    @classmethod
    def factor_definitions(cls):
        return [{"key": key, "label": label, "group": group, "unit": unit,
                 "source": "Fictional demonstration fixture", "version": "demo-values-001",
                 "verified": False} for key, label, group, unit, _ in cls.FACTORS]

    def assess(self, payload):
        coordinates = validate_request(payload)
        release = payload.get("release_id", self.RELEASE)
        if release != self.RELEASE:
            raise AssessmentError("refresh_required", "This release is unavailable. Reload the environmental profile.", 409)
        scenario = payload.get("scenario", "multiple")
        if scenario not in ("multiple", "none", "missing", "outside", "error"):
            raise AssessmentError("invalid_scenario", "Select a supported demonstration scenario.")
        if scenario == "error":
            raise AssessmentError("service_error", "Demonstration service error. Select another scenario and retry.", 503)
        if scenario == "outside":
            raise AssessmentError("outside_city_demo", "Simulated outside-city selection. No assessment was generated; actual city geometry is not available.", 422)
        missing_key = payload.get("missing_factor", "drainage")
        if scenario == "missing" and missing_key not in [factor[0] for factor in self.FACTORS]:
            raise AssessmentError("invalid_factor", "Unknown missing factor.")
        factors = []
        for definition, (_, _, _, _, value) in zip(self.factor_definitions(), self.FACTORS):
            record = deepcopy(definition)
            if scenario == "none" and record["key"] in ("rainfall", "slope"):
                value = 0 if record["key"] == "rainfall" else 55
            available = not (scenario == "missing" and record["key"] == missing_key)
            record.update(value=value if available else None, available=available,
                          missing_reason=None if available else "Unavailable in this demonstration fixture")
            factors.append(record)
        missing = [factor["key"] for factor in factors if not factor["available"]]
        crops = []
        for crop_id, name, scientific_name in self.CROPS:
            comparisons = []
            for factor, (_, _, _, _, expected) in zip(factors, self.FACTORS):
                # Fictional equality fixtures demonstrate UI states, not agronomic thresholds.
                if crop_id == "ube" and factor["key"] == "drainage":
                    expected = "Moderately drained"
                state = "unavailable" if not factor["available"] else "match" if factor["value"] == expected else "fail"
                comparisons.append({"key": factor["key"], "label": factor["label"], "value": factor["value"],
                                    "unit": factor["unit"], "requirement": f"Fictional fixture only: equals {expected}",
                                    "operator": "demo_equals", "state": state, "source": factor["source"]})
            limiting = [comparison["key"] for comparison in comparisons if comparison["state"] == "fail"]
            status = "insufficient_data" if missing else "fails_one_or_more" if limiting else "meets_all"
            crops.append({"id": crop_id, "name": name, "scientific_name": scientific_name, "criteria_status": status,
                          "comparisons": comparisons, "limiting_factors": limiting,
                          "explanation": "A shared environmental factor is unavailable." if missing else
                          "All seven fictional fixture checks match." if not limiting else
                          "Fictional fixture mismatches: " + ", ".join(item["label"] for item in comparisons if item["state"] == "fail") + ".",
                          "model": {"available": False, "version": None, "prediction": None}})
        return {"schema_version": "1.0", "request_id": str(uuid4()), "mode": "prototype", "scenario": scenario,
                "values_simulated": True, "results_simulated": True,
                "warning": "Prototype — crop results are simulated. Environmental values are also simulated.",
                "location": {**coordinates, "label": "Selected point", "city_validity": "unverified",
                             "boundary_note": "Validated Mati geometry has not been supplied; city membership cannot be verified."},
                "factors": factors, "complete": not missing, "missing_factors": missing, "crops": crops,
                "recommended_crop_ids": [crop["id"] for crop in crops if crop["criteria_status"] == "meets_all"],
                "versions": {"app": "0.2.0", "design": "0.2.0", "release": self.RELEASE,
                             "data": "demo-values-001", "criteria": "fictional-fixture-001", "crosswalk": None,
                             "models": {crop[0]: None for crop in self.CROPS}}, "error": None}


def environmental_layers(configured):
    """Only expose trusted, verified tile sources with versions and legends."""
    layers = []
    for definition in MockProvider.factor_definitions():
        key = definition["key"]
        entry = configured.get(key, {}) if isinstance(configured, dict) else {}
        if not isinstance(entry, dict):
            entry = {}
        url = entry.get("tile_url")
        legend = entry.get("legend", [])
        legend_valid = isinstance(legend, list) and bool(legend) and all(
            isinstance(item, dict) and isinstance(item.get("label"), str) and
            re.fullmatch(r"#[0-9a-fA-F]{6}", str(item.get("color", ""))) for item in legend)
        available = bool(entry.get("verified") is True and isinstance(url, str) and
                         (url.startswith("https://") or url.startswith("/static/")) and
                         isinstance(entry.get("version"), str) and entry.get("version") and
                         isinstance(entry.get("attribution"), str) and entry.get("attribution") and legend_valid)
        layers.append({"key": key, "label": definition["label"], "available": available,
                       "tile_url": url if available else None, "version": entry.get("version") if available else None,
                       "attribution": entry.get("attribution") if available else None,
                       "legend": legend if available else [],
                       "reason": None if available else "Dataset not available"})
    return layers
