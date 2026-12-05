# Progress — 2026-10-08

## 2026-12-05 — Shared mobile Menu and page spacing

Matched the mobile Menu across the public pages and tightened Home, Criteria & Sources, and Help for phone widths.

## 2026-12-05 — Assessment map space and card scaling

Placed Filter above Map layers in the map’s upper-right area and sized both buttons to their labels.

Moved the assessment Menu to the left of the search field.

Removed the floating logo from the assessment map and verified the smaller selected-location card in Chrome at narrow phone widths.

## 2026-12-05 — Selected-location card sizing

Adjusted the card’s position and size for phone and short viewports. Verified the selected Central (Pob.) point on the local assessment page.

## 2026-12-05 — Assessment map navigation and legend

Updated the assessment layout and made the legend closed on first load. Checked the local map in Chrome on desktop and in a 320 px phone viewport.

## 2026-12-04 — Homepage photo and assessment refresh

Integrated the supplied cacao photo, updated assessment and Help labels, and refined crop table layout. Verified the updated pages in Chrome and confirmed that Start Assessment reaches the map.

## 2026-12-04 — Render bundle prepared

The workspace includes the deployable provisional bundle, pinned dependencies, evaluation report, and startup wiring. A fresh database using the Render startup path serves the provisional comparison and report. The live release is pending review and publication.

## 2026-12-04 — Crop values added to Criteria & Sources

Added crop tables for Cacao, Robusta coffee, and Ube. The local page renders all 18 factor rows from the provisional bundle. The same page works with the documented draft in a fresh registry.

## 2026-12-04 — Public UI and copy refresh

Updated Home, Assess a Location, Criteria & Sources, and Help in the workspace. Verified the page routes and crop anchors, the six registered layers, inside and outside checks, and a local pinned provisional comparison. The hosted demo still shows the older homepage with final crop models pending. The current manuscript still includes soil drainage.

## 2026-12-04 — Mobile layout follow-up

Moved GPS below zoom, stacked the mobile map tools, and aligned the mobile Soil factor grid with Climate and Terrain. Restored Recommend crops in the loaded profile footer. The local provisional bundle returned Cacao, Robusta coffee and Ube with the saved model probability where available. All 44 frontend tests and Flask smoke checks passed. Browser access was unavailable for visual verification.

## 2026-12-04 — Farmer-facing assessment flow

Updated the map framing and outline, verified barangay card, outside-city recovery, environmental display and mobile bottom sheet. Moved custom limits under Advanced filters and simulation controls into the Demo area. Real profiles now show the requested pending message while validation is pending. The comparison view supports all matching crops and factor explanations when a validated response is available. All 43 frontend checks and Flask route/profile smoke checks passed. Windows Computer Use could not verify the browser URL, so the rendered phone layout remains visually unverified.

## 2026-12-03 - Confidence percentages and evaluation downloads implemented

Added actual selected-model class probabilities to real provisional API/result cards, with predicted-label confidence, Meets All probability, calculation text and explicit uncalibrated scope. Added /model-evaluation and verified allowlisted downloads linked from Criteria & Sources/results. Generated 11 PNGs (five metrics, three Ube confusion matrices, class distribution and two N/A explanations), standalone HTML, CSV/JSON and ZIP under `reports/model-evaluation/mati-provisional-001-0dff5311ff64744a/`. Models, criteria, labels, selection and spatial evaluation were not changed.

Point inference and every metric graph/CSV/ZIP download passed real Flask-client checks; one held-out Ube example returned probability 0.9333333 for Meets All. An independent actual RF fixture reproduces the mean-tree probability calculation. Source report numbers were checked against confusion counts, and sample metric/N/A figures were visually inspected. The live registry hash is unchanged. No browser/device visual pass, calibration, retraining, commit, push or publication is claimed. Restart Flask and refresh, then open Criteria & Sources → Model evaluation & reports. Full checks are recorded in TESTING.md.

## 2026-12-02 - Right-click coordinate popup implemented

Added map right-click latitude/longitude display and click-to-copy with six decimal places, local clipboard fallback, selectable failure feedback and an accessible button/status message. The selected point/profile/results and research data remain unchanged by coordinate inspection. Help now documents the action. All 43 frontend tests passed, including five new right-click/copy cases; JavaScript syntax, whitespace and fresh Flask page/static responses passed. No new browser/device visual or actual OS-clipboard pass is claimed, and no backend/GIS rerun was needed for this client feature. Hard-refresh to load the updated assets.

