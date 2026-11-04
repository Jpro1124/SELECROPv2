# Progress — 2026-10-08

## 2026-11-04 - Manuscript compared with implementation

Completed the manuscript-to-code/database review and recorded a page-referenced gap analysis in MANUSCRIPT_GAP_ANALYSIS.md. Read-only registry evidence: active environment environment-5ddea3ec11aacd9a; zero model records, criteria versions and crop-criteria rows. The seven-factor GIS foundation and public selection/profile flow remain implemented. The scientific research/model pipeline, full results/explanations, authenticated admin, operational monitoring/backup workflow and acceptance/deployment evidence remain incomplete.

The manuscript requires RF, SVM and Gradient Boosting comparisons for each crop, spatial train/validation/test partitions, class-distribution analysis, correlation heatmap/dendrogram, required metrics and three selected integrated model pipelines. Its direct criteria explanations remain needed alongside model predictions. The audit also identifies internal source/mockup/method inconsistencies. No application behavior, approved threshold, research label or model was changed, and no new performance/acceptance claim was made.

## 2026-11-04 - Recommendation method and floating-control update

Implemented the default-enabled floating Legend toggle, responsive legend/location stack, direct Selected Location Recommend Crops button, and renamed profile action/third stage. The new direct action loads and pins a profile before checking recommendation availability; duplicate/stale/outside/failed-profile requests are guarded.

Removed real fixed-rule recommendation behavior. Imported draft criteria remain available as references for future training-dataset preparation; complete real profiles show Trained model unavailable, and missing shared factors still produce Insufficient Data for all three crops. Updated Home, Help, Criteria & Sources, provider/header copy, API/reference-import documents and regression expectations. Data release environment-5ddea3ec11aacd9a and the seven real rasters are unchanged.

Verification: all 36 backend regressions and 21 frontend regressions pass, both JavaScript syntax checks pass, and five current-data pages render successfully. Frontend regressions cover legend default/toggling/factor changes and direct-action sequencing, pinning, reuse, duplicate suppression, stale selection and failure/outside guards. Backend regressions verify that even fully supplied matching reference expressions cannot produce real recommendations. Browser navigation served the local assessment assets and rainfall overlay with HTTP 200, but Computer Use stopped because the current Chrome URL could not be verified; no live visual pass is claimed. The temporary review server was stopped. No training, commit, push, publish or deployment occurred.

## 2026-11-04 - Updated ZIP integrated and activated

Active environmental release: **environment-5ddea3ec11aacd9a**, replacing **environment-83c0304ed2f48f5b** as the local default. App/design remains 0.3.0; API remains 1.1. The old release and sources remain available. A SQLite backup was made before activation. All seven overlays were rebuilt and the independent active-release audit/reference files regenerated; prior audit/reference files are retained with `_legacy` suffixes.

Completed: supplied schema adaptation, complete package checksum validation, positive-area overlap geometry checks, all seven original-grid factors, explicit rejection before registration on updated-package validation errors, fresh-database default, PowerShell launcher, source/management explanatory text, and startup/integration regressions. All 81 checksums pass and all 56 TIFFs were read. The forty annual climate rasters match their native period products within Float32 rounding tolerance; see `updated_package_validation.json`.

Verification: 36 backend tests and 17 frontend tests pass, JavaScript/launcher syntax and dependency checks pass. Fresh database/empty cache and a real HTTP server are tested. A separate actual `app.py` process served the active data, assessment/source/admin pages, boundary and rainfall PNG with HTTP 200 and no traceback. Live browser rendering/CDN/mobile behavior was not assessed in this update. Rules remain pending and models unavailable; work is local with no commit, push, publish or deployment.

## 2026-11-02 ? Environmental layers repaired

Reproduced HTTP 503 from both the test client and running localhost server. All eight registered source paths referenced the former folder outside `SELECROP SYSTEM`. Verified all 21 supplied kit hashes and re-imported through the repaired importer without activating or changing release `environment-83c0304ed2f48f5b`. All seven factors are validated. The running server now returns HTTP 200 for layer metadata, boundary GeoJSON and rainfall PNG, and serves the updated JavaScript. Added explicit failure/empty states, Retry and a 15-second metadata/boundary timeout. Browser layout and live UI interaction were not verified in this follow-up.

UI follow-up: moved zoom above My Location; all 13 existing frontend regressions pass. Browser visual verification remains unavailable.

App/design **0.3.0**, API **1.1**, active environmental release **environment-83c0304ed2f48f5b**.

The supplied kit and methods were read, all 21 listed hashes verified, and actual raster headers/pixels/CRS/resolution/NoData/ranges/coverage inspected. One valid city exactly matches the union of 26 valid barangays; name/code fields agree with the supplied CSV. Native pH is already decoded. Rainfall/temperature use 2001–2020; primary slope is percent; degree slope was checked as an alternative, not an eighth factor.

Implemented: SQLite sole active registry and versioned imports; real boundary GeoJSON/membership; seven raw native-cell factors; EPSG:3857 checksum/style-keyed display derivatives; initial rainfall overlay, one-factor switching, opacity and independent outlines/marker; current legend/source/resolution/NoData information; real-data profile/provenance/completeness; explicit mock/draft providers; pending criteria separate from missing data; trusted local draft import; safe read-only Environmental Data with preview/releases; retained compact sidebar/map UI.

Evidence: docs/environment_audit.json and docs/gis_reference.json. Supplied pH worked cell row17/column65 returns 5.0333333015441895, matching the method reference within Float32 tolerance. Independent raw sampling also identifies actual zero cells and a location with only pH missing. PNG reprojection bounds/geometry alpha, categorical palettes, raw invariance, outside/edge policy, invalid identifiers, release pinning and stale interactions are covered by checks.

No operational numerical crop rules or trained models were supplied. Complete profiles correctly remain criteria configuration pending; missing required data makes all three crops Insufficient Data. Accounts/saved-assessment/model tables exist but their user/admin flows are not enabled. All public web mutations remain disabled. No agricultural approval, QGIS validation, model performance or production activation is claimed.

Verification details and exact test counts are in TESTING.md. No connected browser exists, so live browser/map/CDN behavior and desktop/mobile visual review remain outstanding. Local files only: no commit, push, publish or deployment.

History: 0.1 introduced the local mock workflow; 0.2 added the requested compact/collapsible sidebar and full-map interaction. The 0.3 environmental integration explicitly supersedes earlier missing-asset/default-simulation decisions while preserving isolated mock fixtures.
