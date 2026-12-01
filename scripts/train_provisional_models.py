"""Label real Mati grid rows with unvalidated requirements and compare models."""
import argparse
import csv
from importlib.metadata import version
import json
from pathlib import Path
import shutil

from selecrop.config import PROJECT_ROOT
from selecrop.constants import CROPS, FACTOR_KEYS
from selecrop.gis import checksum
from selecrop.models.provisional_rules import adopt_draft, label, DISPLAY_STATES
from research.pipeline.__main__ import read_run, output_directory, save_rows, seal
from research.pipeline.data import write_json
from research.pipeline.spatial import separate
from research.pipeline.train import train


def export_comparison(report, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    columns = ["crop", "algorithm", "partition", "status", "selected", "accuracy", "balanced_accuracy", "precision", "recall", "f1", "tn", "fp", "fn", "tp", "reason"]
    with (output / "model_comparison.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for crop, item in report["crops"].items():
            for algorithm, result in item["candidates"].items():
                for split in ("validation", "test"):
                    row = {"crop": crop, "algorithm": algorithm, "partition": split, "status": item["status"], "selected": item["selected"] == algorithm, "reason": item.get("reason")}
                    metrics = result[split]
                    if metrics is not None:
                        row.update({key: metrics[key] for key in ("accuracy", "balanced_accuracy", "precision", "recall", "f1")})
                        matrix = metrics["confusion_matrix"]
                        row.update(dict(zip(("tn", "fp", "fn", "tp"), (*matrix[0], *matrix[1]))))
                    writer.writerow(row)
                if result["validation"] is not None:
                    figure, axes = plt.subplots(1, 2, figsize=(8, 4), layout="constrained")
                    for split, axis in zip(("validation", "test"), axes):
                        matrix = result[split]["confusion_matrix"]
                        axis.imshow(matrix, cmap="Blues")
                        for i in range(2):
                            for j in range(2):
                                axis.text(j, i, str(matrix[i][j]), ha="center", va="center")
                        axis.set_xticks([0, 1], ["Fails", "Meets"])
                        axis.set_yticks([0, 1], ["Fails", "Meets"])
                        axis.set_xlabel("Predicted rule label")
                        axis.set_ylabel("Reference rule label")
                        axis.set_title(split.title())
                    figure.suptitle(f"{crop} / {algorithm} — provisional rule agreement")
                    figure.savefig(output / f"{crop}_{algorithm}_confusion.png", dpi=150)
                    plt.close(figure)


def run(dataset, draft, output, buffer_metres=1000):
    rows, source, layers = read_run(dataset, "prepared")
    criteria = adopt_draft(draft)
    spatial = separate(rows, source["block_metres"], buffer_metres)
    for row in rows:
        row["environment_release"] = source["release_id"]
        row["criteria_version"] = criteria["version"]
        for crop, _, _ in CROPS:
            state, comparisons = label(row, criteria, crop)
            row[crop + "_label"] = state
            row[crop + "_label_name"] = DISPLAY_STATES[state]
            row[crop + "_target"] = None if state == "insufficient_data" else int(state == "meets_all")
            row[crop + "_comparisons"] = comparisons
            for key, comparison in comparisons.items():
                row[f"{crop}_{key}_state"] = comparison
    target = output_directory(output)
    save_rows(target, rows)
    write_json(target / "criteria.json", criteria)
    write_json(target / "sources.json", layers)
    write_json(target / "spatial_validation.json", spatial)
    counts = {crop: {split: {state: sum(row["split"] == split and row[crop + "_label"] == state and (row["spatial_eligible"] or split == "all") for row in rows) for state in DISPLAY_STATES}
                     for split in ("train", "validation", "test")} for crop, _, _ in CROPS}
    for crop, _, _ in CROPS:
        counts[crop]["all_samples"] = {state: sum(row[crop + "_label"] == state for row in rows) for state in DISPLAY_STATES}
    write_json(target / "label_counts.json", counts)
    report = train(rows, criteria, target, source["seed"], allow_partial=True)
    export_comparison(report, target)
    write_json(target / "dataset_dictionary.json", {"feature_units": {key: layers[key]["metadata"]["unit"] for key in FACTOR_KEYS},
               "labels": DISPLAY_STATES, "binary_target": {"0": "fails_one_or_more", "1": "meets_all", "blank": "insufficient_data"},
               "spatial_eligible": "Only true rows enter training/validation/test; excluded rows retain original geographic assignment",
               "target_scope": "Provisional rule agreement; not observed agronomic performance", "expert_reviewed": False})
    seal(target, {"stage": "provisional_candidates", "sample_origin": "offline_random_grid", "rows": len(rows),
                  "release_id": source["release_id"], "criteria_status": "provisional", "expert_reviewed": False,
                  "parent_manifest_sha256": checksum(Path(dataset) / "manifest.json"), "criteria_source_sha256": checksum(draft),
                  "training_script_sha256": checksum(__file__), "seed": source["seed"], "cell_metres": source["cell_metres"],
                  "spatial_validation": spatial, "production_activation": False})
    return target, report, criteria, layers, source


def export_bundle(result, directory):
    target, report, criteria, layers, source = result
    directory = Path(directory).resolve()
    allowed = PROJECT_ROOT / "models/provisional"
    if not directory.is_relative_to(allowed) or directory == allowed or directory.exists():
        raise ValueError("Use a new models/provisional/ bundle directory")
    directory.mkdir(parents=True)
    for name in ("criteria.json", "sources.json", "evaluation.json", "model_comparison.csv", "spatial_validation.json"):
        shutil.copy2(target / name, directory / name)
    selected = {}
    for crop, item in report["crops"].items():
        selected[crop] = {"status": item["status"], "algorithm": item["selected"], "reason": item.get("reason"), "file": None}
        if item["selected"]:
            shutil.copy2(target / item["selected_file"], directory / f"{crop}.joblib")
            selected[crop]["file"] = f"{crop}.joblib"
    artifacts = {path.name: checksum(path) for path in sorted(directory.iterdir()) if path.is_file()}
    write_json(directory / "bundle.json", {"schema_version": 1, "kind": "provisional_real_rule_agreement", "version": "mati-provisional-001",
        "simulated": False, "expert_reviewed": False, "production_activation": False,
        "criteria_version": criteria["version"], "training_release": source["release_id"], "feature_order": list(FACTOR_KEYS),
        "source_hashes": {key: layers[key]["checksum"] for key in (*FACTOR_KEYS, "boundary")}, "selected": selected,
        "research_manifest_sha256": checksum(target / "manifest.json"),
        "versions": {package: version(package) for package in ("scikit-learn", "numpy", "joblib", "scipy")}, "artifacts": artifacts})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--criteria", default="data/crop_requirements/draft/manuscript_2026-12-01.json")
    parser.add_argument("--output", required=True)
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--buffer-metres", type=float, default=1000)
    args = parser.parse_args()
    try:
        result = run(args.dataset, args.criteria, args.output, args.buffer_metres)
        export_bundle(result, args.bundle)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(2, f"Provisional analysis stopped: {error}\n")
    print(json.dumps({"dataset": str(result[0] / "rows.csv"), "bundle": args.bundle,
                      "crops": {crop: {"status": item["status"], "selected": item["selected"], "reason": item.get("reason")} for crop, item in result[1]["crops"].items()}}, indent=2))


if __name__ == "__main__":
    main()
