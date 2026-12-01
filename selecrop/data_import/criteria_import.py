"""Trusted draft-reference import; no dataset generation, inference or activation."""
import json
from pathlib import Path
from ..constants import CROPS, FACTOR_KEYS
from ..services.criteria_service import compare_rule
from ..gis import checksum


def import_criteria(registry, filename, activate=False):
    data = json.loads(Path(filename).read_text(encoding="utf-8"))
    version = data.get("version")
    if not isinstance(version, str) or not version.strip() or len(version) > 120 or data.get("status") != "draft":
        raise ValueError("Supply a named draft version; approval and model activation are unavailable.")
    crops = {crop[0] for crop in CROPS}
    layers = {layer["key"]: layer["metadata"] for layer in registry.layers() if layer["key"] != "boundary"}
    rules = data.get("rules")
    if not isinstance(rules, list):
        raise ValueError("Rules must be a list; unfinished rules may be omitted.")
    seen = set()
    for item in rules:
        crop, factor, rule, citation = item.get("crop"), item.get("factor"), item.get("rule"), item.get("citation")
        if crop not in crops or factor not in layers or (crop, factor) in seen or not isinstance(rule, dict) or not isinstance(citation, str) or not citation.strip():
            raise ValueError("Each rule requires unique registered crop/factor identifiers and a source citation.")
        meta = layers[factor]
        if meta["type"] == "categorical":
            if rule.get("operator") != "allowed_categories" or rule.get("value_kind") != "code" or not isinstance(rule.get("values"), list) or not rule["values"] or any(isinstance(code, bool) or not isinstance(code, int) or str(code) not in meta["categories"] for code in rule["values"]):
                raise ValueError("Category rules require supplied legend codes and allowed_categories.")
        elif rule.get("operator") == "allowed_categories" or rule.get("value_kind") == "code":
            raise ValueError("Continuous rules require explicit numeric bounds and inclusivity.")
        if compare_rule({"value": 1.0, "code": 1, "unit": meta["unit"]}, rule) is None:
            raise ValueError("Rule unit/operator/bounds/inclusivity is invalid.")
        seen.add((crop, factor))
    digest = checksum(filename)
    with registry.connect() as db:
        old = db.execute("SELECT metadata FROM criteria_versions WHERE id=?", (version,)).fetchone()
        if old and json.loads(old[0])["checksum"] != digest:
            raise ValueError("Criteria versions are immutable; use a new version identifier.")
        db.execute("INSERT OR IGNORE INTO criteria_versions VALUES(?,?,?)", (version, "draft", json.dumps({"checksum": digest, "review": "awaiting agricultural review"})))
        for item in rules:
            db.execute("INSERT OR IGNORE INTO crop_criteria VALUES(?,?,?,?,?,?)", (version, item["crop"], item["factor"], json.dumps(item["rule"]), item["citation"], "draft"))
        if activate:
            db.execute("INSERT INTO settings VALUES('criteria_version',?) ON CONFLICT(name) DO UPDATE SET value=excluded.value", (version,))
    return f"Imported {version}: {len(rules)}/{len(CROPS) * len(FACTOR_KEYS)} draft dataset references; awaiting agricultural review. No model trained or activated."
