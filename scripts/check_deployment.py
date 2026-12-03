"""Read-only preflight for deployment assets and the Git index; never stage files."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def verify_bundle(manifest):
    manifest = Path(manifest).resolve()
    root = manifest.parent
    checksums = root / "SHA256SUMS.txt"
    required = {checksums}
    checked = set()
    for line in checksums.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split(None, 1)
        if len(parts) != 2 or not re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
            raise ValueError("Malformed checksum record")
        expected, relative = parts
        path = (root / relative.strip()).resolve()
        if not path.is_relative_to(root) or path in checked:
            raise ValueError("Unsafe or duplicate checksum path")
        if not path.is_file():
            raise ValueError(f"Required deployment asset missing: {relative.strip()}")
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected.lower():
            raise ValueError(f"Deployment asset checksum mismatch: {relative.strip()}")
        checked.add(path)
        required.add(path)
    if manifest not in checked:
        raise ValueError("The deployment manifest is not covered by its checksum list")
    seed = json.loads(manifest.read_text(encoding="utf-8"))
    return required, {"package": seed.get("dataset_release", seed.get("package_id")),
                      "verified_checksums": len(checked), "required_files": len(required),
                      "required_data_mib": round(sum(path.stat().st_size for path in required) / 1048576, 2)}


def verify_index(project, required):
    """Reject missing deploy files and ignored files still staged by an earlier add."""
    result = subprocess.run(["git", "ls-files", "--cached", "-z"], cwd=project, check=True, capture_output=True)
    tracked = set(result.stdout.decode("utf-8").rstrip("\0").split("\0")) - {""}
    missing = sorted(path.relative_to(project).as_posix() for path in required
                     if path.relative_to(project).as_posix() not in tracked)
    if missing:
        raise ValueError("Required files are not staged/tracked: " + ", ".join(missing[:8]) +
                         (f" (and {len(missing)-8} more)" if len(missing) > 8 else ""))
    ignored = subprocess.run(["git", "check-ignore", "--no-index", "--stdin", "-z"], cwd=project,
                             input="\0".join(sorted(tracked)).encode("utf-8") + b"\0", capture_output=True)
    if ignored.returncode not in (0, 1):
        raise ValueError("Could not check Git ignore rules")
    paths = ignored.stdout.decode("utf-8").rstrip("\0").split("\0") if ignored.stdout else []
    if paths:
        raise ValueError(f"{len(paths)} ignored files are still staged/tracked. Unstage them before the first commit. "
                         "List them with: git ls-files -ci --exclude-standard")


def verify_provisional_assets(project):
    from selecrop.config import RENDER_PROVISIONAL_BUNDLE
    from selecrop.gis import checksum

    relative, expected_bundle = RENDER_PROVISIONAL_BUNDLE
    bundle_dir = project / relative
    bundle_manifest = bundle_dir / "bundle.json"
    if checksum(bundle_manifest) != expected_bundle:
        raise ValueError("Render provisional bundle checksum mismatch")
    bundle = json.loads(bundle_manifest.read_text(encoding="utf-8"))
    version = bundle["version"] + "-" + expected_bundle[:16]
    report_dir = project / "reports/model-evaluation" / version
    report_manifest = report_dir / "manifest.json"
    report = json.loads(report_manifest.read_text(encoding="utf-8"))
    evaluation = bundle["artifacts"]["evaluation.json"]
    if (report["bundle_version"] != version or report["bundle_sha256"] != expected_bundle
            or report["evaluation_sha256"] != evaluation or report["files"]["evaluation.json"] != evaluation):
        raise ValueError("Render report does not match the provisional bundle")

    required = {bundle_manifest, report_manifest}
    for directory, artifacts in ((bundle_dir, bundle["artifacts"]), (report_dir, report["files"])):
        for name, expected in artifacts.items():
            path = directory / name
            if path.resolve().parent != directory or checksum(path) != expected:
                raise ValueError(f"Provisional deployment asset failed verification: {name}")
            required.add(path)
    return required


def required_project_files(project):
    """Include nested application packages when checking a deployable checkout."""
    project = Path(project)
    files = {project / name for name in ("app.py", "requirements.txt", "requirements-render.txt", "render.yaml",
                                         ".python-version", ".github/workflows/checks.yml", "scripts/check_deployment.py",
                                         "selecrop_logo-removebg-preview.png",
                                         "data/crop_requirements/draft/manuscript_2026-12-01.json")}
    files.update((project / "selecrop").rglob("*.py"))
    files.add(project / "models/mock/crop_models.json")
    for folder in ("static", "templates"):
        files.update(path for path in (project / folder).rglob("*") if path.is_file())
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-index", action="store_true", help="Also inspect staged/tracked files without changing Git")
    args = parser.parse_args()
    from selecrop import DEFAULT_ENVIRONMENT_MANIFEST
    project = Path(__file__).resolve().parent.parent
    try:
        required, report = verify_bundle(DEFAULT_ENVIRONMENT_MANIFEST)
        provisional = verify_provisional_assets(project)
        report["provisional_files"] = len(provisional)
        if args.check_index:
            verify_index(project, required | provisional | required_project_files(project))
            report["git_index"] = "ready"
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"Deployment preflight failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
