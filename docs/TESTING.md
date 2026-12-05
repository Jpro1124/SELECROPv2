# Verification — app/design 0.3.0

## 2026-12-05 — Shared mobile Menu and page spacing

All 46 frontend and 15 targeted backend tests passed. Chrome verified the shared Menu at 320 px on all four public pages, including opening it from Home and following the Criteria & Sources link.

## 2026-12-05 — Fluid selection card verification

All 46 frontend tests passed. A Flask smoke check confirmed that Filter precedes Map layers in the page markup and that the stylesheet allows independent button widths. Browser visual verification is pending.

All 46 frontend tests passed after moving Menu to the left of search. The layout change was checked in the stylesheet.

All 46 frontend tests passed. Flask rendered the assessment without the floating logo and served its stylesheet. Chrome verified the top row and card at 320 and 390 px and opened View Land Conditions at 320 px.

## 2026-12-05 — Compact card verification

All 46 frontend tests passed. Chrome verified that a selected Mati City point stays above the bottom controls at 320 × 463 px, with its coordinates and primary action visible. The desktop card remained bottom-centered when the viewport widened.

## 2026-12-05 — Assessment navigation and legend

All 46 frontend tests and 15 targeted backend tests passed. Verified the desktop and 320 px layout in Chrome, including the boundary, attribution, Legend toggle, Enter to open the menu, and the focus ring after Escape.

## 2026-12-04 — Cacao hero and responsive layout

Chrome loaded the cacao hero and kept both foreground pods visible on desktop and at 390 px. Start Assessment opened the map, and a real inside-city profile displayed Compare Provisional Crops below Climate, Terrain, and Soil. Measured zero horizontal page overflow on Home, Assess, Criteria & Sources, and Help at 320, 390, and 1440 px. The crop tables fit at all three widths. All 45 frontend tests and 10 targeted backend tests passed. The validated and unavailable actions were covered by frontend fixtures.

## 2026-12-04 — Render provisional deployment

The backend suite ran 109 cases, with 94 passes and 15 optional historical-kit skips. The Render startup integration test creates a fresh registry, verifies readiness for Compare crops, checks a pinned assessment with the Ube model probability, and opens the matching evaluation page and chart. All 45 frontend tests passed. Preflight verified 110 GIS checksums and 27 provisional deployment files. The live deployment is pending.

## 2026-12-04 — Crop requirement table checks

All 10 provisional backend tests passed. The page regression verifies all three tables with and without a selected bundle, including the exclusive slope limit and the one-sided Robusta temperature range. A Flask smoke check rendered 18 rows with the actual local configuration and verified the criteria API response. Deployment preflight verified 110 package checksums.

## 2026-12-04 — Public pages, navigation, and comparison copy

- All 45 frontend cases passed. Cases cover keyboard focus wrapping and restoration, unavailable comparison without duplicate cards, missing environmental values, request retry, outside-city recovery and the validated comparison fixture.
- The backend and research suite ran 107 cases. 92 passed and 15 historical-kit cases were skipped. JavaScript syntax and whitespace checks passed.
- Flask smoke checks verified the four public responses, active navigation, assessment and crop links, public data-source anchor, readable resolutions, inside and outside location responses, and an actual pinned provisional result with three crop explanations and the Ube model. Actual agriculturally validated inference is unavailable.
- Reviewed the four local pages through Chrome's accessibility tree at desktop and at an emulated width of 390 px. Visible focus styling and physical phone rendering were not visually verified. The live homepage still reports pending final models.

## 2026-12-04 — Control order and restored profile recommendations

- All 44 frontend tests and JavaScript syntax checks passed. The profile flow verifies when Recommend crops appears, the pinned request, provisional factor details, model confidence, the report link and the pending state when recommendations are unavailable.
- Flask checks passed for rendered control order, unique IDs, the assessment and report pages, frontend assets and an actual profile-to-provisional recommendation request. The response included all three crop records and a Ube model probability. The database checksum stayed the same.
- Reviewed the mobile CSS rules for the control stack, Soil grid and dialog footer. Live browser layout and physical GPS checks remain unverified because browser access was unavailable.

## 2026-12-04 — Land conditions interface

- All 43 frontend tests passed. Updated coverage verifies stale requests, outside-city recovery and map fit, hidden missing postal codes, profile formatting and source details, gating real provisional comparison, demo isolation and listing multiple crops from a validated fixture.
- Flask smoke checks returned HTTP 200 for Assess, Help, the JavaScript and CSS assets, and Model evaluation. The rendered Assess page has unique IDs and the requested control labels. A registered point returned a barangay and six factors. An outside point returned 422. The database checksum was unchanged.
- JavaScript syntax and whitespace checks passed. The phone sheet has CSS for reduced motion. Windows Computer Use stopped before visual review because it could not verify the browser URL, so phone rendering and physical GPS were not checked.

## 2026-12-03 - Model percentages and report downloads

