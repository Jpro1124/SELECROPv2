# Data-modeling workflow — 2026-12-01

**Current extension (2026-12-02):** the user authorized applying the supplied requirements provisionally to real profiles/data. See [the completed 12,178-row analysis, CSV and algorithm comparison](PROVISIONAL_MODELING_2026-12-02.md). It retains unvalidated status and honest class shortages rather than claiming approval. The reviewed workflow and its gates below remain available unchanged; its earlier pending-label status does not describe the new explicit provisional path.

Synthetic-only demo fitting is now available separately: [TRAIN_MOCK_MODELS](TRAIN_MOCK_MODELS.md). It produces real fitted estimators from generated fictional examples, without using the Mati dataset, manuscript rules or reviewed criteria pipeline. The optional trained demo does not change any real-study review/training/integration gates below.

Temporary app mock models now exist separately at `models/mock/crop_models.json`; see [usage and limitations](../models/mock/README.md). They are deterministic untrained placeholders with fictional inputs. Pending training/integration below refers to actual research-trained crop models, not this explicit mock adapter.

The offline preparation, labeling and classifier comparison implementation is in `research/pipeline/`. Real-data preparation has run. Actual labeling, crop-model training and public model integration remain pending agricultural review and viable labels. The app's six-factor scope, active release and production gate are unchanged. Drainage is research-only to match the requested seven-factor manuscript workflow.

## Current evidence

Current local output: `research/runs/mati-grid-2026-12-01-v2/`, pinned to `environment-2311a822f7761b7c` and its original manifest SHA256. SQLite is read-only. A fresh six-factor registry obtains research drainage from the checksum-verified matching package without registering or activating it.

| Requested stage | Implementation / actual status |
| --- | --- |
| GIS preparation | Seven separate aligned EPSG:32652 / 250 m research derivatives, canonical existing units, nearest-neighbour reprojection, Mati polygon-centre mask, source gaps retained. Native sources supply extracted values. |
| Crop requirements | Supplied ranges transcribed exactly into a draft; professional review is documented work still needed. |
| Sampling/extraction | 905 locations, one seeded uniform random point per positive-area clipped 1 km UTM52N cell; native containing-cell extraction, no interpolation/imputation. |
| Crop labels | Code implemented; actual labels blocked until review, role decisions and category crosswalks are complete. |
| Dataset exploration | Correlation heatmap and factor dendrogram generated and visually checked. Actual class counts await labels. |
| Geographic split | 67 blocks of 5 km; 41/13/13 train/validation/test blocks and 525/179/201 rows, retained for every crop/algorithm. |
| RF/SVM/Gradient Boosting | Nine-candidate code, preprocessing, metrics, selection and serialization tested with artificial fixtures only. No Mati crop models trained. |
| Web integration | Pending evaluated/validated models; research outputs do not activate inference. |

`rows.jsonl` retains JSON null, missing reasons and native cell indices. CSV uses blank null cells with adjacent reason columns. Source/legend hashes, units, periods, depths and CRS metadata are in `sources.json`. `splits.json` retains block assignments. `manifest.json` records settings and artifact/code hashes. CLI output directories cannot be overwritten. Incomplete output without a manifest cannot feed later stages. Generated runs are ignored by Git and need a separate backup if required.

| Factor | Missing sampled rows |
| --- | ---: |
| Rainfall | 80 |
| Temperature | 80 |
| Elevation | 0 |
| Slope | 0 |
| Soil pH | 127 |
| Soil texture | 58 |
| Soil drainage | 61 |

All missing rows above are `source_nodata`. There are 758 complete six-core-factor rows, 755 complete seven-factor rows and 760 complete numeric-factor rows. Counts overlap and are not additive. They are sample counts, not area, accuracy or farm-level measurements.

Sampled temperature ranges from 23.5661 to 28.0114°C. The documented Robusta condition ≤20.5°C is below that entire range: as written, no sampled row could pass all Robusta requirements. No label was generated to make this observation. The reviewer must confirm the rule and source/period; code must not adjust thresholds to manufacture a passing class. Reviewed rules can still leave too few classes for classifier comparison.

## Spatial and GIS limits

Cell/block sizes are configurable engineering starting choices, not a power analysis or validated study design. The grid is anchored to UTM metre origin; block size must be an integer multiple of cell size. Each positive-area coastal cell receives a point inside its clipped polygon, including small edge fragments. This is not an area-weighted sample. A seed controls points and whole-block assignment; labels never influence splits.

There is no exclusion buffer. Adjacent blocks can be neighbors and coarse native cells can cross partitions. This run has 31 rainfall cells, 31 temperature cells, 19 drainage cells, one pH cell and one texture cell shared across partitions; terrain has none. The manifest records `shared_native_cells_across_splits`. Review larger blocks, a buffered plan or additional spatial sensitivity analysis before claiming independent spatial generalization. Do not choose a favorable split using test performance or automatically reshuffle class-poor partitions.

