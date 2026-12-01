"""Reviewed research labels, never operational recommendations."""
import json
import math
from pathlib import Path

from selecrop.constants import CROPS, FACTOR_KEYS
from .data import RESEARCH_FACTORS, UNITS

STATES = ("meets_all", "fails_one_or_more", "insufficient_data")
STATE_LABELS = dict(zip(STATES, ("Meets All Adopted Criteria", "Fails One or More Adopted Criteria", "Insufficient Data")))


def load_reviewed(path, layers):
    criteria = json.loads(Path(path).read_text(encoding="utf-8"))
    review = criteria.get("review", {})
    if criteria.get("status") != "reviewed" or not all(isinstance(review.get(key), str) and review[key].strip()
            for key in ("reviewer", "qualification", "reviewed_on", "evidence")):
        raise ValueError("Labeling/training blocked: agricultural review and its evidence are required; supplied ranges are draft")
    if not criteria.get("version") or set(criteria.get("crops", {})) != {crop[0] for crop in CROPS}:
        raise ValueError("A version and all three crops are required")
    for crop, factors in criteria["crops"].items():
        if set(factors) != set(RESEARCH_FACTORS):
            raise ValueError(f"Resolve all seven required/advisory decisions for {crop}")
        for key, item in factors.items():
            if item.get("role") not in ("required", "advisory") or (key in FACTOR_KEYS and item["role"] != "required"):
                raise ValueError(f"Unresolved role for {crop}/{key}; six core factors must remain required")
            rule = item.get("rule")
            if rule is None and item["role"] == "advisory":
                continue
            if not isinstance(rule, dict) or rule.get("unit") != UNITS[key]:
                raise ValueError(f"Missing rule or unresolved unit: {crop}/{key}")
            if layers[key]["metadata"]["type"] == "categorical":
                crosswalk = rule.get("crosswalk", {})
                allowed = rule.get("allowed_categories", [])
                labels = set(layers[key]["metadata"]["categories"].values())
                if (rule.get("kind") != "categories" or not allowed or len(set(allowed)) != len(allowed)
                        or any(crosswalk.get(term) not in labels for term in allowed)):
                    raise ValueError(f"Resolve the reviewed category crosswalk: {crop}/{key}")
            else:
                bounds = [rule.get("minimum"), rule.get("maximum")]
                if (rule.get("kind") != "range" or all(value is None for value in bounds)
                        or any(value is not None and (type(value) not in (float, int) or not math.isfinite(value)) for value in bounds)
                        or any(type(rule.get(key)) is not bool for key in ("include_minimum", "include_maximum"))
                        or (all(value is not None for value in bounds) and bounds[0] > bounds[1])):
                    raise ValueError(f"Resolve numeric endpoints: {crop}/{key}")
    return criteria


def factor_state(value, reason, rule):
    if value is None or reason is not None:
        return "missing"
    if rule is None:
        return "unresolved"
    if rule["kind"] == "categories":
        passed = value in {rule["crosswalk"][term] for term in rule["allowed_categories"]}
    else:
        if type(value) not in (int, float) or not math.isfinite(value):
            return "missing"
        low, high = rule.get("minimum"), rule.get("maximum")
        passed = ((low is None or (value >= low if rule["include_minimum"] else value > low)) and
                  (high is None or (value <= high if rule["include_maximum"] else value < high)))
    return "pass" if passed else "fail"


def label_row(row, criteria, crop):
    comparisons = {key: {"role": item["role"], "state": factor_state(row.get(key), row.get(f"{key}_missing_reason"), item["rule"])}
                   for key, item in criteria["crops"][crop].items()}
    required = [item["state"] for item in comparisons.values() if item["role"] == "required"]
    state = ("insufficient_data" if any(state in ("missing", "unresolved") for state in required)
             else "fails_one_or_more" if "fail" in required else "meets_all")
    return state, comparisons