- Full discovery: 107 backend/research cases, 92 passed, 15 optional historical-kit skips, no failures (97.018 seconds). Seven added cases cover probability class ordering/invalid estimates, independent reproduction of the actual RF mean-tree probability, source-matrix/metric consistency, generated report content/files/ZIP, absent/stale selections and tampered/unknown/path-escaping report downloads. Extended missing-data tests assert neither predict nor predict_proba runs and unavailable probabilities stay null. Research/plotting-only test cases skip explicitly when their optional dependencies are absent.
- All 43 frontend tests passed with added result-card assertions for class confidence, Meets All probability, uncalibrated explanation, unavailable score text and pinned report link. JavaScript syntax, compilation, pip consistency and whitespace checks passed; existing joblib/NumPy deprecation and Git line-ending notices are non-failing.
- Generated 11 real PNGs plus HTML/CSV/JSON/ZIP from the existing sealed evaluation without retraining or changing labels/splits/model artifacts. Every evaluated metric was independently recomputed from confusion counts before plotting. Visual inspection of the balanced-accuracy chart and Cacao N/A figure confirmed readable titles, values and labels; no new browser/device visual pass is claimed.
- Fresh live-registry Flask clients returned HTTP 200 for /model-evaluation and the five metric charts, all three Ube confusion figures, comparison CSV and ZIP. An actual held-out Ube point returned meets_all probability 0.9333333333333333 and the same predicted-class confidence, with calibration=false. These describe rule-label estimates, not agronomic certainty. Existing crop-model unavailability is preserved.
- SQLite SHA256 remained `255f7f151f874b2c9571d2eb9a6303edf721e88f321c31bc7ddb3f1ee5ce57bb`. No guest records, criteria changes, retraining, activation, publication, commit or push occurred. Restart Flask and refresh to load the new backend/template/JS, then use Criteria & Sources → Model evaluation & reports. See MODEL_PROBABILITIES_AND_REPORTS.md for calculation sources and file paths.

## 2026-12-02 - Right-click coordinate copying

All 43 frontend cases passed. Five new tests verify clicked-position display and exact clipboard output, signs/zero/world-wrap/invalid coordinate handling, fallback cleanup/focus restoration after clipboard rejection, honest manual-copy feedback on failure and late copy completion isolated from a newer popup. The selected point/profile/session state and request count remain unchanged. JavaScript syntax and whitespace checks passed with existing line-ending notices. A fresh Flask client served /assess, assessment.js and map-floating.css with HTTP 200. No new backend/GIS/model rerun or browser/device/actual OS clipboard verification is claimed for this local client feature; browser permissions can still require manual copying, which has explicit feedback.

## 2026-12-02 - Provisional real-data pipeline and local integration

- Full discovery: 100 backend/research cases, 85 passed and 15 optional historical-kit skips, no failures (55.716 seconds). Seven new cases verify unchanged unvalidated requirements, endpoints/exact texture semantics, required-missing precedence, geographic buffers/native-cell purge, partial fitting without invented one-class models, runtime rule/model separation and hard-rule guard, version pinning and explicit loader failures. After criteria content-addressing/local selection, all 22 targeted provisional/prototype checks passed.
- All 38 frontend tests passed, including real provisional rendering, selected/unavailable model states, retained zero values and criteria/bundle request pinning. JavaScript syntax, compilation, pip consistency and whitespace checks passed with the existing non-failing Git line-ending/joblib-NumPy notices. No browser/device visual pass is claimed; a generated Ube RF validation/test confusion figure was inspected and has legible, unclipped labels.
- Actual new runs contain 12,178 generated (not guest) points. Verified all are inside the real city polygon, IDs are unique, labels recompute exactly, missing CSV targets are blank and retained core native-cell overlaps are zero. The final version uses the same fixed samples/splits/rules as initial v1, with a content-addressed criteria identity. All model/criteria/data manifests are hash-covered. Source raster hashes remain unchanged.
- Fresh Flask clients using the actual selected runtime bundle returned HTTP 200 for a held-out Ube-positive point, a Cacao rule-positive/model-unavailable point and a missing-pH point. Criteria states match saved real-data labels; missing data suppress all predictions; stale bundle versions return 409. Home/Assess/Criteria/Help/API criteria return 200 and report provisional status. Request handling did not modify SQLite.
- Selection commands backed up SQLite before adding/updating only `provisional_model_bundle`. Compared the original backup against current releases/layers/models/criteria/users/saved-assessment tables: all rows unchanged. No approved thresholds/reviewer credentials, research outcome labels, Cacao/Robusta models or study metrics were fabricated. Production remains explicitly disabled. Restart the normal Flask process and refresh before testing the updated UI.

Scientific limitation: only Ube supports the requested three-way spatial comparison. Cacao positives exist only in validation and Robusta positives are absent. The measured metrics quantify deterministic provisional rule agreement, not independent agronomic prediction. See [methods, CSV and full metrics](PROVISIONAL_MODELING_2026-12-02.md).

## 2026-12-01 - Mock criteria round-trip regression fix

Reproduced the incorrect real-registry lookup on the mock path with a failing regression, then fixed provider-specific criteria resolution. All 24 relevant backend checks passed (23 prototype/synthetic-training cases plus the actual GIS JSON-mock integration case). Requests now echo profile criteria/model/release IDs; the trained-synthetic draft-app test asserts the real criteria lookup is never called. Stale mock and stale real versions still fail independently. All 37 frontend tests passed, including the explicit criteria-version echo assertion; whitespace checks passed.

Fresh Flask clients using the existing live registry completed profile → assessment with HTTP 200 for both the JSON placeholder and generated demo-v1 pipelines, passing `fictional-fixture-003` and the pinned model/environment versions exactly as the browser does. The live database SHA256 remained `e955dd7593b0ee308246801f8e35cec7a9bc2a09265f6bd9b4c91bac58481995`. No retraining, registry writes, new approved criteria, source edits or activation were needed. No browser visual/full-suite rerun is claimed for this routing fix. Restart Flask and reload the profile before retrying.

## 2026-12-01 - Fitted synthetic mock training verification

