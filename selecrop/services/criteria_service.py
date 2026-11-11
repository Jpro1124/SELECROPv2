"""Draft expression validation only; never real crop recommendations."""
import math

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
