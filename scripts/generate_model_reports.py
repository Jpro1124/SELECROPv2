"""Create readable figures/downloads from sealed metrics; never fit new models."""
import argparse
import csv
from html import escape
import json
import math
from pathlib import Path
import zipfile

import numpy as np

from selecrop.config import PROJECT_ROOT
from selecrop.gis import checksum
from research.pipeline.__main__ import read_run
from research.pipeline.data import write_json

METRICS = {"accuracy": "Accuracy", "balanced_accuracy": "Balanced accuracy", "precision": "Precision", "recall": "Recall", "f1": "F1-score"}
ALGORITHMS = {"random_forest": "Random Forest", "svm": "SVM", "gradient_boosting": "Gradient Boosting"}
FORMULAS = {
    "accuracy": "(TP + TN) / (TP + TN + FP + FN)",
    "balanced_accuracy": "(TP / (TP + FN) + TN / (TN + FP)) / 2",
    "precision": "TP / (TP + FP)", "recall": "TP / (TP + FN)",
    "f1": "2TP / (2TP + FP + FN)",
}


def verify_metrics(metrics):
    matrix = metrics["confusion_matrix"]
    if len(matrix) != 2 or any(len(row) != 2 for row in matrix):
        raise ValueError("Expected a 2x2 confusion matrix")
    tn, fp, fn, tp = (*matrix[0], *matrix[1])
    if any(type(value) is not int or value < 0 for value in (tn, fp, fn, tp)) or tn + fp == 0 or tp + fn == 0:
        raise ValueError("Both reference classes and nonnegative counts are required")
    divide = lambda numerator, denominator: numerator / denominator if denominator else 0.0
    expected = {"accuracy": (tp + tn) / (tp + tn + fp + fn),
                "balanced_accuracy": (tp / (tp + fn) + tn / (tn + fp)) / 2,
                "precision": divide(tp, tp + fp), "recall": tp / (tp + fn),
                "f1": divide(2 * tp, 2 * tp + fp + fn)}
    if any(not math.isclose(metrics[key], value, rel_tol=1e-9, abs_tol=1e-12) for key, value in expected.items()):
        raise ValueError("Reported metrics disagree with the confusion matrix")