- Full backend/research discovery: 92 tests, 77 passed, 15 optional historical-kit skips, no failures (51.233 seconds). Seven new synthetic-training cases cover deterministic generation without coordinates, nine actual fits/three exports, measured confusion totals, train-only scaler state, configured saved-file inference and explicit synthetic metadata, pinning, missing-value prediction suppression, artifact tampering, real/production isolation, overwrite refusal and model-path restriction. Additional manifest-schema validation was checked with the same seven-case targeted suite after the full run.
- All 37 frontend tests, JavaScript syntax, dependency consistency and whitespace checks passed. The new frontend case distinguishes a fitted synthetic demo warning from the original untrained JSON placeholder. Existing joblib/NumPy deprecation and Git line-ending notices are non-failing.
- The actual local CLI run generated `models/mock/generated/demo-v1/` from 1,500 fictional rows, seed 42. Saved-file Flask checks return simulated cacao/Robusta matches and Ube failure for the default fixture, all failures for the no-match fixture, and null predictions for all crops with a shared missing value. The three selected `.joblib` files load and execute; no score is reported as agricultural accuracy.
- Main SQLite SHA256 stayed `e955dd7593b0ee308246801f8e35cec7a9bc2a09265f6bd9b4c91bac58481995`. Real GIS sources/research rows/draft requirements were not training inputs and no guest records or activation were written. Demo files are local/ignored. No new browser/device visual pass or hosted deployment was performed. Set MOCK_TRAINED_BUNDLE and restart Flask only when choosing the documented synthetic mock demo.

## 2026-12-01 - Model folder separation verification

All 27 relevant checks passed: 26 prototype/model, application-CLI structure and deployment regressions, plus the actual GIS release's real/mock isolation check. Updated test imports/patches target `selecrop.models.mock`; deployment inventory requires `models/mock/crop_models.json`. Direct loader verification confirms the moved artifact retains identity `mock-crop-models-001-61293c8342786026`, exists in the inventory and resolves from the project root. The old source/asset locations are absent. Whitespace checks passed with existing line-ending notices.

This was a file/module organization change. No new frontend/browser run, full research-suite rerun, crop training or release activation is claimed. Existing UI code and sealed research outputs were not changed. Restart Flask to load the new imports.

## 2026-12-01 - Temporary mock model verification

- Full backend/research discovery: 85 tests, 70 passed, 15 optional historical-kit skips, no failures (90.861 seconds). New checks cover simulated/untrained metadata, shared-missing prediction suppression, model-content version pinning including reused declared version names, missing/invalid artifacts, feature/schema rejection, deployment inventory and real/mock isolation against the supplied GIS release. Production blocking remains covered.
- All 36 frontend tests passed, including the new mock-model request-version pin, simulated output/warning/version rendering, escaping and clearing results when returning to real mode. JavaScript syntax and whitespace checks passed. Existing line-ending notices and the research fixture's joblib/NumPy deprecation warning remain non-failing.
- Fresh Flask client returned HTTP 200 for the Assess page and mock assessment using `mock-crop-models-001-61293c8342786026`. The default fictional scenario predicts simulated meets_all for cacao/Robusta and fails_one_or_more for Ube. This is interface fixture evidence, not crop-model accuracy. All outputs explicitly declare simulated=true and trained=false; missing factors give null model predictions.
- A missing mock artifact does not affect default real-data assessments; only mock requests report mock_model_unavailable. Actual GIS integration checks preserve real boundary validation and the pinned environmental release while factors/results are simulated in mock mode. The live registry hash remained `e955dd7593b0ee308246801f8e35cec7a9bc2a09265f6bd9b4c91bac58481995`. No source release/model activation or research data write occurred.
- No new browser visual/device review is claimed for these label/version changes. Restart the normal Flask process and refresh the page, then choose Filter search → Data mode → Temporary mock model · Simulated. Final research-trained models remain unavailable.

## 2026-12-01 - Offline data-modeling verification

- Full `.venv/Scripts/python.exe -m unittest discover -s tests -v`: 80 discovered, 65 passed, 15 optional historical-kit cases skipped; no failures (65.267 seconds). All 12 new research cases passed, including actual fresh six-factor import/research drainage fallback without database mutation, clipped-grid sampling/holes/reproducibility, native zero/NoData/unmapped extraction, aligned/clipped derivatives, review/crosswalk/role gates, spatial block isolation, tamper detection, crop-specific exclusion/one-class refusal and nine artificial candidate fits/serialization/train-only preprocessing.
- All 35 frontend regressions passed. Research Python compilation, dependency consistency (`pip check`) and `git diff --check` passed; Git reports line-ending conversion notices. Joblib 1.5.2 emits a NumPy 2.5 array-shape deprecation warning during fixture loading; model round trips passed.
- Real pinned preparation ran twice: 905 points and identical artifact hashes (including rows, seven research rasters and both plots). Current run is `research/runs/mati-grid-2026-12-01-v2/`; its code hashes include the SQLite connection-close correction. All run hashes/source hashes verified. Independent scalar `native_cell` reads matched 84 saved factor samples, including missing values and actual zeros, with matching native indices/reasons.
- Both PNG plots were visually inspected for legible labels, titles and unclipped axes. No new browser/device visual pass was needed or performed; app UI source files were not changed by this work.
- Labeling the supplied draft fails explicitly before creating its output directory. No actual crop labels/models/metrics are generated. Nine-model test outputs are temporary artificial fixtures, deleted after testing; they are not agricultural evidence.
- Main SQLite SHA256 remained `e955dd7593b0ee308246801f8e35cec7a9bc2a09265f6bd9b4c91bac58481995` across verification. Public six-factor/default/pinned behavior, model unavailability, production gating and guest non-persistence are covered by the retained suite. No operational source edit, import/activation or publication was performed.

Limitations: agricultural review and required/advisory decisions are absent; drainage rules and Heavy clay mapping are unresolved. Sampled temperatures exceed the supplied Robusta maximum. The initial geographic plan has shared coarse native cells and no exclusion buffer. Actual crop training, model comparison claims, spatial generalization and web integration remain pending; see [DATA_MODELING](DATA_MODELING.md).

## 2026-12-01 - Stack soil texture below pH