## 2026-12-02 - Provisional real requirements and spatial comparison completed to data limits

Prepared 12,178 real Mati random grid samples and a labeled CSV with null reasons, rule states, binary targets and spatial eligibility. The final analysis is `research/runs/mati-250m-provisional-analysis-v2/`; runtime bundle `models/provisional/mati-current-v2/` is selected locally as `mati-provisional-001-0dff5311ff64744a`. SQLite backups precede selection updates. The original environmental collection/rasters and all source/model/criteria/account/guest table rows remain intact; only a separate provisional selection setting was added.

Complete retained partitions contain 4,274/997/1,320 train/validation/test rows after 1 km-per-side buffering and missing-data exclusions; no core source cells cross partitions. Ube RF and GB tie at 100% held-out rule-label agreement, and the fixed validation tie-break selects RF. SVM test balanced accuracy is 98.23%, F1 95.02%. Cacao has only three passing rows, all in validation; Robusta has none. Their six algorithm entries are not_evaluable with blank metrics, and no model files were invented. Real mode displays the actual provisional checks and available Ube model; production is still blocked. No agricultural accuracy claim, publication, commit or push occurred.

Verification: 100 backend/research tests ran, 85 passed and 15 optional historical cases skipped; all 38 frontend tests passed. After selection/content-addressing, 22 targeted tests passed, and real HTTP-client checks verified profiles, predictions, missing/stale handling and five public pages. Every sample was checked inside the boundary, labels were recomputed, CSV null targets/source-cell separation were verified and a confusion plot was visually inspected. Restart Flask and refresh to load the new real workflow. See [full evidence](PROVISIONAL_MODELING_2026-12-02.md).

## 2026-12-01 - Mock recommendation criteria error fixed

Reproduced the mock/real criteria namespace mixup and moved registry lookup to the real-only branch. MockProvider now validates its own fictional criteria identity. Regression requests echo the full profile payload (criteria, model and environment release) for JSON and trained-synthetic mocks, while stale real/mock versions remain rejected. No data/model/criteria files or release registrations were changed. Restart Flask and reload the profile to load the fix; existing trained demo files can be reused.

Verification: all 24 related backend checks and all 37 frontend checks passed. Fresh-client round trips using the live GIS registry returned HTTP 200 for both mock implementations with the actual fictional criteria ID; registry hash stayed unchanged. No new browser visual or full-suite rerun was needed for this provider-routing correction.

## 2026-12-01 - Fitted synthetic mock model files generated

Added and ran the synthetic demo training CLI with 1,500 fictional rows/seed 42. Nine actual estimator pipelines were fitted; validation balanced accuracy/F1 selected Gradient Boosting for cacao, Robusta and Ube. Three selected `.joblib` files, nine candidates, generated rows, fictional rules, calculated synthetic scores and checksummed metadata are saved locally in ignored `models/mock/generated/demo-v1/`. This does not claim agronomic validity or fit any real crop study model.

Added optional `MOCK_TRAINED_BUNDLE` app loading restricted to explicit mock mode, with content-version pinning, dependency/source/schema/hash checks and missing-value suppression. The running/default app has not been switched: use the documented terminal setting and restart Flask to select the generated demo. Real data, the 905-point research run, manuscript draft rules, production readiness, GIS assets and registry activation remain separate. No guest rows, commit, push or publication occurred. See [training/use instructions](TRAIN_MOCK_MODELS.md).

Verification: full backend/research discovery passed 77 tests with 15 optional historical-kit skips (92 total); all 37 frontend tests, syntax, dependency consistency and whitespace checks passed. Seven new demo-training tests exercise actual fitting, serialized inference, missing-input suppression, integrity/schema gates, preprocessing isolation and real/production exclusion. Saved-file smoke checks pass for all three standard mock scenarios; the live database hash is unchanged. No browser/device visual review is claimed.

## 2026-12-01 - Model folders separated

Moved mock assets into `models/mock/`, moved the inference adapter into `selecrop/models/mock.py` and added a reserved `models/trained/` folder with honest pending status. Updated imports, deployment requirements, test patches and current documentation links. The mock artifact content/version remains unchanged. Research runs, source rasters, the live registry and public UI remain untouched by this organization; no commit, push or activation occurred.

All 27 relevant model/application/deployment checks passed, including actual real/mock GIS isolation. Direct loader/version/deployment-path verification and whitespace checks passed. No new browser/full-suite rerun was needed for these path changes. Restart Flask to load the relocated modules.

## 2026-12-01 - Temporary mock models available in the app

