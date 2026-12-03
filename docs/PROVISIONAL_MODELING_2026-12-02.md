# Current requirements on real Mati data — provisional analysis

**Report/UI extension (2026-12-03):** [Model probabilities and report downloads](MODEL_PROBABILITIES_AND_REPORTS.md) documents the new uncalibrated prediction percentages, all five metric PNGs, three Ube confusion figures and ZIP/HTML report. Open Criteria & Sources → Model evaluation & reports. These are derived from the existing sealed results below; no model, labels or scores were changed.

The current user-supplied requirements are now used for **provisional real-data screening and rule-agreement modeling**. They have not been professionally reviewed or agriculturally validated. No threshold was changed to create favorable labels. This explicit provisional path is separate from both synthetic mocks and the existing reviewed-criteria training gate. Production remains blocked.

## Files and current local configuration

| Artifact | Location |
| --- | --- |
| Labeled dataset CSV | `research/runs/mati-250m-provisional-analysis-v2/rows.csv` |
| Structured rows and per-factor checks | Same run's `rows.jsonl` |
| Class counts | Same run's `label_counts.json` |
| Algorithm/partition metrics CSV | Same run's `model_comparison.csv` |
| Full parameters, metrics and confusion counts | Same run's `evaluation.json` |
| Three Ube confusion-matrix figures | Same run's `ube_*_confusion.png` |
| Spatial exclusions and leakage checks | Same run's `spatial_validation.json` |
| Column/label definitions | Same run's `dataset_dictionary.json` |
| Native sources, hashes, periods and units | Same run's `sources.json` |
| Selected runtime bundle | `models/provisional/mati-current-v2/` |
| Selected fitted model | `models/provisional/mati-current-v2/ube.joblib` |
| Preparation/heatmap/dendrogram | `research/runs/mati-250m-provisional-prepared-v1/` |

There is no selected Cacao or Robusta model file, because their labels cannot support the requested spatial comparison. Comparison CSV rows for them explicitly say `not_evaluable` and leave metrics blank. Generated binary/data runs remain local and ignored by Git. The earlier provisional v1 is preserved as a historical run; v2 gives the criteria a content-addressed identity as well as the bundle's content identity.

SQLite's `provisional_model_bundle` setting now selects `models/provisional/mati-current-v2/` locally. Bundle identity is `mati-provisional-001-0dff5311ff64744a`. The original environmental release remains `environment-2311a822f7761b7c`; its source files, registry rows and checksums are unchanged. No reviewed criterion/model release is claimed. Backups were made before the two local selection updates; the original pre-selection backup is `instance/backups/before-provisional-20261201T160917796154Z.sqlite3` (UTC timestamp).

Restart Flask and refresh the browser. The default **Real profile · Provisional rules & model** option now shows actual environmental values, direct provisional rule checks and available model predictions. Criteria & Sources displays the current requirements. Mock mode continues to use its separate fictional inputs/models. Production still returns `configuration_not_ready`.

## Sampling and geographic separation

Prepared **12,178 locations**, one uniform random point in each positive-area intersection between the actual validated Mati polygon and a 250 m EPSG:32652 grid, seed 42. All points are inside the validated city geometry. Native containing-cell extraction supplies real values; no random environmental values, interpolation, imputation, boundary invention or guest records are used. Increasing point density does not increase the analytical resolution or independence of the coarser rasters. Partial coastal cells count as one sample, so counts are not area percentages.

The fixed seeded geographic assignment uses 67 blocks of 5 km and the same assignment for every algorithm/crop. Before training, exclude points less than 1 km from any differently assigned block. This creates at least 2 km clearance between retained points in adjoining partitions. Then remove lower-priority records if any of the six factors' native cells still crosses partitions (test, then validation, then train priority, without labels). The audit finds **zero shared core native cells** after exclusions. The actual run needed only the geometric buffer to achieve this; the native-cell purge removed no extra rows.

| Partition | Retained spatial rows | Complete six-factor rows used for viable crop models |
| --- | ---: | ---: |
| Training | 4,829 | 4,274 |
| Validation | 1,155 | 997 |
| Test | 1,519 | 1,320 |
| Total | 7,503 | 6,591 |

The CSV retains all 12,178 points and their original partition. The 4,675 buffer-excluded rows have `spatial_eligible=False` and an explicit reason; they never enter fitting/evaluation. Required missing data are additionally excluded for the affected crop. Buffers/native-cell separation reduce dependence; they do not prove independence at every spatial scale or provide field validation. This is one geographically blocked held-out validation/test design, not repeated/nested spatial cross-validation.

## Rule-generated labels and class limits