All 35 existing frontend tests passed after the CSS change. Reviewed the cascade: the soil-specific single-column rule takes precedence over the generic mobile two-column factor grid. No new browser visual pass or backend/GIS rerun was performed for this presentation-only change.

## 2026-12-01 - Six-factor scope verification

Added regression coverage for a pre-update database containing an unavailable drainage raster and a historical draft rule: public pages/APIs omit it, complete six-factor assessments remain complete, retired overlay/filter/criteria requests fail explicitly, and historical rows remain intact. Fresh imports must contain exactly the six required factors plus the boundary. Mock tests cover every shared missing factor and the default missing-texture scenario. Frontend coverage checks 6/6 completeness and multiple texture categories. Verification: backend discovery ran 68 tests, with 53 passing and 15 optional historical-kit tests skipped because their original binaries are absent; all 35 frontend tests passed. JavaScript syntax, git diff --check and deployment bundle verification passed (110 original package checksums). Regenerated the active-release GIS audit/reference with six display products, preserving actual zero values and nullable pH gaps. No new browser/device visual pass was performed.

The current six-factor scope supersedes factor counts and drainage references in the dated implementation history below.

## 2026-11-12 - Texture replacement verification

- Full suite: 65 discovered, 50 passed, 15 optional legacy starter-kit tests skipped because their expected original paths are absent. The versioned November 2/current packages, actual rasters, source integrity, extraction, filters, overlays, restart and local HTTP checks ran. Eight new texture-specific tests also passed separately before activation.
- New cases verify the complete incoming checksum set, source fraction arithmetic and supplied classifier, each observed class/label, explicit 0–30 cm depth/native grid, missing texture/null plus all-crop insufficiency, six-factor/boundary invariance, source-specific legend/cache versions, explicit candidate activation, old-release pinning, corruption rejection and no guest/criteria/model writes.
- Ran the reviewed supplier derivation with all six supplied sand/clay windows; categorical, fraction, coverage and QA raster arrays are identical to the incoming outputs. The supplier's 19 representative/boundary checks and 20,301-composition lattice checks passed. Global provider downloads and field accuracy were not revalidated.
- All 25 incoming hash entries and 110 current release hash entries pass. Deployment preflight: 111 required files including sums, 22.90 MiB. The eight complete candidate layer records are validated. Incoming city GeoJSON matches the existing canonical export byte-for-byte; coordinate export roundoff has zero area difference from the registered GeoPackage, which remains the runtime boundary. Independent cell-intersection validation passed with the existing coverage policy.
- Main SQLite imported the candidate without activation, built seven displays, then explicitly selected environment-2311a822f7761b7c. Backup: instance/backups/selecrop-before-texture-update-20261112.sqlite3. Existing registry rows, 100 protected old-source/UI files and all guest/account/criteria/model counts were verified unchanged. Old pinned requests still return HWSD values. Current/default-fresh requests use the new texture and identical other six returned factor records; all public pages and seven overlay responses succeed.
- All 35 frontend interaction checks pass. JavaScript syntax, Python compilation and whitespace checks are recorded with the final review. No UI source bytes changed. No new browser/device or live external-provider visual pass is claimed.
- Refreshed environment_audit.json and gis_reference.json using scripts.verify_environment. Their previous current copies are retained in docs/history/environment-5ddea3ec11aacd9a/. Detailed new evidence is in texture_update_validation.json and TEXTURE_UPDATE_2026-11-12.md.

Texture counts: 13,564 valid / 14,222 positive-overlap cells, 658 missing, 237 missing inside-city cell centres; classes 1/4/6/7. Counts are not areas or accuracy measures. The source remains a study-derived depth-average estimate, with no trained inference or agricultural approval. No Git index/remote actions or changes to user-managed data/old_rasters were performed.


## 2026-11-12 - Organization and recoverable cleanup verification

Baseline: all 52 existing backend/GIS tests and all 35 frontend checks passed before source moves. A temporary harness captured original hashes and responses using a copied SQLite database and a disposable display cache; guest/live-state writes were avoided.

After organization:

- `python -m unittest discover -s tests -v`: all 57 tests passed, no skips (52 retained plus five CLI/nested-deployment regressions). This includes actual old/current GIS packages, fresh-database imports, overlays, filters, historical release pinning, missing values/zeros, explicit production blocking and a real local HTTP startup check.
- `node --test tests/frontend/frontend.test.cjs`: all 35 interaction/clock/navigation checks passed. Syntax checks for assessment.js, navigation.js and live-clock.js passed.
- All 124 original protected files have identical SHA256 fingerprints: existing data-tree files, six templates, static assets, supplied logo and live SQLite database. Four new crop-requirements READMEs are allowed additions; no protected source file was replaced or moved.
- All 47 normalized HTTP response fingerprints matched before/after, including all pages, static/logo assets, layer/source/boundary/criteria metadata, reference-point location/profile/assessment responses, mock/error cases, one environmental filter and all seven overlay PNGs. Only random `request_id` fields were excluded. All 18 URL/method pairs and four CLI command names match. Internal blueprint endpoint names are intentionally namespaced; the template logo endpoint remains compatible.
- Added CLI regressions exercise import-environment, import-draft-criteria, activate-environment and build-displays with disposable/mocked engineering inputs, including registry injection and pinned display release. The fifth regression verifies recursive inclusion of nested Python runtime modules in deployment inventory.
- `python -m scripts.check_deployment`: passed all 81 package hashes, 82 required files, 19.87 MiB. The optional `--check-index` gate correctly fails while 25 newly located runtime modules are unstaged; no source staging/unstaging or Git index change was performed. Any earlier ignored-but-tracked items also remain an operator review concern. This is a Git packaging prerequisite, not a local runtime failure.
- Python compilation, `git diff --check`, and trailing-whitespace inspection of new/reorganized source/docs passed. Existing Git line-ending conversion warnings are informational.
- All 92 quarantine files match INVENTORY.json after moving. Original paths are clear, destinations remain inside the workspace, review payload is ignored by Git, and no permanent deletions occurred.

