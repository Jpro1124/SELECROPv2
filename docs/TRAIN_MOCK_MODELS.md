# Train temporary demo model files

The original `models/mock/crop_models.json` is a deterministic placeholder and is not fitted. The new `scripts/train_mock_models.py` command actually fits Random Forest, RBF SVM and Gradient Boosting for each crop and exports three selected scikit-learn pipelines. This is isolated **synthetic demo training**, not the Mati scientific study or final agricultural inference.

## Train

From the repository root in PowerShell:

```powershell
.venv/Scripts/python.exe -m pip install -r requirements-research.txt
.venv/Scripts/python.exe -m scripts.train_mock_models --output models/mock/generated/demo-v2 --rows 1500 --seed 42
```

The existing `models/mock/generated/demo-v1/` was already generated locally using the same rows/seed. Use a new output directory for another run; overwriting is rejected. Generated files are ignored by Git and are not published or deployed by this command.

```text
models/mock/generated/demo-v1/
  cacao.joblib              # selected fitted pipeline
  robusta.joblib            # selected fitted pipeline
  ube.joblib                # selected fitted pipeline
  candidates/              # nine algorithm/crop fitted pipelines
  bundle.json              # source/schema/dependency versions and artifact hashes
  evaluation.json          # measured synthetic-only comparison scores
  fixture_spec.json        # explicitly fictional reference checks
  synthetic_data.jsonl     # generated features, labels and split assignments
```

The first 1,500-row run selected Gradient Boosting for all three crops using validation balanced accuracy then F1. This is an observed result on a fictional task, not an algorithm recommendation for agriculture or evidence of crop accuracy. All three candidates are evaluated for each crop. Test scores are computed after locking selection and never used for fitting/selection.

## Use the files locally in mock mode

Restart Flask from the same PowerShell terminal with the selected generated bundle:

```powershell
$env:MOCK_TRAINED_BUNDLE = "models/mock/generated/demo-v1"
.venv/Scripts/python.exe app.py
```

Open Assess a Location → Filter search → Data mode → **Temporary mock model · Simulated**, choose a scenario, select a point inside Mati and choose Recommend Crops. Default real-profile mode still extracts real data and reports final trained-model unavailability. Production still fails explicitly. The environment setting chooses only which mock implementation to use; it does not switch all assessments to mock mode or activate a production model.

To use the original JSON placeholder again, stop Flask, then:

```powershell
Remove-Item Env:MOCK_TRAINED_BUNDLE -ErrorAction SilentlyContinue
.venv/Scripts/python.exe app.py
```

Only configure trusted locally generated bundles under `models/mock/generated/`. The loader checks declared synthetic scope, feature order, units, source fixture identity, dependency versions and file hashes before loading selected joblib artifacts. A configured missing/changed/incompatible bundle gives a service error; it does not fall back silently. New bundle content changes the pinned mock model version. Install research dependencies wherever an explicitly configured demo is run; the ordinary app does not require scikit-learn for its default JSON placeholder.

## What is being learned

The generator takes fictional feature centers from the existing mock schema, adds random variations and uses arbitrary numeric half-widths `[200, 2, 40, 4, 0.4]` in the declared feature units. A crop's synthetic positive label requires those fictional ranges and its mock texture category to pass. Negative examples change a numeric value or use a fictional mismatch category. These widths are **not crop requirements** and do not come from the manuscript, an expert, GIS extraction or the 905-point real dataset.

All crops share one seeded random 60/20/20 synthetic-row assignment. This is not a geographic research split; there are no coordinates in the synthetic dataset. Scaling and one-hot encoding fit training rows only. Every crop/partition must have both classes before fitting. Models are actual fitted estimators with `trained: true`, but retain `simulated: true`, `training_scope: synthetic_demo_only` and `agriculturally_validated: false`.

Runtime missing required factors skip estimator prediction and return `insufficient_data` with null prediction. Numeric zero is retained as a value. Factor details show the direct fictional reference checks, not learned feature contributions; `reference_status` and `agrees_with_demo_reference` expose whether a classifier output agrees with those checks. No confidence, field accuracy or agricultural validity is asserted.

For real training, continue the separate reviewed criteria, source preparation, spatial sampling and evaluation workflow in [DATA_MODELING](DATA_MODELING.md). Mock training never authenticates a reviewer, generates study labels or activates any real model release, and public requests never become training records.
