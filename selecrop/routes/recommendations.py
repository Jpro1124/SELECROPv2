"""Recommendations HTTP endpoints; public URL contracts are preserved."""
from flask import Blueprint, current_app, jsonify, request
from ..services.mock_provider import MockProvider
from ..services.production_provider import ProductionProvider

bp = Blueprint("recommendations", __name__)


@bp.post("/api/environment")
@bp.post("/api/assess")
def assessment_api():
    payload = request.get_json(silent=True)
    mode = current_app.config["ASSESSMENT_MODE"]
    if mode == "draft":
        return jsonify(current_app.extensions["recommendations"].response(payload, assess=request.path.endswith("assess")))
    result = (MockProvider(current_app.config["MOCK_TRAINED_BUNDLE"]) if mode == "prototype" else ProductionProvider()).assess(payload)
    if request.path.endswith("environment"):
        result["crops"] = []; result["recommended_crop_ids"] = []
    return jsonify(result)
