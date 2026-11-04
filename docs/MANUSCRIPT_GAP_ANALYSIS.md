# Manuscript-to-system gap review

Reviewed 2026-11-04 against `SELECROP Manuscript.pdf` and the current local code/database. Page references below use the manuscript's printed page numbers; PDF viewer page = printed page + 4 for the numbered chapters. The PDF contains 81 pages. This is an implementation review, not an agricultural approval or model evaluation.

The environmental GIS foundation is implemented. The scientific dataset/model pipeline, complete recommendation output, authenticated administrator workflow, and study evaluation remain incomplete. No completion percentage is assigned.

## Already implemented

- Public access without registration, Mati boundary membership, and map-based location selection.
- Real extraction of rainfall, temperature, elevation, percent slope, decoded pH, texture and drainage, with source metadata, valid zero handling, explicit missing reasons and no imputation.
- Source legends, seven factor overlays, floating legend toggle, location card, environmental profile, direct Recommend Crops action and missing-data notices.
- Environmental release/checksum registry, pinned requests and stale-response rejection.
- Local environmental/criteria import commands, display generation and a read-only Environmental Data screen.
- Explicitly isolated simulated fixtures; guest selections are not saved as research/training records.

## Missing or partial requirements

| Requirement | Manuscript reference | Current implementation and remaining work |
| --- | --- | --- |
| Finalized, reviewed crop matrices and categorical crosswalks | Objectives p. 4; Tables 3-4 and review pp. 44-47; ethics p. 66 | Working ranges exist in the manuscript, but the live database has zero criteria versions/rules. Finalize all seven factors per crop, citations, units, endpoints, advisory/sensitivity distinctions and mapping from crop texture/drainage terms to actual GIS codes. Record review by at least one qualified agricultural professional. The supplied raster legends are not reviewed crop criteria. |
| Spatial reference-dataset generation and labels | Objective 3 p. 4; pp. 47-49 | No batch sampling or dataset-generation pipeline exists. Generate distributed locations inside Mati, extract the seven factors, and produce one criteria label per crop from the reviewed matrices. Record missing values as Insufficient Data and exclude those records from supervised training/testing. Guest selections and mock fixtures must not become the research dataset. |
| Dataset analysis and preparation | p. 49 | No class-distribution report, continuous-feature correlation heatmap or hierarchical clustering dendrogram exists. Implement and document these analyses. Prepare reproducible numeric/categorical preprocessing; do not assume all grids have the same native resolution. |
| Spatially separated train/validation/test sets | Objective 4 p. 5; pp. 49-50 | No geographic split/group assignment exists. Define and retain a defensible spatial partition; avoid ordinary random splits that place neighboring records in both training and evaluation sets. The manuscript does not prescribe a sample count or split ratio. |
| Three algorithms for each crop and model evaluation | Objective 4 p. 5; pp. 50-51 | No Random Forest, SVM or Gradient Boosting training/evaluation code exists, and scikit-learn is absent from application requirements. Compare all three algorithms for each crop: nine crop/algorithm combinations. Report accuracy, balanced accuracy, precision, recall, F1 and confusion matrices using spatial evaluation, then select a model separately for each crop. No scores can be claimed yet. |
| Saved model pipelines and real inference | p. 51; operating flow pp. 68-70 | The live models table contains zero records. There are no serialized model artifacts or inference pipelines. Save and validate the selected three crop pipelines, bind feature order/units/categories/preprocessing to their versions, and integrate them with Flask and release pinning. Real responses currently report model_configuration_pending and no recommendations. |
| Full three-crop results and factor explanations | Objective 5 p. 5; conceptual framework pp. 11-12; functional requirements p. 64; proposed solution pp. 68-70 | The screen and missing-data behavior exist, but real crops have no model result or factor meet/fail explanations. Add the trained predictions plus reviewed criteria explanations and source citations. Support multiple qualifying crops or none, without forcing a ranking. Keep missing data separate from unfavorable conditions and model/service configuration errors. |
| Authenticated administrator operations | pp. 64-67 | The current admin screen is read-only and CLI operations are available. Secure administrator login/logout, authorization and management of layers, approved criteria/crosswalks, dataset generation, model training/evaluation/selection, coordinated release activation, processing/error monitoring and maintenance are absent. Existing database tables and a one-off backup are scaffolding, not a complete admin/backup/restore workflow. |
| Manuscript-level functional, user and performance evaluation | Objective 6 p. 5; pp. 42, 51-53, 65-66 | Automated regressions exist, but there is no completed intended-user/ISO-characteristic study or operational performance benchmark. Verify profile/results within five seconds for at least 90% of valid requests; at least 95% of valid location requests complete without processing failure; consistency for identical versioned inputs; and all approved criteria-validation cases. Collect usability/clarity feedback from intended users and agricultural personnel. Software test passes are not ML accuracy or user-acceptance evidence. |
| Deployment and compatibility verification | p. 66; deployment/maintenance p. 42 | The system is a local development application. Production hosting, HTTPS where supported, deployment/maintenance procedures and actual desktop/mobile checks across Chrome, Edge and Firefox are not demonstrated. Production remains disabled. The recent live UI review was blocked by browser URL verification; synthetic DOM tests do not substitute for browser compatibility testing. |

