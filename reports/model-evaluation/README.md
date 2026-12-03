# Model evaluation reports and figures

The report for the local bundle is in `mati-provisional-001-0dff5311ff64744a/`. The Render deployment includes the corresponding report in `mati-provisional-001-3c63f7cb97fc955d/`. Open `report.html` or download `model_evaluation.zip` for the graphs and source metrics. The app serves the report for its selected bundle under **Criteria & Sources → Model evaluation & reports**, or `/model-evaluation`.

It contains five individual Ube metric PNGs (accuracy, balanced accuracy, precision, recall, F1), three validation/test confusion-matrix PNGs (RF, SVM, GB), a class-distribution chart and explicit not-evaluable figures for Cacao/Robusta. Their missing metrics are N/A, not zero. JSON/CSV reports contain actual calculated agreement with provisional rule-generated labels, not agricultural accuracy.

Each report records the selected bundle and sealed research manifest hashes. The Git ignore rules include an exception for the Render report. To reproduce a new report for a different bundle, run:

```powershell
.venv/Scripts/python.exe -m scripts.generate_model_reports --analysis research/runs/ANALYSIS_VERSION --bundle models/provisional/BUNDLE_VERSION
```

Output is a new directory named by the selected bundle content identity. Existing reports cannot be overwritten. The app validates identity/checksums before displaying or downloading allowlisted files.
