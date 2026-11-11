"""Maps HTTP endpoints; public URL contracts are preserved."""
from flask import Blueprint, current_app, jsonify, request, send_file
from ..errors import AssessmentError

bp = Blueprint("maps", __name__)


@bp.get("/api/boundary")
def boundary_api():
    release = current_app.extensions["registry"].release(request.args.get("release_id"))["id"]
    return jsonify(release_id=release, **current_app.extensions["environment"].geojson(release))


@bp.get("/api/overlays/<key>.png")
def overlay_api(key):
    try:
        path, spec, digest = current_app.extensions["displays"].generate(key, request.args.get("release_id"))
    except (OSError, ValueError):
        raise AssessmentError("display_unavailable", "Registered display could not be generated. Contact the project administrator.", 503)
    response = send_file(path, mimetype="image/png", etag=digest, max_age=0)
    response.headers["X-Display-Style"] = spec["style_version"]
    return response


@bp.get("/api/places")
def places_api():
    return jsonify(current_app.extensions["place_search"].search(request.args.get("q", "")))


@bp.post("/api/filter-search")
def filter_search_api():
    if current_app.config["ASSESSMENT_MODE"] != "draft":
        raise AssessmentError("filter_unavailable", "Environmental filter search requires the real registered-data mode.", 503)
    response = jsonify(current_app.extensions["raster_filters"].search(request.get_json(silent=True)))
    response.headers["Cache-Control"] = "no-store"
    return response