## Alignment decisions to resolve

1. **Models and direct criteria explanations have separate roles.** The manuscript does not describe a model that invents crop requirements. Models learn criteria-generated labels; direct criteria checks still identify satisfied and unmet factors during operation (pp. 12, 68, 70). The latest change correctly prevents draft rules from producing public recommendations before training, but it also removed real criteria comparisons. For manuscript alignment, retain/reintroduce a separate reviewed criteria-explanation component when the matrices are finalized. Recommendations can remain model-powered. The precise policy when a model prediction disagrees with a direct criteria result is not fully specified and must be documented before activation.

2. **The working criteria are not automatically approved.** The manuscript itself calls for review before target-label generation. Its prose also identifies approximate rainfall, provisional elevation, annual-temperature interpretation, alternative ranges and unresolved categorical translations. Do not convert an approximate value into exact equality, merge primary/advisory ranges, or invent endpoint decisions.

3. **Environmental-source wording needs reconciliation.** Table 2 on p. 43 lists CliMapv2.0 for 2001-2020 climate, while the following paragraph says WorldClim. The active supplied rasters identify raw user-supplied DOST-PAGASA daily NetCDF archives and a 2001-2020 aggregation. Identify the actual adopted source consistently in the manuscript and data documentation; do not change the system to a different climate source merely to satisfy inconsistent prose.

4. **Native grids versus common-CRS wording needs clarification.** Page 11 describes alignment to a common CRS. The implementation preserves analytical native grids and transforms the selected point into each grid; common EPSG:3857 products are display derivatives only. Document the adopted extraction/training preprocessing method consistently. This is a methodology/documentation difference, not evidence that native-cell extraction is broken or that resampling would improve source accuracy.

5. **Figure 17 is inconsistent with the main result specification.** The p. 72 mockup shows suitability classes, numeric scores, ranking and one highest-scoring crop, while pp. 3, 8 and 12 specify the three adopted-criteria states and allow all qualifying crops without forcing a ranking. Do not implement the contradictory scores/ranking automatically. Print/Export also appears in this mockup but is not listed in the functional requirements; its requirement status needs clarification.

## Items that are not missing manuscript requirements

- Public signup/login and guest assessment-history persistence: public users explicitly need no account, and research retention requires consent (pp. 63, 67).
- Yield/profit predictions, planting-month advice, seasonal weather, cultivar recommendations, pest prediction and field sensors: outside the stated scope (pp. 9-10, 55, 67).
- A mandatory single winning crop: the main text explicitly allows multiple crops and no forced ranking.

## Recommended dependency order

1. Finalize and review the three matrices and crop-to-GIS categorical mappings.
2. Generate versioned research samples/labels, audit missingness/class balance, and produce the required EDA.
3. Freeze spatial partitions, train/compare RF/SVM/Gradient Boosting per crop, and save evaluation evidence.
4. Integrate the selected three pipelines and a separate criteria explanation component; validate the complete recommendation workflow.
5. Finish authenticated administration, monitoring, coordinated version activation and backup/restore.
6. Run manuscript acceptance/performance/user studies, cross-browser/mobile checks and deployment verification.

## Evidence inspected

- `selecrop/assessment.py`: actual extraction, model readiness, empty real recommendation list, unavailable predictions and missing-factor handling.
- `selecrop/__init__.py`: public routes, disabled public accounts, read-only admin view and trusted CLI operations; no authentication, training or dataset-management endpoints.
- `selecrop/criteria.py`: draft-reference validation/import only; no expert approval or dataset generation.
- `selecrop/registry.py`: environmental, criteria, model and account/history schema; tables alone do not implement their workflows.
- `selecrop/gis.py`, `selecrop/displays.py`, `static/js/assessment.js`: real native-cell extraction, display derivatives, point validation, UI state and version pinning.
- `requirements.txt` and repository file inventory: no application scikit-learn dependency, training scripts or serialized model assets.
- Read-only current database check: active environment `environment-5ddea3ec11aacd9a`; 0 models, 0 criteria versions, 0 crop criteria, 0 users, 0 saved assessments. No guest records were created by this review.

No application behavior, crop thresholds, model, dataset labels or approval status was changed during this review. PDF-reading dependencies were isolated in a temporary tools directory rather than added to application requirements.