Added three-crop artifact `models/mock/crop_models.json` and connected it to explicit mock mode. It supplies deterministic simulated predictions, comparisons and content versions, with no training or performance claim. Mock profile/assessment requests pin the artifact. The UI identifies the placeholder; missing factors suppress predictions. Real profiles and production never use it. Deployment inventory includes the file. See [usage](../models/mock/README.md).

The offline data-modeling run and draft requirements remain separate. This adds temporary mock inference only; no agricultural approval, actual crop training, operational release activation, research logging, commit, push, merge or publication occurred.

Verification: 85 backend/research tests discovered, 70 passed and 15 historical-kit skips; all 36 frontend tests, syntax and whitespace checks passed. Fresh-client assessment/page responses are HTTP 200, content version pinning and real/mock isolation pass, and the live registry hash is unchanged. No new browser visual pass is claimed. Restart the normal Flask process and refresh before selecting the new mock mode label.

## 2026-12-01 - Data-modeling preparation completed; crop training awaits review

Implemented offline preparation, reviewed-label generation and nine-candidate classifier comparison/export. Current local run `research/runs/mati-grid-2026-12-01-v2/` has seven aligned/clipped research rasters, 905 unlabelled real-source points, 67 geographic blocks (525/179/201 train/validation/test rows), provenance/missing reasons, a correlation heatmap and a factor dendrogram. Both plots were visually inspected. The earlier run is retained; the current run includes a read-only SQLite connection-close fix. Generated files are ignored by Git and have artifact/source/code hashes.

Actual crop labeling/training/integration remain pending professional review, role decisions, drainage criteria and the Heavy clay crosswalk. Sampled temperatures all exceed the supplied Robusta maximum; single-class partitions explicitly block training. Full spatial-independence claims are also pending: 31 coarse climate cells per factor cross split boundaries, as documented in [DATA_MODELING](DATA_MODELING.md). No agricultural approval, study performance or actual crop-trained model is claimed. Artificial test models are isolated temporary fixtures. No public UI, source raster, live registry, activation, commit, push, merge or publication change is part of this work.

Final verification: 80 backend/research tests discovered, 65 passed and 15 optional historical-kit cases skipped; all 35 frontend tests passed. All 12 new research cases pass. Independent native samples, identical repeated-run artifact hashes, plot inspection, compilation, pip consistency and whitespace checks passed. The main database hash is unchanged. Full details and dependency-warning limitations are in TESTING.md.

## 2026-12-01 - Stack soil texture below pH

Completed the requested Soil card layout: texture appears below pH in the selected-point profile modal. All 35 existing frontend checks passed.

## 2026-12-01 - Six-factor assessment implemented

Removed soil drainage from the operational environment and interface. Both current and historical pinned releases now expose only rainfall, temperature, elevation, slope, pH and texture. Fresh imports register six factors plus the boundary. Existing draft references are filtered, and new retired-factor requests are rejected. Verified 53 backend and 35 frontend tests passing, with 15 optional historical-kit tests skipped. Regenerated the active-release audit and raw references for six factors. Original GIS packages, historical database records and research evidence are preserved; no release activation, model training, guest-point persistence or publication was performed.

The current six-factor scope supersedes factor counts and drainage references in the dated implementation history below.

## 2026-11-12 - Texture update completed

Safely extracted and verified the incoming OpenLandMap-derived texture, reproduced all four output arrays, prepared/registered a new collection, built its seven displays and activated environment-2311a822f7761b7c. Updated the default manifest for fresh installations and refreshed current audits/references. SQLite backup and previous audit files are retained; old release pinning and original source/UI hashes were verified. The dataset defines texture at 0–30 cm with new codes; six other factors are identical. All 50 runnable backend checks passed; 15 optional starter-kit tests were skipped because their expected legacy paths are absent. All 35 frontend checks passed. Full process/rollback: TEXTURE_UPDATE_2026-11-12.md. No model, criterion approval, staging, commit, push or publication. Reload the map for the new pinned collection and restart Flask for code/default changes.


## 2026-11-12 - Source organization applied

Applied package separation, blueprint/command registration, shared error/input/crop definitions, isolated providers, backend/frontend test directories and recursive deployment inventory. Added three system guides plus honest research/criteria workspace READMEs. Preserved the live database, current/historical GIS, supplied package, UI assets and scientific availability states. Quarantined 92 local review/source-archive files with original/review paths and verified hashes; nothing was permanently deleted. Validation and limits are recorded in TESTING.md. Existing running Flask processes need restarting to import the new modules. New source files remain unstaged; no Git index/commit/remote or data-release activation was changed.


