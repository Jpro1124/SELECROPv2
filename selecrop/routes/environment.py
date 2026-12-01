"""Environment HTTP endpoints; public URL contracts are preserved."""
from flask import Blueprint, current_app, jsonify, request
from ..constants import CROPS
from ..validation import validate_request
from . import collection

bp = Blueprint("environment", __name__)


@bp.post("/api/location")
def location_api():
    payload = request.get_json(silent=True)
    coordinates = validate_request(payload)
    release = current_app.extensions["registry"].release(payload.get("release_id"))["id"]
    return jsonify(release_id=release, location=current_app.extensions["environment"].location(coordinates, release))


@bp.get("/api/criteria")
def criteria_api():
    data = (current_app.extensions["recommendations"].criteria_reference(request.args.get("criteria_version"))
            if current_app.config["ASSESSMENT_MODE"] == "draft" else
            current_app.extensions["registry"].criteria(request.args.get("criteria_version")))
    provisional = data["status"] == "provisional"
    return jsonify(schema_version="1.1", version=data["version"], status="provisional" if provisional else "not_reviewed", draft_status=data["status"],
                   role="unvalidated_user_requirements" if provisional else "draft_dataset_reference", recommendation_method="provisional_rules_and_classifiers" if provisional else "trained_model",
                   crops=[{"id": key, "name": name, "rules": [rule for rule in data["rules"] if rule["crop"] == key] or None} for key, name, _ in CROPS],
                   message="Current requirements are used provisionally with real environmental values and available rule-agreement classifiers; agricultural review is pending." if provisional else "Draft criteria are being prepared as dataset references. Recommendations require validated trained models, which are unavailable.")


@bp.get("/api/sources")
@bp.get("/api/layers")
def layers_api():
    return jsonify(schema_version="1.1", **collection())