See `reorganization_verification.json` for the captured before/after hashes and contract counts; local detailed snapshots/harness remain in ignored `tmp/reorganization/`. The review folder includes restore instructions. Templates/CSS/JavaScript/icons/logo bytes and rendered page bodies are unchanged; no new browser/device, live Photon/CDN, agricultural approval, training, performance benchmark or deployment is claimed. Existing Flask processes require restart to load the new source modules. No live release/criteria/model activation occurred.

## 2026-11-04 - Date and time header

All 35 frontend tests pass. The clock regression now verifies visible date/year, Philippine time, per-second ticking, visibility catch-up and the date changing at local midnight. live-clock.js syntax and git diff --check pass. Fresh Flask pages and clock assets return 200 with the expected date/time nodes. No new browser/device visual pass or unrelated backend rerun was performed.

## 2026-11-04 - Search-bar coordinate input

Passed all 35 frontend tests, JavaScript syntax and git diff --check. New tests verify decimal pairs with/without parentheses, signs/whitespace/zero, map centering, latitude-first range validation, malformed input preserving selection, no coordinate queries sent to place search, and aborted/late place responses. Existing selection, release/city validation, profile/recommendation/filter cancellation tests now select coordinates through the main search form. Removed coordinate IDs return null in the fixture, exercising first-run behavior without the old form.

Fresh Flask Assess/Help/static responses return 200. Assess HTML has unique IDs, main search and environmental form, and no coordinate-form/latitude/longitude elements. No new browser/device visual pass or backend/GIS rerun was performed. Manual check after restart: search (6.955, 126.216), verify the card/city result, try an invalid pair, then a normal Mati place name; confirm Filter search contains environmental controls only.

## 2026-11-04 - Multiple choices and custom ranges

Passed 32 frontend tests and 10 backend tests from test_filters.py, assessment.js syntax, git diff --check and Flask page/asset checks. Added backend coverage for nonadjacent legend-bin union plus custom values, exact internal/final bin boundaries, category OR combined with numeric factors, and invalid bins/ranges. Added frontend coverage for multi-drainage choices, bin IDs rather than rounded labels, editable custom limits/zero, extra-row removal and full reset. Existing stale-response/image, timeout, mode/pin and native-GIS reference tests still pass.

A real POST using ph bins [0,2,4], custom ph [5.3,5.35] and drainage codes [4,6] returned HTTP 200 and 115394 matching map pixels. Labels remain display ranges, not agricultural criteria. No new browser/device visual pass or full unrelated backend rerun was performed. Manual follow-up: open several checkbox options per factor, combine custom values/ranges, check Add/remove/Any/Clear and keyboard Escape, and verify the map clears stale results before reapplying.

## 2026-11-04 - Environmental Filter search verification

Passed all 50 Python tests and 30 Node frontend tests, JavaScript syntax and git diff --check. Added eight backend tests in test_filters.py: disposable engineering rasters verify inclusive zero and one-sided limits, explicit NoData plus masks, category mappings/AND, all-transparent no matches, malformed inputs, immutable/pinned releases, unavailable/changed assets, disabled prototype/production modes, no research/training writes, and actual PNG matches compared with independent native_cell samples over the real rasters/city boundary. These engineering fixtures are never installed in the operational registry.

Added five frontend interaction tests covering pinned payloads and zero/categories, an independent map pane/legend, unchanged point/regular overlay, edits/clear/mode cancellation, late responses/images, range validation, no matches, image failures, release mismatch and timeout recovery. Fresh Flask page/static checks pass with unique IDs and no nested forms. A real seven-factor query returned 249074 matching map pixels and excluded 28598 pixels missing selected data for the stated test constraints; these are display-grid counts, not land area, crop/model metrics or training labels.

Browser review was blocked when Computer Use could not verify the Windows browser URL during navigation. No rendered filter-panel/mobile screenshot pass is claimed. Manual follow-up: restart Flask, hard-refresh, open Filter search, verify all factor controls, apply/clear numeric and category combinations, inspect pink matches/legend against outlines, change inputs during requests, switch modes, and check compact widths. Highlight samples are approximate visual coverage and do not replace point extraction at a chosen location.

## 2026-11-04 - Soil profile card layout

Passed assessment.js syntax and all 25 existing frontend tests, including seven-factor rendering, retained zero values, escaping and modal interactions. git diff --check passes with existing unrelated line-ending warnings. Fresh Flask Assess and changed stylesheet/script responses return 200. No new browser visual pass, markup-only test or full backend/GIS rerun was performed. Manual follow-up: check equal default desktop card heights, pH/texture side by side, full-width drainage, wrapped missing reasons and expandable source details.

## 2026-11-04 - Lower mobile/tablet selected card

All 25 existing frontend interaction tests pass; git diff --check passes with existing unrelated line-ending warnings. Flask serves the updated floating stylesheet successfully. The change only reduces responsive bottom spacing and reserves horizontal room for the right controls. No new markup-only tests or backend/GIS rerun were added. The supplied screenshot guided the correction; this pass did not include a fresh browser/device visual check. Manual check: at tablet and phone widths, confirm the card sits above Legend near the bottom and remains left of target/zoom, with profile/recommend/cancel actions reachable.

## 2026-11-04 - Compact modal layout checks

Passed: 25 existing frontend interaction tests, assessment.js syntax, 10 tests from test_app.py, fresh Assess/template and changed asset HTTP 200 responses, unique HTML IDs, and git diff --check. No new markup-only tests were added. No environmental extraction, model or API behavior changed, so the full GIS suite was not repeated.

