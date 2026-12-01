"""Train isolated demo classifiers on generated fictional rows, never Mati data."""
import argparse
from collections import Counter
from importlib.metadata import version
import json
from pathlib import Path
import platform

import numpy as np

from selecrop.config import PROJECT_ROOT
from selecrop.constants import CROPS, FACTOR_KEYS
from selecrop.gis import checksum
from selecrop.models.mock import MockCropModels, MODEL_PATH

GENERATED_ROOT = PROJECT_ROOT / "models/mock/generated"
# Arbitrary demonstration widths, not agronomic ranges or manuscript criteria.
DEMO_WIDTHS = [200.0, 2.0, 40.0, 4.0, .4]


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def synthetic_rows(count, seed, spec):
    """Independent generated vectors with fictional labels; no coordinates/guests."""
    if type(count) is not int or not 120 <= count <= 100000:
        raise ValueError("Choose 120–100000 synthetic rows")
    rng = np.random.default_rng(seed)
    rows = []
    for index in range(count):
        anchor = spec["crops"][CROPS[index % len(CROPS)][0]]["expected"]
        values = [float(value + rng.uniform(-.8, .8) * width) for value, width in zip(anchor[:-1], DEMO_WIDTHS)]
        texture = anchor[-1]
        if index % 2:
            changed = int(rng.integers(0, 6))
            if changed == 5:
                texture = "Sand"  # Arbitrary negative fixture category.
            else:
                values[changed] = float(anchor[changed] + rng.choice([-1, 1]) * rng.uniform(1.2, 3) * DEMO_WIDTHS[changed])
        row = {"sample_id": f"synthetic-{index:06d}", **dict(zip(FACTOR_KEYS, [*values, texture]))}
        for crop, _, _ in CROPS:
            expected = spec["crops"][crop]["expected"]
            passed = (texture == expected[-1] and all(abs(value - target) <= width
                      for value, target, width in zip(values, expected[:-1], DEMO_WIDTHS)))
            row[f"{crop}_label"] = int(passed)
        rows.append(row)
    order = rng.permutation(count)
    train_end, val_end = int(count * .6), int(count * .8)
    for index, row_index in enumerate(order):
        rows[row_index]["split"] = "train" if index < train_end else "validation" if index < val_end else "test"
    return rows


def scores(actual, predicted):
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score, precision_score,
                                 recall_score, f1_score, confusion_matrix)
    return {"accuracy": float(accuracy_score(actual, predicted)),
            "balanced_accuracy": float(balanced_accuracy_score(actual, predicted)),
            "precision": float(precision_score(actual, predicted, zero_division=0)),
            "recall": float(recall_score(actual, predicted, zero_division=0)),
            "f1": float(f1_score(actual, predicted, zero_division=0)),
            "confusion_matrix": confusion_matrix(actual, predicted, labels=[0, 1]).tolist()}


