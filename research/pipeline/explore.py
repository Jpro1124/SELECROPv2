"""Descriptive factor plots; categorical codes are never continuous measurements."""
from collections import Counter
import numpy as np

from .data import RESEARCH_FACTORS, write_json

NUMERIC = ("rainfall", "temperature", "elevation", "slope", "ph")


def explore(rows, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.cluster.hierarchy import linkage, dendrogram
    from scipy.spatial.distance import squareform

    matrix = np.array([[row[key] if row[key] is not None else np.nan for key in NUMERIC] for row in rows], dtype=float)
    complete = matrix[np.isfinite(matrix).all(axis=1)]
    active = np.std(complete, axis=0) > 0 if len(complete) > 1 else np.zeros(len(NUMERIC), dtype=bool)
    names = [name for name, keep in zip(NUMERIC, active) if keep]
    summary = {"rows": len(rows), "complete_numeric_rows": len(complete),
               "missing": {key: dict(Counter(row[f"{key}_missing_reason"] for row in rows if row[key] is None)) for key in RESEARCH_FACTORS},
               "categories": {key: dict(Counter(row[key] for row in rows if row[key] is not None)) for key in ("texture", "drainage")},
               "split_rows": dict(Counter(row["split"] for row in rows)),
               "constant_or_unavailable_numeric_factors": [name for name, keep in zip(NUMERIC, active) if not keep],
               "plot_method": "Pearson correlation on listwise complete numeric rows; categorical factors excluded; average-linkage factor clustering using 1-|r|",
               "scope": "Descriptive research only; spatial autocorrelation and causation are not evaluated"}
    if len(names) >= 2:
        correlation = np.corrcoef(complete[:, active], rowvar=False)
        summary["correlation"] = {key: dict(zip(names, values.tolist())) for key, values in zip(names, correlation)}
        figure, axis = plt.subplots(figsize=(7, 6), layout="constrained")
        image = axis.imshow(correlation, vmin=-1, vmax=1, cmap="coolwarm")
        axis.set_xticks(range(len(names)), names, rotation=35, ha="right")
        axis.set_yticks(range(len(names)), names)
        for i in range(len(names)):
            for j in range(len(names)):
                axis.text(j, i, f"{correlation[i, j]:.2f}", ha="center", va="center")
        axis.set_title(f"Environmental factor correlation\n{len(complete)} complete sampled rows")
        figure.colorbar(image, ax=axis, label="Pearson r")
        figure.savefig(output / "correlation_heatmap.png", dpi=160)
        plt.close(figure)
        distance = np.clip(1 - np.abs(correlation), 0, 1)
        np.fill_diagonal(distance, 0)
        distance = (distance + distance.T) / 2
        figure, axis = plt.subplots(figsize=(8, 5), layout="constrained")
        dendrogram(linkage(squareform(distance), method="average"), labels=names, ax=axis)
        axis.set_ylabel("Average linkage distance (1 - |Pearson r|)")
        axis.set_title("Environmental factor clustering")
        figure.savefig(output / "factor_dendrogram.png", dpi=160)
        plt.close(figure)
        summary["plots_status"] = "generated"
    else:
        summary["plots_status"] = "insufficient_nonconstant_numeric_factors"
    write_json(output / "exploration.json", summary)
    return summary
