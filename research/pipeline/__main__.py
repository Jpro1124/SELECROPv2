"""Offline CLI. Outputs must be new directories beneath research/runs/."""
import argparse
import csv
import json
from importlib.metadata import version
from pathlib import Path

from selecrop.config import DEFAULT_ENVIRONMENT_MANIFEST, PROJECT_ROOT
from selecrop.constants import CROPS
from selecrop.gis import checksum
from .criteria import load_reviewed, label_row, STATES, STATE_LABELS
from .data import (snapshot, grid_points, geographic_split, extract, prepare_grids,
                   RESEARCH_FACTORS, write_json)
from .explore import explore
from .train import assert_spatial_splits, train


def output_directory(path):
    path = Path(path).resolve()
    root = (PROJECT_ROOT / "research/runs").resolve()
    if not path.is_relative_to(root) or path == root or path.exists():
        raise ValueError("Use a new output directory beneath research/runs/; existing runs are never overwritten")
    path.mkdir(parents=True)
    return path


def save_rows(path, rows):
    with (path / "rows.jsonl").open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
    columns = [key for key in rows[0] if not key.endswith(("_cell", "_comparisons"))]
    with (path / "rows.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def seal(output, metadata):
    metadata["pipeline_code_sha256"] = {path.name: checksum(path) for path in sorted(Path(__file__).parent.glob("*.py"))}
    metadata["artifacts"] = {path.relative_to(output).as_posix(): checksum(path)
                             for path in sorted(output.rglob("*")) if path.is_file() and path.name != "manifest.json"}
    write_json(output / "manifest.json", metadata)


def read_run(path, stage):
    path = Path(path).resolve()
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("stage") != stage or manifest.get("sample_origin") != "offline_random_grid":
        raise ValueError(f"Expected an offline {stage} research run; guest points and mocks are prohibited")
    for name, expected in manifest["artifacts"].items():
        target = (path / name).resolve()
        if not target.is_relative_to(path) or checksum(target) != expected:
            raise ValueError(f"Research artifact integrity failure: {name}")
    rows = [json.loads(line) for line in (path / "rows.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(rows) != manifest["rows"]:
        raise ValueError("Research row count mismatch")
    assert_spatial_splits(rows)
    return rows, manifest, json.loads((path / "sources.json").read_text(encoding="utf-8"))


def prepare(args):
    layers, boundaries, release_meta = snapshot(args.database, args.release, args.manifest)
    city = boundaries["city_boundary"][0]["geometry"]
    points = grid_points(city, args.cell_metres, args.seed)
    assignment = geographic_split(points, args.cell_metres, args.block_metres, args.seed)
    extract(points, layers)
    output = output_directory(args.output)
    # A missing manifest indicates an incomplete run; it cannot be consumed.
    grids = prepare_grids(layers, city, output / "prepared_gis", args.gis_resolution)
    save_rows(output, points)
    write_json(output / "sources.json", layers)
    write_json(output / "splits.json", assignment)
    write_json(output / "prepared_gis.json", grids)
    explore(points, output)
    # Record repeated source-cell signatures across partitions without claiming a buffer.
    shared = {}
    for key in RESEARCH_FACTORS:
        cells = {}
        for row in points:
            if row[key] is not None:
                cells.setdefault(json.dumps(row[f"{key}_cell"], sort_keys=True), set()).add(row["split"])
        shared[key] = sum(len(splits) > 1 for splits in cells.values())
    seal(output, {"stage": "prepared", "sample_origin": "offline_random_grid", "rows": len(points),
                  "release_id": args.release, "source_manifest_sha256": release_meta["manifest_sha256"],
                  "seed": args.seed, "cell_metres": args.cell_metres, "block_metres": args.block_metres,
                  "split_method": "UTM52N origin-aligned blocks; seeded shuffle; approximately 60/20/20 blocks",
                  "shared_native_cells_across_splits": shared,
                  "spatial_limit": "No exclusion buffer; coarse native cells may cross blocks. Review block size and spatial dependence before reporting generalization.",
                  "labels": "not_generated_pending_agricultural_review", "models": "not_trained",
                  "slope": "Supplied percent slope derived from original FABDEM elevation per source methods; upstream derivation not independently repeated",
                  "versions": {name: version(name) for name in ("numpy", "rasterio", "shapely", "pyproj", "scipy", "matplotlib")}})
    return {"output": str(output), "rows": len(points), "labels": "blocked_pending_review"}


def label(args):
    rows, source, layers = read_run(args.dataset, "prepared")
    criteria = load_reviewed(args.criteria, layers)
    for row in rows:
        for crop, _, _ in CROPS:
            row[f"{crop}_label"], row[f"{crop}_comparisons"] = label_row(row, criteria, crop)
    output = output_directory(args.output)
    save_rows(output, rows)
    write_json(output / "sources.json", layers)
    write_json(output / "criteria.json", criteria)
    counts = {crop: {split: {state: sum(row["split"] == split and row[f"{crop}_label"] == state for row in rows) for state in STATES}
                     for split in ("train", "validation", "test")} for crop, _, _ in CROPS}
    write_json(output / "label_counts.json", {"counts": counts, "display_labels": STATE_LABELS})
    seal(output, {"stage": "labeled", "sample_origin": "offline_random_grid", "rows": len(rows),
                  "release_id": source["release_id"], "parent_manifest_sha256": checksum(Path(args.dataset) / "manifest.json"),
                  "criteria_input_sha256": checksum(args.criteria), "criteria_status": "reviewed",
                  "seed": source["seed"], "spatial_limit": source["spatial_limit"],
                  "shared_native_cells_across_splits": source["shared_native_cells_across_splits"]})
    return {"output": str(output), "counts": counts}


def fit(args):
    rows, source, layers = read_run(args.dataset, "labeled")
    criteria = load_reviewed(Path(args.dataset) / "criteria.json", layers)
    # Recompute labels to reject inconsistent target files before fitting.
    for row in rows:
        for crop, _, _ in CROPS:
            if row[f"{crop}_label"] != label_row(row, criteria, crop)[0]:
                raise ValueError("Stored research labels disagree with reviewed criteria")
    from .train import eligible_partitions
    for crop, _, _ in CROPS:
        eligible_partitions(rows, crop)
    output = output_directory(args.output)
    train(rows, criteria, output, source["seed"])
    write_json(output / "criteria.json", criteria)
    write_json(output / "sources.json", layers)
    seal(output, {"stage": "trained_candidates", "sample_origin": "offline_random_grid", "rows": len(rows),
                  "release_id": source["release_id"], "criteria_status": "reviewed", "activation": "disabled",
                  "parent_manifest_sha256": checksum(Path(args.dataset) / "manifest.json"),
                  "spatial_limit": source["spatial_limit"],
                  "shared_native_cells_across_splits": source["shared_native_cells_across_splits"]})
    return {"output": str(output), "candidate_models": 9, "selected_models": 3, "activation": "disabled"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("prepare", help="Extract real unlabelled grid samples and exploratory plots")
    command.add_argument("--database", default=str(PROJECT_ROOT / "instance/selecrop.sqlite3"))
    command.add_argument("--manifest", default=str(DEFAULT_ENVIRONMENT_MANIFEST))
    command.add_argument("--release", required=True)
    command.add_argument("--output", required=True)
    command.add_argument("--cell-metres", type=float, default=1000)
    command.add_argument("--block-metres", type=float, default=5000)
    command.add_argument("--gis-resolution", type=float, default=250)
    command.add_argument("--seed", type=int, default=42)
    command.set_defaults(action=prepare)
    for name, action in (("label", label), ("train", fit)):
        command = commands.add_parser(name)
        command.add_argument("--dataset", required=True)
        command.add_argument("--output", required=True)
        if name == "label":
            command.add_argument("--criteria", required=True)
        command.set_defaults(action=action)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(args.action(args), indent=2, allow_nan=False))
    except (ValueError, OSError, KeyError, StopIteration) as error:
        parser.exit(2, f"Research workflow stopped: {error}\n")


if __name__ == "__main__":
    main()