Chrome screenshot review: default real profile at Culian (6.99394, 126.17386) shows all seven available factors, three group cards, closed source disclosures and the action button together without a scrollbar in narrow and maximized desktop windows. Recommendation cards were changed to the same three-column compact pattern but were not visually verified: user input was detected and the browser entered DevTools, so automation stopped interacting. Physical mobile, enlarged text, missing-factor layout and expanded disclosures remain manual layout checks. These retain overflow scrolling; no universal no-scroll claim is made.

## 2026-11-04 - Dialog and floating-control revision

- Passed: all 25 Node frontend tests. Added coverage for independent modal routing, pinned-profile reuse, Escape/focus return, closing/aborting pending recommendations without late continuation, verified GPS labels/coordinates/accuracy, and the clock ticking in Philippine time with visibility catch-up. Updated former stepper assertions to direct dialog/cache behavior.
- Passed: all 42 Python backend tests, including actual GIS extraction and service regressions. Both changed JavaScript files pass node --check. CI also syntax-checks live-clock.js.
- Passed: fresh Flask page/static responses (200), unique HTML IDs and the two expected dialog elements.
- Partial visual review: Chrome narrow desktop showed the live clock, removed bottom notice, stationary white open legend, notification and selected card. Inspection led to a CSS correction for target/zoom stacking and extra narrow-screen card clearance. Computer Use then stopped because it could not confidently determine the Windows browser URL; the final CSS adjustment and open dialogs were not visually rechecked. No physical mobile, actual geolocation permission/accuracy, or native dialog keyboard-traversal pass is claimed.

Manual follow-up after restarting Flask: open/close Legend and confirm its button stays at bottom left; check both corner controls against the card at desktop and phone widths; open Profile from the card and Recommendations from the green button; test close/Escape and retry after service failure; grant GPS permission manually and compare the reported accuracy/name/coordinates. Source rasters retain their documented periods even while the header clock ticks.

## 2026-11-04 - Centered-card layout verification

- Existing frontend suite: 21 passed, 0 failures. Covers selection clearing, direct Recommend Crops sequencing/pinning/stale guards, disabled outside-city actions, legend toggling, provider changes and the existing map controls.
- assessment.js syntax: passed.
- Fresh Flask smoke check: Assess and map-floating.css both return HTTP 200; each floating legend, selection and notification ID occurs exactly once.
- Chrome visual check: maximized desktop and a narrower desktop window, with a real outside-city notification after selecting the engineering test coordinate (0,0). Confirmed the new compact bottom-center card, separate notification and scrollable legend. The actual outside-city result keeps Recommend Crops disabled.
- Location/zoom controls: the first narrow review found overlap with the selection card; a shared selection clearance was added and checked in the final layout.

The running normal Flask server cached the previous Jinja template, so review used a fresh local process on port 5051. The review server was stopped afterward. Restart the normal server before reviewing its updated template. No new low-impact markup tests were added; the backend/GIS suite was not repeated for this layout-only revision. Physical mobile, mobile emulation, open data-panel layouts and all browsers were not visually checked in this pass. The current frontend checks and desktop visual review are not new scientific or model-validation evidence.

## 2026-11-04 - Render preparation and compact-checkout verification

| Check | Observed result |
| --- | --- |
| Updated deployment bundle | 81 checksums verified; 82 required files including sums; 19.87 MiB |
| Full local Python suite | 40 passed, 0 failures, 51.079 seconds before the final two index-preflight cases were added |
| Deployment validator suite | 6 passed, including the final two index-preflight cases; current backend inventory totals 42 cases |
| Index safety cases | A complete staged fixture passes; a forced ignored staged fixture fails; both leave their temporary test index bytes unchanged |
| Full local frontend suite | 21 passed; both JavaScript syntax checks passed |
| Compact source checkout preview | About 20.8 MiB with all checksum-listed data and source/test/docs; historical binary kit and excluded local files absent |
| Preview Python suite | 25 passed, 15 optional historical-input cases skipped, 0 failures, 40.065 seconds (before final two index cases) |
| Preview frontend suite | 21 passed, 0 failures |
| Actual source index preflight | Intentionally blocked: new config files not staged; separately detected 96 ignored files still staged. No index mutation performed. |

The compact preview used the same Windows Python with a different source directory and fresh registry/cache; it is not a Linux/Gunicorn/Render test. CI is prepared to install the deployment requirements and run the real current-data suite on Ubuntu after publication. The historical kit tests are explicitly optional in a checkout without their binary source inputs. The updated package, actual extraction, all seven overlays, missing-data/model-pending handling and real HTTP startup remain tested in the preview.

Four new asset cases reject missing/modified/escaping/unverified assets and preserve the complete checksum bundle. Two additional Git cases test successful preflight and ignored-staged-file rejection without writing the inspected index. All fixtures are isolated temporary engineering inputs.

Render Blueprint fields, Python pinning and auto-deploy behavior were checked against current official documentation. No cloud Blueprint validation, remote Actions execution, Gunicorn execution on Windows, cloud memory benchmark, public deployment or new live browser pass is claimed. Refresh staging and obtain a green first Linux Actions run before creating the demo service.

## 2026-11-04 - Manuscript acceptance gaps reviewed

This audit used the actual code, source inventory, read-only registry counts, complete relevant manuscript pages and rendered flowchart/mockup/appendix pages. No code behavior changed, so the existing regression suite was not repeated merely for a documentation review. Existing software-test passes remain separate from agricultural validation, ML evaluation and intended-user acceptance.