def train_demo(output, count=1500, seed=42):
    """Fit nine real estimators against synthetic labels; this never activates them."""
    import joblib
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    from sklearn.svm import SVC
    from sklearn.utils.class_weight import compute_sample_weight

    spec = MockCropModels().spec
    rows = synthetic_rows(count, seed, spec)
    partitions = {split: [row for row in rows if row["split"] == split] for split in ("train", "validation", "test")}
    for crop, _, _ in CROPS:
        for split, subset in partitions.items():
            if {row[f"{crop}_label"] for row in subset} != {0, 1}:
                raise ValueError(f"Synthetic {crop}/{split} lacks both classes; choose more rows")
    output = Path(output).resolve()
    if output.exists():
        raise ValueError("Output already exists; choose a new demo version directory")
    output.mkdir(parents=True)
    (output / "candidates").mkdir()
    x = {split: np.array([[row[key] for key in FACTOR_KEYS] for row in subset], dtype=object) for split, subset in partitions.items()}
    evaluation = {"scope": "synthetic_demo_only", "agricultural_validity": False,
                  "note": "Scores measure reproduction of arbitrary fictional labels, not agronomic accuracy",
                  "split_method": "seeded random 60/20/20 synthetic rows; no geographic or real-source claim",
                  "selection": "validation balanced accuracy first, validation F1 tie-break, fixed algorithm order final tie-break",
                  "test_policy": "winner locked before test scoring; no test fitting or refit",
                  "confusion_order": ["fails_one_or_more", "meets_all"], "positive_label": "meets_all", "crops": {}}
    selected = {}
    for crop, _, _ in CROPS:
        y = {split: np.array([row[f"{crop}_label"] for row in subset]) for split, subset in partitions.items()}
        estimators = {
            "random_forest": RandomForestClassifier(n_estimators=150, class_weight="balanced", random_state=seed, n_jobs=1),
            "svm": SVC(C=1.0, kernel="rbf", class_weight="balanced", random_state=seed),
            "gradient_boosting": GradientBoostingClassifier(random_state=seed),
        }
        models, results = {}, {}
        for name, estimator in estimators.items():
            preprocessing = ColumnTransformer([
                ("numeric", StandardScaler(), list(range(5))),
                ("texture", OneHotEncoder(handle_unknown="ignore", sparse_output=False), [5]),
            ])
            model = Pipeline([("preprocessing", preprocessing), ("classifier", estimator)])
            kwargs = {"classifier__sample_weight": compute_sample_weight("balanced", y["train"])} if name == "gradient_boosting" else {}
            model.fit(x["train"], y["train"], **kwargs)
            results[name] = {"validation": scores(y["validation"], model.predict(x["validation"])), "parameters": estimator.get_params()}
            models[name] = model
            joblib.dump(model, output / "candidates" / f"{crop}_{name}.joblib")
        winner = max(results, key=lambda name: (results[name]["validation"]["balanced_accuracy"], results[name]["validation"]["f1"]))
        for name, model in models.items():
            results[name]["test"] = scores(y["test"], model.predict(x["test"]))
        joblib.dump(models[winner], output / f"{crop}.joblib")
        selected[crop] = {"file": f"{crop}.joblib", "algorithm": winner}
        evaluation["crops"][crop] = {"selected": winner, "candidates": results,
                                   "class_counts": {split: dict(Counter(str(row[f"{crop}_label"]) for row in subset)) for split, subset in partitions.items()}}
    with (output / "synthetic_data.jsonl").open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
    write_json(output / "evaluation.json", evaluation)
    write_json(output / "fixture_spec.json", {"scope": "synthetic_demo_only", "spec": spec, "numeric_half_widths": DEMO_WIDTHS})
    artifacts = {path.relative_to(output).as_posix(): checksum(path) for path in sorted(output.rglob("*")) if path.is_file()}
    bundle = {"schema_version": 1, "kind": "synthetic_trained_mock", "training_scope": "synthetic_demo_only",
              "simulated": True, "trained": True, "agriculturally_validated": False,
              "version": "synthetic-mock-001", "seed": seed, "rows": count, "feature_order": list(FACTOR_KEYS),
              "units": spec["units"], "fixture_sha256": checksum(MODEL_PATH),
              "versions": {name: version(name) for name in ("numpy", "scikit-learn", "joblib", "scipy")},
              "python": platform.python_version(), "training_code_sha256": checksum(__file__),
              "selected": selected, "artifacts": artifacts, "production_activation": False}
    write_json(output / "bundle.json", bundle)
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="New directory beneath models/mock/generated/")
    parser.add_argument("--rows", type=int, default=1500)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    output = Path(args.output).resolve()
    if not output.is_relative_to(GENERATED_ROOT.resolve()) or output == GENERATED_ROOT.resolve():
        parser.error("Keep generated demos beneath models/mock/generated/")
    try:
        bundle = train_demo(output, args.rows, args.seed)
    except (OSError, ValueError, ImportError) as error:
        parser.exit(2, f"Mock training stopped: {error}\n")
    print(json.dumps({"output": str(output), "rows": bundle["rows"], "candidate_models": 9,
                      "selected_models": bundle["selected"], "scope": "synthetic_demo_only", "activated": False}, indent=2))


if __name__ == "__main__":
    main()