## 2026-11-04 - Header date added

Added a visible calendar date and renamed the badge Date & time. Desktop uses one row; phone styles stack date/time. All 35 frontend checks pass, including the extended clock check for Philippine-date rollover at midnight, per-second ticking and visibility catch-up. live-clock.js syntax, whitespace and fresh Flask page/asset checks pass. No new visual/device pass or backend rerun is claimed. Restart Flask and hard-refresh for the updated header template.

## 2026-11-04 - Coordinates moved from Filter search to the main search bar

Removed the separate coordinate form and every corresponding JavaScript field/listener/reset reference. The main search bar accepts (latitude, longitude) and plain comma-separated decimals, validates ranges and selects/centers locally. Added explicit malformed-pair errors and cancellation of stale place suggestions. Updated Help, accessible labels and map-library fallback guidance.

All 35 frontend tests pass, including three new coordinate format/order/zero/privacy/stale-request tests. Existing point workflows now exercise search-bar coordinates, with removed coordinate IDs returning null in the DOM fixture to catch dangling references. JavaScript syntax and whitespace checks pass. Fresh Flask pages/assets return 200, IDs are unique and the old coordinate fields/form are absent. No new browser visual pass or backend/GIS rerun was needed for this client/template revision. Restart Flask and hard-refresh to remove the cached old form.

## 2026-11-04 - Multi-choice filters and editable custom ranges completed

Replaced single-category selects and numeric spinner controls with checkbox dropdowns built from the available legends. Drainage/texture accept multiple choices. Each numeric factor supports several legend bands and several custom ranges, including exact values via equal limits. Added per-factor Any, row add/remove, summary counts, Escape handling and full Clear reset. Backend validates canonical bin indices/custom limits and applies OR within factors, AND across factors, without filling gaps.

Passed all 32 frontend tests and all 10 targeted backend filter tests, JavaScript syntax, whitespace checks and updated page/static responses. New tests cover multi-drainage and legend selections, retained custom text input/zero, add/remove/reset, exact legend boundaries, disjoint unions and category/range intersection. A real-raster query combining three pH bins, one custom pH range and both observed drainage categories returned 115394 matching map pixels. This is a display-grid result, not land area or a crop/model metric. No new visual/device review or full unrelated backend rerun is claimed. Restart Flask and hard-refresh for the updated backend/controls.

## 2026-11-04 - Filter search implemented and tested

Added real raster range/category filters after Select coordinates and renamed the tool panel and Help references to Filter search. Added POST /api/filter-search with pinned-release validation, native-cell sampling onto the map grid, city clipping, transparent nonmatches, source checksums and explicit missing-data exclusion. Frontend highlights matches in a separate pink pane/legend, handles empty/invalid/error/timeout states, and cancels stale work on edits, Clear and data-mode changes.

All 50 backend tests and 30 frontend tests pass. New tests exercise inclusive zero/single-sided ranges, categorical AND logic, source NoData/masks/unmapped codes, transparent empty results, malformed inputs, unavailable/changed assets, release pinning, mode isolation, no research/model writes and independent real-GIS native-sample comparisons. Frontend checks cover request payloads, layers/panes, cancellation, image failure, release mismatch and timeout recovery. Fresh page/static checks return 200 with unique IDs and no nested forms; a real seven-factor query succeeded. One two-factor local query took about 1.1 seconds; this is an observation, not a production benchmark.

Computer Use stopped while opening the fresh local review URL because it could not confidently verify the Windows browser URL. No new visual/mobile pass is claimed. Normal Flask needs a restart to load the new route/template, followed by a hard refresh. The temporary review server is stopped after checks. No commit, push, merge, publication, criteria approval or model/data-release activation was performed.

## 2026-11-04 - Soil card aligned with Climate and Terrain

Placed Soil texture to the right of Soil pH and drainage underneath across the full row. Desktop profile cards now stretch equally, with aligned source disclosures and readable categorical text. Passed assessment.js syntax, all 25 frontend regressions, whitespace checks and Flask page/asset responses. No new browser/device visual pass or backend/GIS rerun is claimed for this presentation-only revision. Hard-refresh after loading the updated assets.

## 2026-11-04 - Mobile/tablet selected card lowered

Corrected the excessive 164px bottom clearance shown in the user's screenshot. The card now uses an 82px offset and reserves a right-side control lane; the open legend clearance follows the lower placement. Passed all 25 existing frontend interaction tests, git diff --check and Flask static stylesheet response verification. No new browser/device visual pass is claimed; no backend/GIS changes or full backend rerun were needed. Hard-refresh to load the CSS.

