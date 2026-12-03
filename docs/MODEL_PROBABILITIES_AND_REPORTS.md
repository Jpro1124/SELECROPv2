# Model percentages and evaluation reports — 2026-12-03

Previously the API exposed only the selected classifier's class prediction, and the UI did not expose the existing CSV/JSON/three confusion figures clearly. The current update adds explicit class-probability estimates, an in-app evaluation page, five metric charts, status figures and a downloadable report ZIP. No model was retrained, no label/split was changed, and no metrics were fabricated.

## What the percentages mean

The selected Ube Random Forest is a fitted preprocessing/classifier pipeline. The six point values go through its training-fitted numeric scaling and texture encoding. `predict_proba` returns an estimate for each class; the backend reads the actual `classes_` order instead of assuming column 1 always represents class 1.

The result card shows:

- **Model confidence in predicted rule label:** the estimated probability assigned to the predicted class (Meets or Fails).
- **Probability of Meets All:** the estimated probability of class 1, even when the predicted class is Fails.

For example, if the predicted class is Fails with probability 0.98, confidence in that prediction is 98%, while the Meets All probability is 2%. An unavailable classifier or missing required input has no percentage; it is not reported as 0%. Invalid/nonfinite/out-of-range probabilities fail as an inference/configuration problem. Estimators that do not expose probabilities retain a prediction with an explicit score-unavailable reason; the existing comparison SVM was trained without probability estimation.

For the current 300-tree Random Forest, each tree produces a class-probability estimate at the point's leaf, and the forest averages the tree estimates. The predicted class has the highest forest probability estimate. This follows [scikit-learn 1.8 RandomForestClassifier documentation](https://scikit-learn.org/1.8/modules/generated/sklearn.ensemble.RandomForestClassifier.html#sklearn.ensemble.RandomForestClassifier.predict_proba).

These are **uncalibrated estimates of the provisional rule labels**. They do not measure the probability of successful cultivation, yields, profitability or expert-confirmed suitability. Calibration would require additional properly separated validation work; it has not been silently fitted using test data. See [probability calibration](https://scikit-learn.org/1.8/modules/calibration.html). A 100% rule-agreement evaluation score is different from a per-point probability and is not 100% field accuracy.

API additions on each provisional crop's `model`: `probabilities` (Meets/Fails or null), `predicted_class_probability` (0–1 or null), `probability_calibrated:false`, `probability_method`, `probability_unavailable_reason` and `probability_interpretation`. Required missing values skip both `predict` and `predict_proba`; direct rules and recommendation guards are unchanged.

## Where to find the generated files

Restart Flask and refresh to load the updated backend/template/JavaScript. Open **Criteria & Sources → Open model evaluation & reports**, or follow **View evaluation charts & downloads** in the recommendation result. Direct local route: `/model-evaluation`. Report links pin the current model-bundle identity; changing the selection requires a fresh report page.

Current directory: `reports/model-evaluation/mati-provisional-001-0dff5311ff64744a/`.

| File(s) | Contents |
| --- | --- |
| `report.html` | Standalone report with tables, all figures and formulas |
| `model_evaluation.zip` | HTML, PNGs, CSV/JSON and README together |
| `ube_accuracy.png` | Validation/test accuracy for RF, SVM and GB |
| `ube_balanced_accuracy.png` | Validation/test balanced accuracy |
| `ube_precision.png` | Validation/test positive-class precision |
| `ube_recall.png` | Validation/test positive-class recall |
| `ube_f1.png` | Validation/test positive-class F1 |
| `ube_random_forest_confusion.png` | RF validation/test confusion matrices |
| `ube_svm_confusion.png` | SVM validation/test confusion matrices |
| `ube_gradient_boosting_confusion.png` | GB validation/test confusion matrices |
| `cacao_not_evaluable.png`, `robusta_not_evaluable.png` | Why no model, performance percentages or confusion counts can be provided |
| `class_distribution.png` | Counts by crop, geographic partition and label/missing state |
| `model_comparison.csv`, `evaluation.json` | Raw calculated scores, confusion counts, selection and model parameters |
| `label_counts.json`, `spatial_validation.json`, `report.json` | Class support, geographic constraints and report data |
| `manifest.json` | Model/research identities and generated-file checksums |

Raw CSV/JSON metric values remain fractions from 0 to 1; tables/charts multiply by 100 for display. The report script verifies every evaluated metric against its confusion matrix before plotting. Cacao/Robusta are explicitly N/A because class support is inadequate; nothing was trained to manufacture percentages for them. The current source metrics and spatial evaluation remain the ones documented in [the provisional study](PROVISIONAL_MODELING_2026-12-02.md).

## Metric calculations

Positive class is Meets All. A confusion matrix has reference labels in rows and predicted labels in columns, ordered Fails, Meets: `[[TN, FP], [FN, TP]]`.

| Metric | Calculation |
| --- | --- |
| Accuracy | `(TP + TN) / (TP + TN + FP + FN)` |
| Balanced accuracy | `(TP/(TP+FN) + TN/(TN+FP)) / 2` |
| Precision | `TP / (TP + FP)` |
| Recall | `TP / (TP + FN)` |
| F1 | `2TP / (2TP + FP + FN)` |

Selection still uses validation balanced accuracy, then validation F1, then fixed algorithm order. Tests are not used for selection. These metrics are defined in [scikit-learn's classification metric documentation](https://scikit-learn.org/1.8/modules/model_evaluation.html#classification-metrics). Readouts apply only to rule-label agreement, not independent agricultural outcomes.

## Regenerate from another completed run

```powershell
.venv/Scripts/python.exe -m scripts.generate_model_reports --analysis research/runs/mati-250m-provisional-analysis-v2 --bundle models/provisional/mati-current-v2
```

The current report already exists, so rerunning with that same output identity intentionally refuses overwrite. Use the appropriate new analysis/bundle version for new results. The command verifies the sealed analysis and source bundle identities, then creates a separate derived report; it never changes sealed research/model artifacts. No guest locations, new model selection, production activation, commit, push or publication is performed by this feature.
