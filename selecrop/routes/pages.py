"""Pages HTTP endpoints; public URL contracts are preserved."""
from flask import Blueprint, current_app, render_template, send_from_directory, send_file, request
from ..config import PROJECT_ROOT
from . import collection
from ..errors import AssessmentError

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


def selected_report_model():
    model = (current_app.extensions["recommendations"].provisional_models()
             if current_app.config["ASSESSMENT_MODE"] == "draft" else None)
    if model and request.args.get("bundle") not in (None, model.version):
        raise AssessmentError("refresh_required", "The selected model report changed. Reload the current evaluation page.", 409)
    return model


@bp.get("/model-evaluation")
def model_evaluation():
    from ..services.model_report_service import load_report
    model = selected_report_model()
    report = None
    if model:
        _, _, report = load_report(model, current_app.config["MODEL_REPORT_ROOT"])
    return render_template("model_evaluation.html", active="criteria", title="Model evaluation", report=report)


@bp.get("/model-evaluation/files/<name>")
def model_report_file(name):
    from ..services.model_report_service import load_report, report_file
    model = selected_report_model()
    if not model:
        raise AssessmentError("model_report_unavailable", "No provisional model report is selected.", 404)
    directory, manifest, _ = load_report(model, current_app.config["MODEL_REPORT_ROOT"])
    path = report_file(directory, manifest, name)
    response = send_file(path, conditional=True, etag=manifest["files"][name], download_name=name,
                         as_attachment=request.args.get("download") == "1" or path.suffix == ".html")
    response.headers["Cache-Control"] = "no-cache"
    return response


@bp.get("/admin")
@bp.get("/admin/environment")
def admin():
    with current_app.extensions["registry"].connect() as db:
        releases = [dict(row) for row in db.execute("SELECT id,status,created_at FROM releases ORDER BY created_at DESC")]
    return render_template("admin.html", active="admin", title="Environmental Data", collection=collection(), releases=releases)


def logo():
    return send_from_directory(PROJECT_ROOT, "selecrop_logo-removebg-preview.png")