The manuscript requires profile/results within five seconds for at least 90% of valid requests; at least 95% valid-request completion without processing failure; reproducibility for identical versioned inputs; and correct approved-criteria results in every validation case. These operational targets have not been benchmarked. Spatially held-out ML metrics, intended-user/ISO-characteristic evaluation and desktop/mobile Chrome/Edge/Firefox compatibility evidence are also outstanding. See MANUSCRIPT_GAP_ANALYSIS.md; no target is reported as achieved by this audit.

## 2026-11-04 - Legend/direct-action and model-readiness checks

This revision changes the real assessment contract: recommendations require validated trained models; imported criteria are draft dataset references only. Earlier draft-rule recommendation checks below are historical and superseded by this revision.

Frontend: 21 tests pass, including four new interaction regressions for the default-open legend and independent visibility through factor changes, direct-card profile/status sequencing and version pinning, result reuse, duplicate clicks, stale profile rejection, profile failure and outside-city blocking. Existing stale-search/provider/scenario/geolocation and real-overlay controls continue to pass. Both JavaScript syntax checks pass.

Backend tests cover the existing data integration and new template controls. The engineered complete matching draft-reference import now asserts zero recommended IDs, null complete-profile criteria outcomes, model_pending factor records and unavailable models, while retaining immutable reference versions and unit validation. Complete and missing-factor real profiles, explicit mock fixtures, release pinning, production blocking and fresh database/cache startup remain covered. All 36 backend regressions, 21 frontend regressions and both JavaScript syntax checks passed. The actual-current-data smoke check rendered five pages and verified zero real recommendations and null model predictions.

Browser attempt: a separate Chrome tab was opened for the local review server. The server returned HTTP 200 for Assess, CSS/JavaScript, layer metadata, pinned boundary and rainfall PNG. Computer Use then stopped because it could not determine the current browser URL with enough confidence to enforce policy. No further UI action or alternate browser-automation path was attempted. The updated controls were not visually verified; desktop/mobile visual review remains outstanding. The temporary local server was stopped afterward.

## 2026-11-04 - Updated data and first-run verification

Executed with the project's existing `.venv` and Node on Windows:

| Check | Result | Scope |
| --- | --- | --- |
| Python unittest discovery | **36 passed**, 0 failures, 30.236 seconds in the initial full run | Existing regression suite plus 7 updated-package integration tests |
| Node frontend suite | **17 passed**, 0 failures | Existing synthetic DOM/map regression checks |
| JavaScript syntax | Passed | Both assessment.js and navigation.js |
| Dependency installation / pip check | Passed | Pinned requirements already satisfied; no broken requirements |
| PowerShell launcher syntax | Passed | Parser accepts start.ps1; creates missing venv, installs pinned requirements, runs app from project directory |
| Package checksums | **81/81 match** | Two `.geojson.json` entries copied to canonical manifest names after byte verification; original ZIP and extracted originals preserved |
| TIFF read audit | **56/56 readable** | All analytical, annual and coverage rasters read; CRS, finite valid values and unscaled headers checked |
| Climate period consistency | Passed | 20 annual rasters each, same native grid/mask; maximum rainfall difference 0.0001586914063 mm/year, temperature difference 0.0000011444092 Celsius |
| Fresh database + empty display cache | Passed | Automatic updated import, all 7 overlays, public pages, actual factors, real HTTP startup and restart without reimport |
| Overlap geometry | Passed | Exact positive-area mask agreement on all native grids; counts match supplied audit, outside selected points rejected |
| Corrupt updated-package import | Passed | Checksum failure creates no release and activates nothing |
| Actual app.py process | Passed | HTTP 200 for updated metadata, Assess, Criteria, Environmental Data, boundary and rainfall PNG; no traceback; test process stopped afterward |

`docs/updated_package_validation.json` records the independent full-package read/annual consistency checks. `docs/environment_audit.json` and `docs/gis_reference.json` now describe the updated active release. `_legacy.json` copies preserve earlier evidence for the historical kit and its tests. The original Methods worked pH location is retained, with row/column indices recomputed from the new raster crop window. Actual inside-city zero values and the missing-pH location were reverified. Complete profiles still report criteria configuration pending; missing shared factors make all crops insufficient; no guest assessments were saved.

The supplied fractions agree with independent native intersections to within 0.0001 absolute cell fraction; observed maximum terrain discrepancy is 0.0000532. Positive-area mask membership must match exactly. No coverage weight or tolerance is applied to point values. Current overlap-source NoData counts are pH 1,271, texture/drainage 114 each, climate 104 each, terrain 0; these are counts of partial/whole native cells, not missing area. Missing city-centre counts remain a separate measure.

Limits: existing-environment dependency installation was tested; installing from an empty virtual environment was not repeated. External tiles/CDN availability, browser geolocation and visual desktop/mobile behavior were not tested. Tests establish the observed first-run behavior and cannot guarantee external service availability. Production remains explicitly disabled, with agricultural rules and trained models still unavailable.

## 2026-11-02 ? Layer availability regression checks

Reproduced the original failure: `/api/layers` and `/api/boundary` returned 503 (`asset_changed`) because registered paths pointed to the former project directory. Before repair, the full backend run had three page subtest failures and one layer-route error attributable to those stale paths. Verified 21/21 kit hashes and repaired paths with trusted re-import, retaining the active release.

After repair: 29 backend tests pass, 17 frontend tests pass, and `node --check static/js/assessment.js` passes. Added regressions cover JSON service errors with retry recovery, non-JSON responses, empty collections, request timeout, pinned boundary retry/release mismatch, verified path relocation and transactional rollback on registry disagreement. Existing extraction, source integrity, release pinning and display checks also pass. The actual running localhost server returned HTTP 200 for `/api/layers` (7/7 available), `/api/boundary`, `/api/overlays/rainfall.png` and the updated assessment JavaScript. These are API/synthetic-DOM checks; no browser visual pass is claimed.