250 m derivatives do not improve native climate resolution. The authoritative dataset samples original native rasters so reprojection cannot create new analytical values. Missing/unmapped categories remain missing. Existing slope is the supplied percent slope derived from original FABDEM elevation according to source documentation; this work has not repeated upstream DEM/slope processing. Do not derive study slope from the coarser common-grid elevation copy. Existing source cleaning/units are supported by supplied provenance and earlier validation, not new field or agricultural validation.

The heatmap uses Pearson correlation on 760 listwise complete numeric rows (rainfall, temperature, elevation, slope, pH). The dendrogram clusters factors with average linkage and distance `1 - |r|`. Texture/drainage codes are nominal and excluded from these plots; frequencies are reported separately. Constant factors are excluded with a reason. These full-dataset plots are descriptive; use training-only exploration if later choosing/tuning predictors from them.

## Professional review checklist — documented only

Preserve `data/crop_requirements/draft/manuscript_2026-12-01.json`. Create a new version under `data/crop_requirements/reviewed/` after the actual review.

1. Record the qualified professional's name, qualification, actual review date, source citations/evidence and retrievable review record. Software records these fields; it cannot authenticate qualifications.
2. Confirm climate baseline/annual units, elevation units, slope percent versus degrees, soil pH method/depth and texture depth/classification. Resolve whether source data represent the adopted criteria.
3. Confirm endpoints. Cacao/Robusta slope is transcribed `0 <= slope < 8`; Ube is `0 <= slope <= 15`. Other supplied two-sided ranges are inclusive. Robusta has a supplied maximum temperature only; no lower threshold is invented.
4. Record `required`/`advisory` for every factor. The project's six core factors remain required; drainage needs an explicit decision. Required drainage needs an adopted rule; advisory drainage without a rule retains null and unresolved advisory context.
5. Review texture against the current twelve-class OpenLandMap dictionary. Exact-name proposals are recorded. `Heavy clay` deliberately maps to null because no exact current class exists. Supply an evidenced interpretation or revise adopted categories; never reuse old HWSD numeric meanings.
6. Use a new version, set `status: reviewed` only after review and fill `review.reviewer`, `qualification`, `reviewed_on`, `evidence`. Resolve pending roles. Numeric rules need matching units, bounds (null for an absent side) and endpoint inclusivity. Categorical rules need accepted source terms and complete reviewed mappings to current legend labels.

Reviewed labeling uses exactly `meets_all`, `fails_one_or_more`, `insufficient_data`, with the requested display labels. Required missing/unresolved values override known failures. Advisory absence never causes insufficiency. Invalid configuration/source integrity fails separately from environmental labels. All shared core factors missing makes every crop insufficient. This research schema (`crops` map) is separate from the runtime draft-import schema (`rules` list).

## Commands

Run from the repository root using the project virtual environment:

```powershell
.venv/Scripts/python.exe -m pip install -r requirements-research.txt
.venv/Scripts/python.exe -m research.pipeline prepare --release environment-2311a822f7761b7c --cell-metres 1000 --block-metres 5000 --seed 42 --output research/runs/new-prepared-run
```

After review, using the real new criteria filename:

```powershell
.venv/Scripts/python.exe -m research.pipeline label --dataset research/runs/new-prepared-run --criteria data/crop_requirements/reviewed/REVIEWED_VERSION.json --output research/runs/new-labeled-run
.venv/Scripts/python.exe -m research.pipeline train --dataset research/runs/new-labeled-run --output research/runs/new-trained-run
```

`--database` and `--manifest` select a different pinned source registry/package. `--gis-resolution` controls convenience derivatives. Every output must be a new directory below `research/runs/`. The supplied draft is rejected before label output creation. Label counts include all three states per crop/split. Training excludes insufficient rows per crop and requires both classes in train, validation and test before fitting any candidate.

## Candidate training and later integration

Each crop uses required factors only. Pipelines fit numeric standardization and categorical one-hot encoding on training rows; unseen validation/test categories are handled without fitting on them. RF uses 300 trees and balanced class weights, SVM uses fixed RBF/C=1 and balanced class weights, Gradient Boosting uses fixed defaults and balanced training sample weights. These are initial configurations, not a completed tuning study.

Selection ranks validation balanced accuracy then validation F1, with fixed algorithm order as final tie-break. All algorithms share identical row/block assignments per crop. After locking the winner, test scoring reports accuracy, balanced accuracy, precision, recall, F1 and confusion matrices. Positive class is `meets_all`; matrix order is `[fails_one_or_more, meets_all]` (actual rows, predicted columns). Selected models are not refitted on validation/test. Nine pipelines, three selected copies, parameters, dependency versions, criteria/source snapshots and metrics are saved. Engineering fixture scores are not study results.

Targets measure agreement with adopted rules. Independent field outcomes would be needed to claim agronomic prediction validity. Later integration must validate three trusted pipelines, source/legend identity, feature order/units, reviewed criteria version, spatial evaluation evidence and model-release identity together. Preserve null handling, release pinning, missing-data precedence, separate configuration errors and direct reviewed factor explanations alongside predictions. Integration cannot be completed with current unvalidated rules and absent crop-trained artifacts. Guest points never feed this pipeline.