def render_reports(evaluation, counts, spatial, output, bundle_version, bundle_digest, analysis_digest, evaluation_digest):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    output = Path(output)
    if output.exists():
        raise ValueError("Report directory already exists; preserve prior outputs")
    output.mkdir(parents=True)
    data = {"bundle_version": bundle_version, "evaluation": evaluation, "class_counts": counts,
            "spatial": spatial, "metric_names": METRICS, "formulas": FORMULAS, "algorithm_names": ALGORITHMS,
            "scope": "Agreement with provisional rule-generated labels; not agricultural accuracy", "figures": {}}
    metric_rows = []
    for crop, item in evaluation["crops"].items():
        data["figures"][crop] = []
        if item["status"] != "evaluated":
            figure, axis = plt.subplots(figsize=(9, 3.8), layout="constrained")
            axis.axis("off")
            positives = [counts[crop][split].get("meets_all", 0) for split in ("train", "validation", "test")]
            text = (f"{crop.title()}: NOT EVALUABLE\n\nNo Random Forest, SVM or Gradient Boosting model was fitted.\n"
                    f"Passing labels: training {positives[0]}, validation {positives[1]}, test {positives[2]}.\n"
                    "Both classes are required in every spatial partition.\nMetrics and confusion matrices are unavailable, not zero.")
            axis.text(.5, .5, text, ha="center", va="center", fontsize=12, linespacing=1.7)
            name = f"{crop}_not_evaluable.png"
            figure.savefig(output / name, dpi=160)
            plt.close(figure)
            data["figures"][crop].append({"file": name, "title": "Why models and metrics are unavailable"})
            for algorithm in ALGORITHMS:
                for split in ("validation", "test"):
                    metric_rows.append({"crop": crop, "algorithm": algorithm, "partition": split, "status": "not_evaluable", "selected": False, "reason": item["reason"]})
            continue
        for algorithm, candidate in item["candidates"].items():
            for split in ("validation", "test"):
                verify_metrics(candidate[split])
                tn, fp, fn, tp = (*candidate[split]["confusion_matrix"][0], *candidate[split]["confusion_matrix"][1])
                metric_rows.append({"crop": crop, "algorithm": algorithm, "partition": split, "status": "evaluated", "selected": item["selected"] == algorithm,
                                    **{key: candidate[split][key] for key in METRICS}, "tn": tn, "fp": fp, "fn": fn, "tp": tp})
            figure, axes = plt.subplots(1, 2, figsize=(9, 4.2), layout="constrained")
            for split, axis in zip(("validation", "test"), axes):
                matrix = candidate[split]["confusion_matrix"]
                axis.imshow(matrix, cmap="Blues")
                for i in range(2):
                    for j in range(2):
                        axis.text(j, i, str(matrix[i][j]), ha="center", va="center", fontsize=13)
                axis.set_xticks([0, 1], ["Fails", "Meets"])
                axis.set_yticks([0, 1], ["Fails", "Meets"])
                axis.set_xlabel("Predicted rule label")
                axis.set_ylabel("Reference rule label")
                axis.set_title(split.title())
            figure.suptitle(f"{crop.title()} / {ALGORITHMS[algorithm]} — confusion matrices")
            name = f"{crop}_{algorithm}_confusion.png"
            figure.savefig(output / name, dpi=160)
            plt.close(figure)
            data["figures"][crop].append({"file": name, "title": f"{ALGORITHMS[algorithm]} confusion matrices"})
        for metric, title in METRICS.items():
            figure, axis = plt.subplots(figsize=(8, 4.5), layout="constrained")
            x = np.arange(3)
            for offset, split, color in ((-.18, "validation", "#24583c"), (.18, "test", "#b7974c")):
                values = [item["candidates"][algorithm][split][metric] * 100 for algorithm in ALGORITHMS]
                bars = axis.bar(x + offset, values, .36, label=split.title(), color=color)
                axis.bar_label(bars, labels=[f"{value:.2f}%" for value in values], fontsize=9, padding=3)
            axis.set_xticks(x, list(ALGORITHMS.values()))
            axis.set_ylim(0, 114)
            axis.set_ylabel("Rule-label agreement metric (%)")
            axis.set_title(f"{crop.title()} — {title}\nProvisional rules, spatial holdouts")
            axis.legend(loc="lower right")
            axis.grid(axis="y", alpha=.2)
            name = f"{crop}_{metric}.png"
            figure.savefig(output / name, dpi=160)
            plt.close(figure)
            data["figures"][crop].insert(0, {"file": name, "title": title})
    figure, axes = plt.subplots(1, 3, figsize=(12, 4.5), layout="constrained")
    for axis, (crop, crop_counts) in zip(axes, counts.items()):
        bottom = np.zeros(3)
        for state, color in (("fails_one_or_more", "#b7974c"), ("meets_all", "#24583c"), ("insufficient_data", "#a0a0a0")):
            values = np.array([crop_counts[split].get(state, 0) for split in ("train", "validation", "test")])
            axis.bar([0, 1, 2], values, bottom=bottom, label=state.replace("_", " "), color=color)
            bottom += values
        axis.set_xticks([0, 1, 2], ["Train", "Validation", "Test"])
        axis.set_title(crop.title())
        axis.set_ylabel("Spatially eligible sampled rows")
    axes[-1].legend(fontsize=8)
    figure.suptitle("Label availability after spatial exclusions (missing data shown separately)")
    figure.savefig(output / "class_distribution.png", dpi=160)
    plt.close(figure)
    data["metric_rows"] = metric_rows
    write_json(output / "report.json", data)
    write_json(output / "evaluation.json", evaluation)
    write_json(output / "label_counts.json", counts)
    write_json(output / "spatial_validation.json", spatial)
    columns = ["crop", "algorithm", "partition", "status", "selected", *METRICS, "tn", "fp", "fn", "tp", "reason"]
    with (output / "model_comparison.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader(); writer.writerows(metric_rows)
    explanation = ("Model percentages and evaluation metrics are different. The selected Random Forest averages the trees' leaf class-probability estimates. "
                   "Its predict_proba output is uncalibrated and targets provisional rule labels, not crop success. "
                   "A missing input or absent model has no percentage. Scores here describe held-out rule-label agreement. "
                   "Selection uses validation balanced accuracy, then F1, then fixed algorithm order; test data never select the winner.")
    html = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>SELECROP model evaluation</title><style>body{max-width:1100px;margin:24px auto;padding:16px;font:16px/1.6 system-ui;color:#263a30}img{max-width:100%;height:auto}table{border-collapse:collapse;width:100%;font-size:13px}th,td{padding:6px;border:1px solid #ddd;text-align:left}section{margin:28px 0}code{overflow-wrap:anywhere}</style><h1>SELECROP model evaluation</h1><p>' + escape(data["scope"]) + '</p><p>Bundle: <code>' + escape(bundle_version) + '</code></p><p>' + escape(explanation) + '</p><p><a href="model_comparison.csv">Comparison CSV</a> · <a href="evaluation.json">Evaluation JSON</a></p><img src="class_distribution.png" alt="Rule label class distribution">'
    for crop, item in evaluation["crops"].items():
        html += '<section><h2>' + escape(crop.title()) + '</h2><p>Selected: ' + escape(item["selected"] or "None — not evaluable") + '</p>'
        html += '<table><tr><th>Algorithm</th><th>Partition</th><th>Status</th>' + ''.join('<th>' + escape(title) + '</th>' for title in METRICS.values()) + '</tr>'
        for row in metric_rows:
            if row["crop"] == crop:
                html += '<tr><td>' + escape(ALGORITHMS[row["algorithm"]]) + '</td><td>' + row["partition"] + '</td><td>' + row["status"] + '</td>' + ''.join('<td>' + (f'{row[key] * 100:.2f}%' if key in row else 'N/A') + '</td>' for key in METRICS) + '</tr>'
        html += '</table>'
        html += ''.join('<figure><img src="' + entry["file"] + '" alt="' + escape(entry["title"]) + '"><figcaption>' + escape(entry["title"]) + '</figcaption></figure>' for entry in data["figures"][crop]) + '</section>'
    html += '<h2>How metrics are calculated</h2><p>Positive class: Meets All. Confusion matrices: actual rows, predicted columns; order Fails, Meets. TP=true positive, TN=true negative, FP=false positive, FN=false negative.</p><ul>' + ''.join('<li>' + escape(METRICS[key] + ': ' + value) + '</li>' for key, value in FORMULAS.items()) + '</ul><p><a href="https://scikit-learn.org/1.8/modules/generated/sklearn.ensemble.RandomForestClassifier.html">Random Forest probability documentation</a> · <a href="https://scikit-learn.org/1.8/modules/calibration.html">Probability calibration</a></p></html>'
    (output / "report.html").write_text(html, encoding="utf-8")
    (output / "README.txt").write_text("Open report.html for all figures and formulas. Raw CSV metrics are fractions (0–1); charts/tables display percentages.\n" + explanation, encoding="utf-8")
    with zipfile.ZipFile(output / "model_evaluation.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(output.iterdir()):
            if path.is_file() and path.suffix != ".zip":
                archive.write(path, path.name)
    write_json(output / "manifest.json", {"bundle_version": bundle_version, "bundle_sha256": bundle_digest,
        "analysis_manifest_sha256": analysis_digest, "evaluation_sha256": evaluation_digest,
        "files": {path.name: checksum(path) for path in sorted(output.iterdir()) if path.is_file()}})
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis", required=True)
    parser.add_argument("--bundle", required=True)
    args = parser.parse_args()
    analysis, bundle = Path(args.analysis).resolve(), Path(args.bundle).resolve()
    try:
        _, _, _ = read_run(analysis, "provisional_candidates")
        spec = json.loads((bundle / "bundle.json").read_text())
        digest = checksum(bundle / "bundle.json")
        if spec["research_manifest_sha256"] != checksum(analysis / "manifest.json") or spec["artifacts"]["evaluation.json"] != checksum(analysis / "evaluation.json"):
            raise ValueError("Analysis and bundle identities differ")
        bundle_version = spec["version"] + "-" + digest[:16]
        output = PROJECT_ROOT / "reports/model-evaluation" / bundle_version
        render_reports(json.loads((analysis / "evaluation.json").read_text()), json.loads((analysis / "label_counts.json").read_text()),
                       json.loads((analysis / "spatial_validation.json").read_text()), output, bundle_version, digest,
                       checksum(analysis / "manifest.json"), spec["artifacts"]["evaluation.json"])
        print(json.dumps({"output": str(output), "html": str(output / "report.html"), "zip": str(output / "model_evaluation.zip")}, indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f"Report generation stopped: {error}\n")


if __name__ == "__main__":
    main()
