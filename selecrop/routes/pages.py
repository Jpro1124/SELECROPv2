"""Pages HTTP endpoints; public URL contracts are preserved."""
from flask import Blueprint, current_app, render_template, send_from_directory
from ..config import PROJECT_ROOT
from . import collection

bp = Blueprint("pages", __name__)


@bp.get("/")
def home():
    return render_template("home.html", active="home", title="Home")


@bp.get("/assess")
def assess():
    return render_template("assess.html", active="assess", title="Assess a Location")


@bp.get("/criteria")
def criteria():
    data = (current_app.extensions["recommendations"].criteria_reference() if current_app.config["ASSESSMENT_MODE"] == "draft"
            else current_app.extensions["registry"].criteria())
    return render_template("criteria.html", active="criteria", title="Criteria & Sources", collection=collection(), criteria=data)


@bp.get("/help")
def help_page():
    return render_template("help.html", active="help", title="Help")


@bp.get("/admin")
@bp.get("/admin/environment")
def admin():
    with current_app.extensions["registry"].connect() as db:
        releases = [dict(row) for row in db.execute("SELECT id,status,created_at FROM releases ORDER BY created_at DESC")]
    return render_template("admin.html", active="admin", title="Environmental Data", collection=collection(), releases=releases)


def logo():
    return send_from_directory(PROJECT_ROOT, "selecrop_logo-removebg-preview.png")
