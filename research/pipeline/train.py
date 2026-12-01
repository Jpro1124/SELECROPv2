"""Nine candidate classifiers after reviewed rules and viable spatial partitions."""
import platform
from collections import Counter

import numpy as np

from selecrop.constants import CROPS
from selecrop.gis import checksum
from .criteria import STATES
from .data import write_json


def metrics(actual, predicted):
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score, precision_score,
                                 recall_score, f1_score, confusion_matrix)
    return {"accuracy": float(accuracy_score(actual, predicted)),
            "balanced_accuracy": float(balanced_accuracy_score(actual, predicted)),
            "precision": float(precision_score(actual, predicted, zero_division=0)),
            "recall": float(recall_score(actual, predicted, zero_division=0)),
            "f1": float(f1_score(actual, predicted, zero_division=0)),
            "confusion_matrix": confusion_matrix(actual, predicted, labels=[0, 1]).tolist(),
            "confusion_order": ["fails_one_or_more", "meets_all"],
            "positive_label": "meets_all"}


def eligible_partitions(rows, crop):
    result = {}
    for split in ("train", "validation", "test"):
        selected = [row for row in rows if row["split"] == split and row.get("spatial_eligible", True) and row[f"{crop}_label"] != "insufficient_data"]
        labels = {row[f"{crop}_label"] for row in selected}
        if labels != set(STATES[:2]):
            raise ValueError(f"Training blocked: {crop}/{split} needs both classes after excluding insufficient_data; counts={dict(Counter(row[f'{crop}_label'] for row in selected))}")
        result[split] = selected
    return result


def assert_spatial_splits(rows):
    blocks, points = {}, set()
    for row in rows:
        if row["point_id"] in points or row["split"] not in ("train", "validation", "test"):
            raise ValueError("Duplicate point or invalid geographic partition")
        points.add(row["point_id"])
        previous = blocks.setdefault(row["block_id"], row["split"])
        if previous != row["split"]:
            raise ValueError("Geographic block crosses partitions")


def train(rows, criteria, output, seed=42, allow_partial=False):
    import joblib
    import sklearn
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder, StandardScaler
    from sklearn.svm import SVC
    from sklearn.utils.class_weight import compute_sample_weight

    assert_spatial_splits(rows)
    # Check every crop before fitting anything; do not silently stratify/reassign blocks.
    partitions, unavailable = {}, {}
    for crop, _, _ in CROPS:
        try:
            partitions[crop] = eligible_partitions(rows, crop)
        except ValueError as error:
            if not allow_partial:
                raise
            unavailable[crop] = str(error)
    report = {"status": "research_candidates_only", "seed": seed, "python": platform.python_version(),
              "sklearn": sklearn.__version__, "numpy": np.__version__, "joblib": joblib.__version__,
              "selection": "validation balanced accuracy first; validation F1 tie-break; fixed algorithm order final tie-break",
              "test_policy": "selection locked before test scoring; no refit or tuning on test data",
              "target": "Reviewed criteria agreement, not observed yield, crop success or field suitability",
              "activation": "disabled; these artifacts cannot activate the web application", "crops": {}}
    if allow_partial:
        report.update(status="provisional_rule_agreement", target="Agreement with user-supplied unvalidated rules, not field outcomes",
                      criteria_status="provisional", expert_reviewed=False)
    for crop, _, _ in CROPS:
        if crop in unavailable:
            report["crops"][crop] = {"status": "not_evaluable", "selected": None, "reason": unavailable[crop],
                "split_counts": {split: dict(Counter(row[f"{crop}_label"] for row in rows if row["split"] == split and row.get("spatial_eligible", True))) for split in ("train", "validation", "test")},
                "candidates": {name: {"status": "not_trained", "validation": None, "test": None, "reason": unavailable[crop]} for name in ("random_forest", "svm", "gradient_boosting")}}
            continue
        features = [key for key, item in criteria["crops"][crop].items() if item["role"] == "required"]
        categorical = [i for i, key in enumerate(features) if key in ("texture", "drainage")]
        numeric = [i for i in range(len(features)) if i not in categorical]
        data = partitions[crop]
        x = {split: np.array([[row[key] for key in features] for row in subset], dtype=object) for split, subset in data.items()}
        y = {split: np.array([int(row[f"{crop}_label"] == "meets_all") for row in subset]) for split, subset in data.items()}
        estimators = {
            "random_forest": RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=seed, n_jobs=1),
            "svm": SVC(kernel="rbf", C=1.0, class_weight="balanced", random_state=seed),
            "gradient_boosting": GradientBoostingClassifier(random_state=seed),
        }
        fitted, results = {}, {}
        for name, estimator in estimators.items():
            preprocessing = ColumnTransformer([
                ("numeric", StandardScaler(), numeric),
                ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
            ])
            pipeline = Pipeline([("preprocessing", preprocessing), ("classifier", estimator)])
            kwargs = {"classifier__sample_weight": compute_sample_weight("balanced", y["train"])} if name == "gradient_boosting" else {}
            pipeline.fit(x["train"], y["train"], **kwargs)
            fitted[name] = pipeline
            results[name] = {"validation": metrics(y["validation"], pipeline.predict(x["validation"])),
                             "parameters": estimator.get_params()}
            joblib.dump(pipeline, output / f"{crop}_{name}.joblib")
        winner = max(results, key=lambda name: (results[name]["validation"]["balanced_accuracy"], results[name]["validation"]["f1"]))
        for name, pipeline in fitted.items():
            results[name]["test"] = metrics(y["test"], pipeline.predict(x["test"]))
        target = output / f"{crop}_selected.joblib"
        joblib.dump(fitted[winner], target)
        report["crops"][crop] = {"status": "evaluated", "selected": winner, "features": features,
                                 "split_counts": {split: dict(Counter(row[f"{crop}_label"] for row in subset)) for split, subset in data.items()},
                                 "excluded_insufficient": sum(row[f"{crop}_label"] == "insufficient_data" for row in rows),
                                 "candidates": results, "selected_file": target.name, "selected_sha256": checksum(target)}
    write_json(output / "evaluation.json", report)
    return report
