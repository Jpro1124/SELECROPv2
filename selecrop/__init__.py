"""Application factory: configuration, service wiring and registration."""
from flask import Flask, jsonify
from .config import DEFAULT_ENVIRONMENT_MANIFEST, default_config
from .errors import AssessmentError
from .database.registry import Registry
from .services.environment_service import Environment
from .services.overlay_service import Displays
from .services.filter_service import RasterFilters
from .services.recommendation_service import PracticeAssessment
from .services.place_search_service import PlaceSearch
from .data_import.environment_import import import_environment
from .routes import register_routes
from .commands import register_commands


def create_app(config=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.update(default_config())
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
    draft = app.config["ASSESSMENT_MODE"] == "draft"
    deployment_bundle = app.config["PROVISIONAL_DEPLOYMENT_BUNDLE"] if draft else None
    recommendations = PracticeAssessment(registry, environment, app.config["MOCK_TRAINED_BUNDLE"],
                                         deployment_bundle=deployment_bundle)
    if deployment_bundle:
        recommendations.provisional_models()
    app.extensions.update(
        registry=registry, environment=environment, displays=displays,
        raster_filters=RasterFilters(registry, displays),
        recommendations=recommendations,
        place_search=PlaceSearch(app.config["PHOTON_ENDPOINT"]),
    )

    @app.context_processor
    def common():
        return {"app_version": "0.3.0", "mode": app.config["ASSESSMENT_MODE"],
                "environment_release": registry.active()}

    @app.errorhandler(AssessmentError)
    def assessment_error(error):
        return jsonify(error=error.code, message=str(error), mode=app.config["ASSESSMENT_MODE"]), error.http_status

    register_routes(app)
    register_commands(app)
    return app
