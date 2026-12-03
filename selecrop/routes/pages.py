"""Pages HTTP endpoints; public URL contracts are preserved."""
import json
from math import isfinite
from flask import Blueprint, current_app, render_template, send_from_directory, send_file, request
from ..config import PROJECT_ROOT
from ..constants import CROPS, FACTOR_KEYS
from . import collection
from ..errors import AssessmentError

bp = Blueprint("pages", __name__)
DOCUMENTED_REQUIREMENTS = PROJECT_ROOT / "data/crop_requirements/draft/manuscript_2026-12-01.json"
FACTOR_LABELS = dict(zip(FACTOR_KEYS, ("Annual rainfall", "Mean annual air temperature",
                                       "Elevation", "Slope", "Soil pH", "Soil texture")))


@bp.app_template_filter("land_unit")
def land_unit(unit):
    return {"degrees Celsius": "°C", "metres above sea level": "m above sea level",
            "percent": "%", "categorical code": "Category"}.get(unit, unit)


@bp.app_template_filter("crop_requirement")
def crop_requirement(item):
    rule = item["rule"]
    if rule["kind"] == "categories":
        return ", ".join(rule["allowed_categories"])
    low, high = rule["minimum"], rule["maximum"]
    if low is None:
        return ("≤ " if rule["include_maximum"] else "< ") + f"{high:,}"
    if high is None:
        return ("≥ " if rule["include_minimum"] else "> ") + f"{low:,}"
    if rule["include_minimum"] and rule["include_maximum"]:
        return f"{low:,}–{high:,}"
    lower = "≥" if rule["include_minimum"] else ">"
    upper = "≤" if rule["include_maximum"] else "<"
    return f"{lower} {low:,} and {upper} {high:,}"


@bp.app_template_filter("grid_resolution")
def grid_resolution(resolution):
    if not isinstance(resolution, dict):
        return ""
    x, y = resolution.get("x"), resolution.get("y")
    if not all(type(value) in (int, float) and isfinite(value) for value in (x, y)):
        return ""
    unit = resolution.get("unit") or resolution.get("units") or ""
    suffix = {"degrees": "°", "metres": " m", "meters": " m"}.get(unit, f" {unit}" if unit else "")
    return f"{x:.9g}{suffix} × {y:.9g}{suffix}"


@bp.get("/")
def home():
    registry = current_app.extensions["registry"]
    provisional_available = False
    if current_app.config["ASSESSMENT_MODE"] == "draft" and registry.active():
        try:
            bundle = current_app.extensions["recommendations"].provisional_models()
            provisional_available = bool(bundle and bundle.pipelines)
        except AssessmentError:
            current_app.logger.warning("Provisional comparison is unavailable on the homepage.")
    return render_template("home.html", active="home", title="Home", crops=CROPS,
                           provisional_available=provisional_available)


@bp.get("/assess")
def assess():
    return render_template("assess.html", active="assess", title="Assess a Location")


@bp.get("/criteria")
def criteria():
    layers = collection()
    criteria_unavailable = False
    try:
        data = (current_app.extensions["recommendations"].criteria_reference() if current_app.config["ASSESSMENT_MODE"] == "draft"
                else current_app.extensions["registry"].criteria())
    except AssessmentError as error:
        if error.code != "provisional_configuration_error":
            raise
        data = {"rules": []}
        criteria_unavailable = True
    documented = None
    requirement_rows = data["rules"]
    if data.get("status") != "provisional" and not data.get("expert_reviewed"):
        with DOCUMENTED_REQUIREMENTS.open(encoding="utf-8") as source:
            documented = json.load(source)
        requirement_rows = [
            {"crop": crop, "factor": factor, "rule": documented["crops"][crop][factor]["rule"]}
            for crop, _, _ in CROPS for factor in FACTOR_KEYS
        ]
    return render_template("criteria.html", active="criteria", title="Criteria & Sources",
                           collection=layers, criteria=data, documented=documented, requirement_rows=requirement_rows,
                           criteria_unavailable=criteria_unavailable, factor_labels=FACTOR_LABELS, crops=CROPS)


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