Zoom-position follow-up: all 13 existing frontend tests passed after relocating the controls; the assessment page renders HTTP 200. No new visual/mobile pass is claimed.

Executed 2026-10-08 on Windows using the project .venv (Python 3.14, Flask 3.0.3, Rasterio 1.5.2, Shapely 2.2.0, PyProj 3.8.0, NumPy 2.5.3, Pillow 12.3.0) and Node 24.14.0.

| Check | Result | Actual scope |
| --- | --- | --- |
| .venv Python unittest discover | **27 passed**, 0 failures, 15.440 seconds reported | Original provider/search checks plus actual kit/hash/geometry/reference/cells, missing/unmapped/zero, pending rules, explicit mock, readonly/path safety, old release pinning, integrity failure, style cache and PNG tests |
| Node frontend suite | **13 passed**, 0 failures | Simulated DOM/map: old/stale requests, selection/provider changes, search/ZIP/card, drawer focus/Escape/collapse, geolocation races, single real overlay, opacity, independent outline/marker visibility, city checks and pinned release/absent criteria |
| Both JavaScript syntax checks | Passed | assessment.js and navigation.js |
| 21 SHA256 kit checks | All match | Original kit files untouched; checks include manifest, boundaries, seven factors, legends and degree-slope alternative |
| City/barangay geometry | Passed | One valid city, 26 valid polygons; unique codes/names agree with CSV; city and union difference 0; computed UTM52N area 708.800045609487 km² |
| Seven raster metadata/coverage audits | Passed | Readability/count/type/CRS/dimensions/resolution/NoData/scales/offsets, actual min/max, centre-mask counts and zero valid centres outside |
| Alternative degree slope | Passed | Same grid/mask as percent; verified 100*tan(degrees*pi/180) within float tolerance; not registered as eighth factor |
| Raw GIS reference | Passed | Supplied Methods pH row17/column65 and independent rasterio.sample of all seven factors; no QGIS verification claimed |
| Seven display derivatives | Generated | EPSG:3857 654×2048; checksum-keyed cache; inverse bounds and city-mask alpha checked; actual pH derivative visually inspected as a standalone PNG |
| Flask test-client pages | HTTP 200 | Home, Assess, Help, Criteria & Sources and Environmental Data; not browser layout evidence |

## Reference values and provenance

docs/gis_reference.json records coordinates derived from actual native cell centres, source hashes and independently sampled raw values/indices. They are reproducible verification points, not invented agricultural samples/training labels.

The supplied pH worked example at zero-based row17/column65 gives (5×49+10×50+15×51)/300 = 5.033333. Its transformed WGS84 point is latitude 7.068618391915484, longitude 126.28371843512271. Raw pH is 5.0333333015441895, matching within Float32 tolerance and confirming no second scale division. At that point: rainfall 2015.6964111328125 mm/year, temperature 25.296220779418945 degrees Celsius, elevation 611.88037109375m, slope 82.19341278076172 percent, texture code10 Sandy clay loam, drainage code4 Moderately well drained. These six other reference values came from independent raw sampling, not the methods example.

Actual zero elevation and zero slope are retained/available. At latitude 7.005736322027118, longitude 126.33176730815134, pH is source NoData and all other six raw factors are available. All crops return Insufficient Data. The kit audit records 752 missing pH city cell centres and one missing categorical cell each. Profiles at exact edges may have additional missing cells because a containing cell centre/footprint can cross the administrative boundary; native masks are not imputed.

Tests include an exact city vertex accepted by covers, outside origin rejection, swapped/range/type validation, native cells in WGS84/UTM52N/interrupted Goode Homolosine, actual CSV categories and a deliberately removed category mapping. Temporary engineering criteria test inclusivity/units/comparisons/all passing crops; these equality rules are not agricultural criteria and are never installed in the application DB.

## Display and release checks

PNG arrays are compared with a city mask in the same projected transform: outside alpha is zero; inside alpha is nonzero, including grey NoData. Category RGBA values remain within exact registered palette entries, confirming no interpolated class colors. Numeric bounds are inverted from EPSG:3857 to Leaflet bounds. Source extraction matches before/after derivative generation and a test-only style change; cache identity changes independently of analytical values.

A test-only copied metadata release exercises active-release switching while old metadata/profile/assessment remain pinned. The actual application has no crop criteria or model records activated. Tests for missing/invalid factors preserve nullable values; changed analytical hashes fail explicitly without substitution or path leakage. Safe registered IDs reject arbitrary-layer access.

## Limits and manual browser checks

Browser inventory is empty. Real screenshots, live Leaflet tile/overlay load behavior, physical mobile rendering, browser geolocation prompts and real keyboard traversal were **not verified**. The standalone PNG inspection and numerical alignment checks do not replace browser QA. No browser installation, QGIS validation, model evaluation, agricultural review or production latency benchmark is claimed. Historical 0.2 Photon queries were successful; they were not re-run as new scientific evidence.

Restart the local server with .venv Python and refresh. At desktop and 390px widths: check compact logo/header/sidebar, drawer focus/Escape, full-map search and place/ZIP card, server inside/outside message, and panel/bottom-sheet scroll. Switch rainfall/temperature/pH/texture/drainage and verify the matching range/class/unit/period/NoData legend, one factor at a time, opacity and outline/marker independence. Check map alignment against the actual outline while zooming/panning. Select the documented pH reference and missing-pH point. Move a point during pending membership/profile/results requests; confirm no stale card/profile/results. Switch Mock/Draft and deny My Location permission. Enable reduced motion. These remain a manual checklist, not reported passes.

Earlier 0.1/0.2 checks covered isolated mock behavior (10/15 backend and 5/10 frontend tests respectively). The current integration explicitly supersedes their missing-boundary/raster limitations.
