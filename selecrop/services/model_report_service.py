"""Read hash-verified generated evaluation reports for the selected bundle."""
import json
from pathlib import Path

from ..errors import AssessmentError
from ..gis import checksum


def load_report(model, report_root):
    root = Path(report_root).resolve()
    directory = (root / model.version).resolve()
    if not directory.is_relative_to(root):
        raise AssessmentError("model_report_unavailable", "Model report path is invalid.", 503)
    try:
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        if (manifest["bundle_version"] != model.version or manifest["bundle_sha256"] != model.digest
                or manifest["evaluation_sha256"] != model.spec["artifacts"]["evaluation.json"]):
            raise ValueError("Model report identity mismatch")
        for name in ("report.json", "evaluation.json"):
            if checksum(directory / name) != manifest["files"][name]:
                raise ValueError("Model report integrity failure")
        if manifest["files"]["evaluation.json"] != model.spec["artifacts"]["evaluation.json"]:
            raise ValueError("Evaluation snapshot differs from the selected model")
        data = json.loads((directory / "report.json").read_text(encoding="utf-8"))
        if data["evaluation"] != json.loads((directory / "evaluation.json").read_text(encoding="utf-8")):
            raise ValueError("Report calculations differ from source evaluation")
    except (OSError, ValueError, KeyError, TypeError):
        raise AssessmentError("model_report_unavailable", "The evaluation report is missing, changed or belongs to another model bundle.", 503) from None
    return directory, manifest, data


def report_file(directory, manifest, name):
    if name not in manifest["files"] or Path(name).name != name:
        raise AssessmentError("unknown_report_file", "Choose a listed evaluation report file.", 404)
    path = (directory / name).resolve()
    try:
        if not path.is_relative_to(directory) or checksum(path) != manifest["files"][name]:
            raise ValueError("Report file integrity failure")
    except (OSError, ValueError):
        raise AssessmentError("model_report_unavailable", "The evaluation file failed integrity verification.", 503) from None
    return path