## 2026-11-04 - Compact modal revision completed

Made profile groups and crop cards three-column desktop grids, widened the dialogs, reduced spacing and combined profile badges. Removed duplicate recommendation-summary disclaimers while retaining the main warning, crop explanations, seven factor values/units/missing reasons and all source/version disclosures. Narrow screens retain accessible scrolling.

Passed 25 frontend tests, assessment.js syntax, 10 public/mock application tests, updated template/static HTTP 200 checks, unique IDs and git diff --check. Existing unrelated line-ending warnings remain. Chrome screenshots showed the entire default profile and Recommend Crops action without scrolling in narrow and maximized desktop windows. The recommendation visual pass was interrupted by user input and DevTools use; no further browser input was sent. The full GIS suite was not repeated for this presentation-only change. The temporary review server is stopped after checks; the normal Flask process must restart to refresh cached templates.

## 2026-11-04 - Requested map controls and dialogs implemented

Replaced the numbered right panel with independent Environmental Profile and Crop Recommendations dialogs. Anchored the white legend toggle at bottom left, removed the bottom overlay notice, made My Location icon-only, and stacked it with zoom at bottom right. GPS selections use verified place labels with coordinates/accuracy. Replaced the header status badge with a Philippine-time clock that ticks each second.

Validation: 25 frontend interaction tests and all 42 backend tests pass; assessment.js and live-clock.js syntax pass. A fresh Flask client serves the page and changed assets with HTTP 200, unique IDs and both dialogs. Chrome visually showed the new clock, removed notice, white open legend and selected card in a narrow desktop window. That inspection exposed target/zoom placement requiring an explicit flex stack and additional card clearance; the CSS was corrected. Computer Use subsequently stopped because its Windows browser URL could not be determined confidently, so final CSS spacing, rendered open dialogs and physical mobile/GPS remain unverified visually. Automated fixtures cover dialog routing/cancellation/focus and GPS resolution; they do not establish device accuracy or native browser focus trapping.

No model, criteria approval, new release, publication, commit or staging changes were made. Restart the normal Flask process and hard-refresh the browser to load templates/styles. The separate review server is stopped after checks.

## 2026-11-04 - Selected Location centered and resized

Moved Selected Location out of the legend stack into a compact horizontal bottom-center card. Added a dedicated floating-layout stylesheet, a natural-flow search/notification/legend column, selection clearance and compact coordinate presentation. The card retains profile, Recommend Crops and cancellation actions. Legend visibility still defaults enabled and remains independent of its overlay.

All 21 existing frontend regressions pass and assessment.js syntax passes. A fresh Flask test client rendered Assess and served the new stylesheet with HTTP 200; floating control IDs remain unique. Chrome now exposed its local page successfully: visual review confirmed the card, notification and open legend are separated in maximized and narrower desktop layouts. The initial narrow review also revealed location controls behind the new card; their selection clearance was added before final review. The normal server had a cached template, so the layout review used a separate fresh local server. The temporary review server was stopped after verification. Restart the normal Flask process to load the new template.

No browser phone/emulation or open-panel visual pass is claimed. No new agricultural criteria, model, data release, Git commit, push, merge or publication was introduced.

## 2026-11-04 - Develop-while-deployed workflow prepared

Added render.yaml, .python-version, requirements-render.txt, GitHub Actions checks and scripts/check_deployment.py. Added DEVELOP_AND_DEPLOY.md with first-commit staging cleanup, private GitHub publishing, Render creation, development/main branch use, tests, pull requests, deployment verification, data-release updates and recovery. No hosted service or remote repository has been created.

Verified all 81 checksums (82 required files, 19.87 MiB). A working-files preview with deployment exclusions was about 20.8 MiB. Full local backend run: 40 passed; subsequent deployment preflight suite: 6 passed including 2 added index cases, for 42 current backend cases covered. Frontend: 21 passed and both syntax checks passed. Compact checkout: 25 passed, 15 optional historical-source cases skipped, 0 failures, plus all 21 frontend tests. Linux/Gunicorn and actual Render provisioning/memory/browser behavior await the first published CI/deployment run.

Read-only Git inspection found main has no commits/remote and 96 newly ignored files are already staged. New deployment files are not staged yet. The preflight correctly rejects that incomplete index; the guide explains refreshing staging before the first commit. The user's index and original files are preserved. No scientific release, model or threshold was changed.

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
