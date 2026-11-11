"""HTTP route registration and shared registered-collection response."""
from flask import current_app, request

def collection():
    if not current_app.extensions["registry"].active() and not request.args.get("release_id"):
        return {"release_id": None, "active_release": None, "layers": [], "note": "Environmental collection unavailable."}
    return current_app.extensions["displays"].layers(request.args.get("release_id"))


def register_routes(app):
    from . import pages, environment, recommendations, maps
    for blueprint in (pages.bp, environment.bp, recommendations.bp, maps.bp):
        app.register_blueprint(blueprint)
    # Preserve the existing template endpoint and /brand/logo.png URL.
    app.add_url_rule("/brand/logo.png", endpoint="logo", view_func=pages.logo)
