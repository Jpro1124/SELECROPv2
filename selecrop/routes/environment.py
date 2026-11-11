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
    data = current_app.extensions["registry"].criteria(request.args.get("criteria_version"))
    return jsonify(schema_version="1.1", version=data["version"], status="not_reviewed", draft_status=data["status"],
                   role="draft_dataset_reference", recommendation_method="trained_model",
                   crops=[{"id": key, "name": name, "rules": [rule for rule in data["rules"] if rule["crop"] == key] or None} for key, name, _ in CROPS],
                   message="Draft criteria are being prepared as dataset references. Recommendations require validated trained models, which are unavailable.")


@bp.get("/api/sources")
@bp.get("/api/layers")
def layers_api():
    return jsonify(schema_version="1.1", **collection())
