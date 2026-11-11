import os
from pathlib import Path
import click
from flask import Flask, jsonify, render_template, request, send_from_directory, send_file
from .services import AssessmentError, MockProvider, ProductionProvider, validate_request
from .maps import PlaceSearch
from .registry import Registry
from .gis import Environment
from .displays import Displays
from .filters import RasterFilters
from .assessment import PracticeAssessment
from .import_assets import import_environment

DEFAULT_ENVIRONMENT_MANIFEST = Path(__file__).resolve().parent.parent / "data/releases/Mati_Updated_Rasters_All_Overlapping_Cells_2026-11-02/layer_registry.json"


def create_app(config=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    root = Path(app.root_path).parent
    app.config.update(ASSESSMENT_MODE=os.getenv("ASSESSMENT_MODE", "draft"), ENABLE_USER_ACCOUNTS=False,
                      MAX_CONTENT_LENGTH=16384, DATABASE=str(root / "instance/selecrop.sqlite3"),
                      ENVIRONMENT_MANIFEST=str(DEFAULT_ENVIRONMENT_MANIFEST), AUTO_IMPORT=True,
                      DISPLAY_CACHE=str(root / "instance/display"),
                      PHOTON_ENDPOINT=os.getenv("PHOTON_ENDPOINT", "https://photon.komoot.io/api/"))
    if config:
        app.config.update(config)
    registry = Registry(app.config["DATABASE"])
    with registry.connect() as db:
        empty = db.execute("SELECT COUNT(*) FROM releases").fetchone()[0] == 0
    if empty and app.config["AUTO_IMPORT"] and app.config["ASSESSMENT_MODE"] == "draft":
        try:
            import_environment(registry, app.config["ENVIRONMENT_MANIFEST"], activate=True)
        except (OSError, ValueError, KeyError):
            app.logger.warning("Environmental kit unavailable or inconsistent; no mock fallback activated.")
    environment = Environment(registry)
    displays = Displays(registry, environment, app.config["DISPLAY_CACHE"])
    raster_filters = RasterFilters(registry, displays)
    practice = PracticeAssessment(registry, environment)
    app.extensions.update(registry=registry, environment=environment, displays=displays, raster_filters=raster_filters)
    place_search = PlaceSearch(app.config["PHOTON_ENDPOINT"])

    @app.context_processor
    def common():
        return {"app_version": "0.3.0", "mode": app.config["ASSESSMENT_MODE"],
                "environment_release": registry.active()}

    @app.errorhandler(AssessmentError)
    def assessment_error(error):
        return jsonify(error=error.code, message=str(error), mode=app.config["ASSESSMENT_MODE"]), error.http_status

    def collection():
        if not registry.active() and not request.args.get("release_id"):
            return {"release_id": None, "active_release": None, "layers": [], "note": "Environmental collection unavailable."}
        return displays.layers(request.args.get("release_id"))

    @app.get("/")
    def home():
        return render_template("home.html", active="home", title="Home")

    @app.get("/assess")
    def assess():
        return render_template("assess.html", active="assess", title="Assess a Location")

    @app.get("/criteria")
    def criteria():
        return render_template("criteria.html", active="criteria", title="Criteria & Sources", collection=collection(), criteria=registry.criteria())

    @app.get("/help")
    def help_page():
        return render_template("help.html", active="help", title="Help")

    @app.get("/admin")
    @app.get("/admin/environment")
    def admin():
        with registry.connect() as db:
            releases = [dict(row) for row in db.execute("SELECT id,status,created_at FROM releases ORDER BY created_at DESC")]
        return render_template("admin.html", active="admin", title="Environmental Data", collection=collection(), releases=releases)

    @app.get("/brand/logo.png")
    def logo():
        return send_from_directory(root, "selecrop_logo-removebg-preview.png")

    @app.post("/api/environment")
    @app.post("/api/assess")
    def assessment_api():
        payload = request.get_json(silent=True)
        mode = app.config["ASSESSMENT_MODE"]
        if mode == "draft":
            return jsonify(practice.response(payload, assess=request.path.endswith("assess")))
        result = (MockProvider() if mode == "prototype" else ProductionProvider()).assess(payload)
        if request.path.endswith("environment"):
            result["crops"] = []; result["recommended_crop_ids"] = []
        return jsonify(result)

    @app.post("/api/location")
    def location_api():
        payload = request.get_json(silent=True)
        coordinates = validate_request(payload)
        release = registry.release(payload.get("release_id"))["id"]
        return jsonify(release_id=release, location=environment.location(coordinates, release))

    @app.get("/api/criteria")
    def criteria_api():
        data = registry.criteria(request.args.get("criteria_version"))
        return jsonify(schema_version="1.1", version=data["version"], status="not_reviewed", draft_status=data["status"],
                       role="draft_dataset_reference", recommendation_method="trained_model",
                       crops=[{"id": key, "name": name, "rules": [rule for rule in data["rules"] if rule["crop"] == key] or None} for key, name, _ in MockProvider.CROPS],
                       message="Draft criteria are being prepared as dataset references. Recommendations require validated trained models, which are unavailable.")

    @app.get("/api/sources")
    @app.get("/api/layers")
    def layers_api():
        return jsonify(schema_version="1.1", **collection())

    @app.get("/api/boundary")
    def boundary_api():
        release = registry.release(request.args.get("release_id"))["id"]
        return jsonify(release_id=release, **environment.geojson(release))

    @app.get("/api/overlays/<key>.png")
    def overlay_api(key):
        try:
            path, spec, digest = displays.generate(key, request.args.get("release_id"))
        except (OSError, ValueError):
            raise AssessmentError("display_unavailable", "Registered display could not be generated. Contact the project administrator.", 503)
        response = send_file(path, mimetype="image/png", etag=digest, max_age=0)
        response.headers["X-Display-Style"] = spec["style_version"]
        return response

    @app.get("/api/places")
    def places_api():
        return jsonify(place_search.search(request.args.get("q", "")))

    @app.post("/api/filter-search")
    def filter_search_api():
        if app.config["ASSESSMENT_MODE"] != "draft":
            raise AssessmentError("filter_unavailable", "Environmental filter search requires the real registered-data mode.", 503)
        response = jsonify(raster_filters.search(request.get_json(silent=True)))
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.cli.command("import-environment")
    @click.argument("manifest", type=click.Path(exists=True))
    @click.option("--activate", is_flag=True)
    def import_command(manifest, activate):
        import json
        click.echo(json.dumps(import_environment(registry, manifest, activate), indent=2))

    @app.cli.command("activate-environment")
    @click.argument("release")
    def activate_command(release):
        registry.activate(release)
        click.echo(f"Active environmental release: {release}")

    @app.cli.command("build-displays")
    @click.option("--release-id", default=None)
    def build_command(release_id):
        for layer in displays.layers(release_id)["layers"]:
            if layer["available"]:
                _, spec, digest = displays.generate(layer["key"], release_id)
                click.echo(f"{layer['key']}: {spec['width']} x {spec['height']} EPSG:3857 SHA256 {digest}")

    @app.cli.command("import-draft-criteria")
    @click.argument("filename", type=click.Path(exists=True))
    @click.option("--activate", is_flag=True)
    def criteria_command(filename, activate):
        from .criteria import import_criteria
        click.echo(import_criteria(registry, filename, activate))

    return app