All six supplied factors are required for this user-authorized provisional analysis. Ancillary drainage values remain in the research extraction but are excluded from these labels and model inputs. Texture is matched to exact category names; `Heavy clay` is not silently mapped to `Clay`. Existing source labels and missing reasons remain unchanged. Robusta's temperature maximum remains **20.5°C**, Cacao/Robusta slope is `0 <= slope < 8%`, and Ube slope is `0 <= slope <= 15%`.

| Crop | Meets all, all sampled rows | Fails one or more | Insufficient data |
| --- | ---: | ---: | ---: |
| Cacao | 3 | 10,798 | 1,377 |
| Robusta coffee | 0 | 10,801 | 1,377 |
| Ube | 2,670 | 8,131 | 1,377 |

`*_label` contains the exact public states, `*_label_name` gives their display names, and `*_target` is 1 for meets, 0 for fails and blank/null for insufficient data. Per-crop/per-factor state columns explain each generated label. A missing required value overrides known failures. These are labels from supplied provisional rules, not observed crop outcomes.

All three Cacao-positive points fall in the validation partition, with none in training/test. Robusta has no passing point because every sampled available temperature exceeds its maximum. No meaningful two-class comparison or best-performing model can be selected for either crop using this fixed spatial design. More points in the same native cells, synthetic positives, threshold changes or a label-driven split change cannot be presented as a solution. Review the requirements and sampling support before attempting a scientific three-crop comparison. No class, score or trained model was fabricated to fill that gap.

## Ube algorithm comparison

Three actual pipelines were fitted on the same 4,274 complete training rows. Numeric standardization and texture one-hot encoding fit training rows only. RF uses 300 trees/balanced class weights; SVM uses RBF, C=1 and balanced class weights; Gradient Boosting uses fixed default parameters with balanced training sample weights. These are baseline configurations without a hyperparameter search. Coordinates, block IDs, rule labels/check columns and advisory drainage are never model features.

Selection ranks **validation balanced accuracy**, then **validation F1**, with fixed algorithm order as the final tie-break. Test outcomes are computed only after selection is locked; no fitting/refitting uses validation or test rows. Random Forest and Gradient Boosting tie on validation, so the fixed tie-break selects Random Forest.

| Algorithm | Partition | Accuracy | Balanced accuracy | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Random Forest | Validation | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| SVM | Validation | 95.89% | 97.11% | 87.54% | 100.00% | 93.35% |
| Gradient Boosting | Validation | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| Random Forest | Test | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| SVM | Test | 97.35% | 98.23% | 90.51% | 100.00% | 95.02% |
| Gradient Boosting | Test | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |

The positive class is `meets_all`. Confusion matrices use actual rows/predicted columns, ordered `[fails_one_or_more, meets_all]`. RF/GB test matrices are `[[986, 0], [0, 334]]`; SVM is `[[951, 35], [0, 334]]`. Every metric is computed from rule-generated held-out labels. Perfect rule agreement is possible because these targets are deterministic functions of the same input factors; **100% does not mean 100% agricultural suitability, yield prediction or field accuracy**.

## Runtime interpretation and safeguards

The app loads a trusted local, hash-pinned provisional bundle only for real draft-mode assessments. It validates the source and boundary hashes against the pinned release, feature order, dependency versions, criteria identity and selected model schemas. Profile-to-assessment requests pin the environment, content-addressed criteria and model-bundle versions. Missing/incompatible configuration is separate from missing environmental data; no synthetic fallback occurs.

Each crop shows its direct rule state independently of the model prediction. A provisional recommendation requires both a `meets_all` rule state and the selected classifier's `meets_all` prediction. Missing required input skips prediction and makes all shared-factor crop states insufficient. A model disagreement is shown rather than overriding the hard rule checks. A Cacao rule match can therefore be visible while its classifier remains unavailable; that is not a fabricated Cacao prediction.

The model/criteria selection is local and explicitly provisional. Guest locations are never persisted to training/research logs. Original source assets, prior mocks, reviewed-workflow gates and production blocking remain intact. No commit, push, merge or publication was performed.

## Reproduce as new immutable versions

```powershell
.venv/Scripts/python.exe -m pip install -r requirements-research.txt
.venv/Scripts/python.exe -m research.pipeline prepare --release environment-2311a822f7761b7c --cell-metres 250 --block-metres 5000 --seed 42 --output research/runs/new-mati-250m-prepared
.venv/Scripts/python.exe -m scripts.train_provisional_models --dataset research/runs/new-mati-250m-prepared --output research/runs/new-mati-analysis --bundle models/provisional/new-mati-bundle --buffer-metres 1000
.venv/Scripts/python.exe -m flask --app app activate-provisional-models models/provisional/new-mati-bundle
```

The last command backs up SQLite and selects unvalidated provisional assets locally; it does not approve criteria or enable production. Existing output directories are never overwritten. No need to retrain to use the current completed run; restart Flask and reload its real profile.
