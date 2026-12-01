"""Explicitly unvalidated user requirements, separate from reviewed criteria."""
import json
import hashlib
import math
from pathlib import Path

from ..constants import CROPS, FACTOR_KEYS

UNITS = dict(zip(FACTOR_KEYS, ("mm/year", "degrees Celsius", "metres above sea level", "percent", "pH", "categorical code")))
DISPLAY_STATES = {"meets_all": "Meets All Adopted Criteria", "fails_one_or_more": "Fails One or More Adopted Criteria", "insufficient_data": "Insufficient Data"}


def adopt_draft(filename):
    raw = Path(filename).read_bytes()
    draft = json.loads(raw)
    if draft.get("status") != "draft":
        raise ValueError("Use the documented draft as the provisional source")
    result = {"version": "user-provisional-" + hashlib.sha256(raw).hexdigest()[:16], "status": "provisional", "expert_reviewed": False,
              "source": draft["source"], "review": draft["review"], "crops": {},
              "interpretation": "Six supplied core criteria required for provisional analysis; drainage excluded from the active six-factor scope. Texture uses exact supplied category labels; Heavy clay has no exact current source class and is not mapped to another class."}
    for crop, _, _ in CROPS:
        result["crops"][crop] = {key: {"role": "required", "rule": draft["crops"][crop][key]["rule"]} for key in FACTOR_KEYS}
    validate(result)
    return result


def validate(criteria):
    if (criteria.get("status") != "provisional" or criteria.get("expert_reviewed") is not False
            or not isinstance(criteria.get("version"), str) or not criteria["version"]
            or set(criteria.get("crops", {})) != {crop[0] for crop in CROPS}):
        raise ValueError("Invalid provisional criteria identity/status")
    for factors in criteria["crops"].values():
        if set(factors) != set(FACTOR_KEYS):
            raise ValueError("Exactly six provisional factors are required")
        for key, item in factors.items():
            rule = item["rule"]
            if item["role"] != "required" or rule.get("unit") != UNITS[key]:
                raise ValueError("Provisional roles/units are incompatible")
            if key == "texture":
                if rule.get("kind") != "categories" or not rule.get("allowed_categories") or not all(isinstance(term, str) and term for term in rule["allowed_categories"]):
                    raise ValueError("Texture needs explicit exact-name categories")
            else:
                bounds = [rule.get("minimum"), rule.get("maximum")]
                if (rule.get("kind") != "range" or all(value is None for value in bounds)
                        or any(value is not None and (type(value) not in (int, float) or not math.isfinite(value)) for value in bounds)
                        or any(type(rule.get(flag)) is not bool for flag in ("include_minimum", "include_maximum"))
                        or all(value is not None for value in bounds) and bounds[0] > bounds[1]):
                    raise ValueError("Invalid provisional numeric rule")


def compare(value, reason, rule):
    if value is None or reason is not None:
        return "missing"
    if rule["kind"] == "categories":
        passed = value in rule["allowed_categories"]
    else:
        if type(value) not in (float, int) or not math.isfinite(value):
            return "missing"
        low, high = rule.get("minimum"), rule.get("maximum")
        passed = ((low is None or (value >= low if rule["include_minimum"] else value > low)) and
                  (high is None or (value <= high if rule["include_maximum"] else value < high)))
    return "pass" if passed else "fail"


def label(row, criteria, crop):
    comparisons = {key: compare(row.get(key), row.get(key + "_missing_reason"), item["rule"]) for key, item in criteria["crops"][crop].items()}
    status = "insufficient_data" if "missing" in comparisons.values() else "fails_one_or_more" if "fail" in comparisons.values() else "meets_all"
    return status, comparisons


def describe(rule):
    if rule["kind"] == "categories":
        return "Exact texture label in: " + ", ".join(rule["allowed_categories"])
    low, high = rule.get("minimum"), rule.get("maximum")
    parts = []
    if low is not None:
        parts.append((">=" if rule["include_minimum"] else ">") + f" {low}")
    if high is not None:
        parts.append(("<=" if rule["include_maximum"] else "<") + f" {high}")
    return " and ".join(parts) + " " + rule["unit"]
