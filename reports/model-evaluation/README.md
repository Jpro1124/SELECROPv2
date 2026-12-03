# Model evaluation reports and figures

The current generated report is in `mati-provisional-001-0dff5311ff64744a/`. Open `report.html` or download `model_evaluation.zip` for all graphs and source metrics. The same content is available in the app under **Criteria & Sources → Open model evaluation & reports**, or `/model-evaluation`.

It contains five individual Ube metric PNGs (accuracy, balanced accuracy, precision, recall, F1), three validation/test confusion-matrix PNGs (RF, SVM, GB), a class-distribution chart and explicit not-evaluable figures for Cacao/Robusta. Their missing metrics are N/A, not zero. JSON/CSV reports contain actual calculated agreement with provisional rule-generated labels, not agricultural accuracy.

These derived reports bind the selected bundle and sealed research manifest hashes. They do not modify or retrain model files. Generated version directories are ignored by Git and are not published automatically. To reproduce a new report for a different bundle:

```powershell
.venv/Scripts/python.exe -m scripts.generate_model_reports --analysis research/runs/ANALYSIS_VERSION --bundle models/provisional/BUNDLE_VERSION
```

Output is a new directory named by the selected bundle content identity. Existing reports cannot be overwritten. The app validates identity/checksums before displaying or downloading allowlisted files.
