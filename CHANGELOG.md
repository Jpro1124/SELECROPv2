# Changelog

## 2026-12-05 — Shared mobile Menu and page spacing

- Matched the mobile Menu to the assessment styling and tightened spacing on Home, Criteria & Sources, and Help.

## 2026-12-05 — More space on the assessment map

- Placed Filter above Map layers in the upper right and sized both buttons to fit their labels.

- Moved the assessment Menu to the left of search and aligned its navigation panel beneath it.

- Removed the assessment map’s floating logo and moved search beside Menu. Made the selected-location card’s fonts, buttons and spacing scale with the viewport.

## 2026-12-05 — Compact selected-location card

- Reduced the selected-location card’s footprint on narrow and short screens and anchored it just above the bottom controls.

## 2026-12-05 — Floating Menu and closed legend

- Replaced the assessment header with a floating logo chip and Menu, and made the legend closed on first load.

## 2026-12-04 — Cacao farm hero and assessment labels

- Added responsive WebP versions of the supplied cacao photo and refreshed the homepage hero.
- Aligned assessment and Help labels and improved narrow-screen profile and crop table layouts.

## 2026-12-04 — Enable provisional comparison on Render

- Added a pinned deployment copy of the Ube Random Forest and its evaluation report so fresh Render demo instances can serve crop comparisons.

## 2026-12-04 — Show current crop requirements

- Added sourced draft requirement tables for Cacao, Robusta coffee, and Ube to Criteria & Sources.

## 2026-12-04 — Public site UI and copy

- Simplified Home, added crop requirement links, and surfaced configured comparison availability.
- Aligned public action labels, clarified assessment feedback, and improved mobile navigation and Help.
- Added public environmental source cards and technical details, with draft criteria status shown separately.

## 2026-12-04 — Assessment mobile layout follow-up

- Moved Use my location below zoom, stacked Map layers above the condition filter on phones, and aligned mobile Soil factors with the other groups.
- Restored Recommend crops in the land conditions footer for available results, with provisional labels and evaluation details.

## 2026-12-04 — Land conditions first on the assessment map

- Fit the map to Mati City, emphasize the outline, and label the map tools and location button.
- Show barangay and coverage first, with a single land conditions action, collapsible location details and outside-city recovery.
- Format factor values for reading, group source information in disclosures, and open land conditions as a bottom sheet on phones.
- Put custom limits under Advanced filters, group simulations in the Demo area, and gate real crop comparison on validated model availability.

## 2026-12-03 - Prediction probabilities and downloadable model evaluation

- Added actual uncalibrated per-class/predicted-label probabilities to real provisional outputs, with null handling and calculation explanations.
- Added an in-app evaluation page and integrity-checked PNG/CSV/JSON/HTML/ZIP downloads for existing metrics, including explicit not-evaluable figures for unsupported crops.
- Generated five metric charts, three Ube model confusion figures and class/status figures without modifying models, labels or sealed research runs.

## 2026-12-02 - Copy coordinates from a map right-click

- Added a latitude/longitude popup with click-to-copy, six-decimal latitude-first output, clipboard fallback and accessible status feedback.
- Preserved the selected assessment point and existing data/model workflows; added five frontend regressions and Help instructions.

## 2026-12-02 - Real-data provisional rules and spatial model comparison

- Applied current unvalidated requirements explicitly provisionally to 12,178 real Mati grid samples; exported labeled CSV, factor states, null reasons and class distributions.
- Added buffered geographic evaluation with no shared retained source cells, partial per-crop training/reporting, comparison CSV and confusion figures. Selected Ube RF; Cacao/Robusta remain not-evaluable due to class shortages.
- Added a hash-pinned local provisional model/criteria adapter and backed-up SQLite selection. Real profile UI and Criteria & Sources now show supplied requirements and available model output with unvalidated status. Production, reviewed workflows and synthetic mocks remain separate.

## 2026-12-01 - Fix mock recommendations rejecting their profile's criteria

- Fixed fictional mock criteria IDs being looked up in the real registry before provider selection.
- Preserved mock criteria/model pinning and real criteria validation; added full profile-to-assessment regression payloads for both mock implementations.

## 2026-12-01 - Trained synthetic mock model generation

- Added a synthetic-only training CLI that fits nine RF/SVM/Gradient Boosting pipelines and exports three selected model files with real calculated demo metrics/provenance.
- Generated a local 1,500-row demo bundle under `models/mock/generated/demo-v1/`; files are isolated and ignored by Git.
- Added optional mock-only bundle inference, schema/integrity/version checks, missing-input suppression and accurate trained-synthetic UI labels. Real/scientific training and production gates remain unchanged.

## 2026-12-01 - Model file organization

- Separated top-level `models/mock/` and reserved `models/trained/` artifacts from `selecrop/models/` loading/prediction code.
- Updated loader paths, imports, deployment inventory, tests and documentation. Preserved the mock artifact bytes/version and existing inference behavior.

## 2026-12-01 - Temporary mock model integration

- Added a JSON artifact with three deterministic mock models and a schema/unit-checked prediction service.
- Connected explicit mock mode to simulated predictions, model versions and profile-to-assessment hash pinning. Missing factors suppress predictions; missing/malformed models fail separately.
- Updated mode selection/warnings and deployment inventory. Kept real profiles, research/criteria gates and production blocking separate from untrained mock inference.

## 2026-12-01 - Offline GIS dataset and gated modeling workflow

- Added reproducible seven-factor research preparation, native extraction, missing reasons, source/code hashes, whole-block splits and numeric factor plots; completed a 905-point local run.
- Recorded supplied unvalidated crop requirements, explicit pending roles, slope endpoints, unchanged Robusta temperature maximum and unresolved Heavy clay mapping/drainage decisions.
- Added reviewed-label gates, crop-specific insufficient-data exclusion, train-only preprocessing, RF/SVM/Gradient Boosting comparisons, validation selection, required metrics and research-only pipeline export. Exercised model mechanics with artificial engineering fixtures only.
- Documented source-resolution/split limitations, review prerequisites and deferred actual training/public integration. Kept the public six-factor workflow and explicit model/production gates.

## 2026-12-01 - Stack soil texture below pH

Stacked soil texture below soil pH in the selected-point Environmental Profile modal, including the mobile layout.

## 2026-12-01 - Removed soil drainage

Removed soil drainage from operational environmental factors, map layers, legends, filters, profiles, comparisons, completeness and draft criteria. The system now uses six factors: rainfall, temperature, elevation, slope, soil pH and soil texture. Updated mock fixtures, imports, existing-release compatibility, project instructions, user help and regression coverage. Original GIS bundles and dated evidence remain preserved.

The current six-factor scope supersedes factor counts and drainage references in the dated implementation history below.

## 2026-11-12 - Updated active soil texture

- Activated environment-2311a822f7761b7c using the supplied study-derived OpenLandMap v02 0–30 cm categorical raster and its own legend/coverage.
- Preserved previous release/sources; retained identical other six factors and boundary; backed up SQLite and historical audit evidence.
- Added explicit validation-record/source/depth and category-label-column import support plus a release-preparation script and eight actual-data regressions.
- Updated fresh-install defaults and current source/version/audit documentation. Verified missing values, source-specific codes, overlays/filters and old-release pinning without changing UI assets.
- 50 backend checks passed, 15 optional legacy tests skipped; 35 frontend checks passed. No model training/activation, criterion approval, staging or publication.


## 2026-11-12 - Organized source packages and recoverable cleanup

- Extracted configuration, CLI registration and HTTP blueprints from the factory; grouped processing, SQLite and import code into packages.
- Separated shared definitions from fictional providers; retained existing URLs, UI bytes, source data, database and scientific status.
- Moved tests into backend/frontend directories, updated CI commands and made deployment inventory recursive.
- Added management/deployment regression coverage and system/folder guides.
- Added documented future research/criteria workspaces; moved 92 non-runtime artifacts into a checksum-inventoried review folder with restoration guidance.
- No permanent deletion, model implementation, criterion approval, release activation, staging or publication.


## 2026-11-04 - Header date and time

- Added the visible Philippine date alongside time and renamed Live clock to Date & time.
- Stacked date/time on phones; retained automatic midnight rollover and second updates.
- Passed 35 frontend tests, syntax and Flask page/asset checks.

## 2026-11-04 - Coordinate entry through the main search bar

- Removed Latitude, Longitude and Select coordinates from Filter search.
- Added local decimal coordinate parsing in (latitude, longitude) format, with range checks, map centering and existing city validation.
- Kept coordinate queries out of external place search and rejected stale place suggestions. Updated search guidance and Help.
- Passed 35 frontend tests, JavaScript syntax, whitespace and Flask page/assets checks; no new visual pass claimed.

## 2026-11-04 - Multi-select legend filters with custom ranges

- Added checkbox dropdowns for multiple legend ranges and drainage/texture categories.
- Kept custom numeric values/ranges in decimal text fields, with Add/remove controls and no spinners.
- Apply OR within a factor and AND across factors; exact registered legend boundaries and inclusive custom limits are preserved.
- Added per-factor reset, selection summaries and dropdown Escape behavior. Passed 32 frontend and 10 backend filter tests plus real-query/page checks; no new visual pass claimed.

## 2026-11-04 - Environmental Filter search

- Renamed Selection tools to Filter search and added five inclusive numeric ranges plus registered texture/drainage categories below Select coordinates.
- Added real, pinned-release raster filtering with AND logic, city clipping, missing-value exclusion, valid zero handling and ephemeral map highlights.
- Added a pink map pane/legend, Clear, validation/error/empty-result feedback and stale request/image cancellation. Crop criteria, inference and research storage remain separate.
- Updated Help/API documentation. Passed 50 backend and 30 frontend tests plus page/assets/syntax checks. Browser review stopped on URL verification; no new visual pass claimed.

## 2026-11-04 - Align Soil environmental profile card

- Moved Soil texture beside Soil pH, with drainage on the full row below.
- Equalized desktop profile card heights and aligned source disclosures without clipping values or reasons.
- Passed JavaScript syntax, 25 frontend regressions, whitespace and Flask page/assets checks; no new browser visual pass claimed.

## 2026-11-04 - Lower mobile/tablet selected-location card

- Reduced excessive vertical clearance so the selected card stays near the map bottom.
- Reserved room beside target/zoom and adjusted open-legend spacing.
- Passed 25 frontend regressions, stylesheet serving and whitespace checks; no new device visual pass claimed.

## 2026-11-04 - Compact assessment modals

- Widened both dialogs and reduced padding, margins and repeated summary text.
- Arranged Climate/Terrain/Soil and the three crop cards in parallel desktop columns; combined profile badges in one row.
- Preserved readable values, units, missing reasons, crop explanations and expandable source/version details. Small screens and expanded details retain scrolling.
- Passed 25 frontend tests, 10 application tests, JavaScript syntax and Flask template/assets checks. Chrome confirmed the full default profile fits in narrow and maximized desktop windows; recommendation visual review was interrupted by browser use.

## 2026-11-04 - Corner controls, separate modals and live clock

- Kept the enabled-by-default Legend toggle white at bottom left, with content above the stationary button; removed the bottom overlay/model notice.
- Made My Location icon-only and stacked target/zoom at bottom right, reserving space for the centered card on narrower layouts.
- Resolved GPS selections to verified barangay labels while retaining coordinates and reported accuracy, with no invented street/ZIP.
- Replaced numbered panel stages with independent profile and recommendation dialogs, explicit retry/close/Escape actions and stale-request cancellation.
- Replaced the header status text with a Philippine-time clock updating each second; raster source periods and model limitations remain explicit.
- Passed 25 frontend and 42 backend tests, JavaScript syntax and Flask page/assets checks. Partial Chrome inspection prompted a spacing fix; final spacing and open dialogs could not be visually rechecked because Computer Use stopped on browser URL verification.

## 2026-11-04 - Compact centered location card

- Moved Selected Location into a compact horizontal bottom-center dock based on the supplied Google Maps reference.
- Separated the search/notification/legend column from the card; natural-flow notification height constrains the scrollable legend instead of overlapping it.
- Preserved direct Recommend Crops, profile and cancel actions; shortened visible coordinate text with an explicit accessible latitude/longitude label.
- Added selection clearance so zoom/My Location controls remain above the card.
- Verified 21 existing frontend regressions, JavaScript syntax, Flask page/static responses and Chrome desktop/narrow-window layout. Normal-server template refresh requires a Flask restart; physical mobile and open-panel visual review remain outstanding.

## 2026-11-04 - GitHub and Render development workflow preparation

- Added free Render demo configuration, a Python version pin, separate Gunicorn requirements and Linux CI gated deployment settings.
- Added read-only checksum/Git-index preflight and a shared default environmental-manifest setting; missing/changed/unsafe assets and ignored staged files block readiness.
- Added staging exclusions for local research/output and unlisted duplicates, keeping all 81 checksum-listed active assets. Existing staged selection is not changed automatically.
- Documented first deployment, development/main branches, tested updates, data activation, SQLite persistence and recovery in docs/DEVELOP_AND_DEPLOY.md.
- Verified full local tests and a compact source-checkout preview; optional historical tests skip only when their binary inputs are absent. Remote CI and Render provisioning remain pending. No commit, push, merge or publication performed.

## 2026-11-04 - Manuscript gap audit

- Reviewed the 81-page supplied manuscript, including visual flowcharts/mockups/appendix, against current code and read-only registry records.
- Added docs/MANUSCRIPT_GAP_ANALYSIS.md with page references, implemented foundations, incomplete scientific/admin/evaluation workflows and a dependency order.
- Distinguished trained-model classification from required criteria explanations and flagged inconsistent climate-source, CRS-method and result-mockup wording.
- Updated project records without changing application behavior, criteria/model activation, thresholds or research labels. No acceptance or ML-performance result is claimed.

## 2026-11-04 - Legend toggle and trained-model recommendation readiness

- Added an accessible floating Legend toggle, enabled by default and independent of factor overlay visibility.
- Added Recommend Crops directly to the Selected Location card and renamed the profile button/third stage to recommendation language.
- Reused pinned profile/status requests with stale-response, duplicate-click, actual-city and failed-profile guards.
- Removed real draft-rule recommendations. Imported criteria are draft dataset references only; recommendations remain unavailable until validated trained inference is implemented. Missing shared factors still produce Insufficient Data for all three crops.
- Updated public explanatory text, API/import documentation and regression checks. Explicit mock fixtures remain isolated simulated examples.
- All 36 backend regressions and 21 frontend regressions pass; both JavaScript syntax checks and five-page/current-data smoke checks pass.
- Computer Use visual review stopped at browser URL verification; no live visual pass is claimed. See docs/TESTING.md for verification details.

## 2026-11-04 - Updated all-overlap raster data

- Activated supplied November 2 data as `environment-5ddea3ec11aacd9a`, preserving previous sources/releases and a pre-update database backup.
- Adapted the supplied manifest schema; verified all 81 checksums, all seven required factors, original boundary and alternative slope; independently checked positive-area native-grid coverage and genuine gaps.
- Restored two byte-identical checksum-listed GeoJSON names in the extracted copy; original ZIP and rasters unchanged.
- Read all 56 TIFFs and checked both 20-annual climate means; rebuilt seven display overlays and refreshed raw-cell/audit evidence, preserving legacy copies.
- Fresh databases now default to the updated manifest. Added start.ps1 and seven integration tests for startup, all overlays, real HTTP service, source values, edge membership, corruption rejection and old-release pinning.
- Clarified overlap/source-NoData counts and coverage semantics. Criteria remain draft/pending; no trained models or production activation.
- Validation: 36 backend / 17 frontend tests pass; dependency and syntax checks pass. See docs/TESTING.md for scope and remaining browser limits.

## 2026-11-02 ? Environmental layer loading fix

- Repaired stale absolute GIS paths after the project folder moved, verifying all 21 supplied hashes and retaining the active release.
- Trusted re-import can relocate identical assets; checksum/status/metadata disagreements roll back path updates.
- Failed layer requests replace the loading placeholder with an unavailable state and Retry; empty collections are explicit, requests time out after 15 seconds, and retries retain the pinned release.
- Added loading failure/recovery and relocation regression coverage. See docs/TESTING.md for results and limits.

UI follow-up: zoom in/out now sit above My Location in a shared responsive control stack.

## 0.3.0 — 2026-10-08

- Actual supplied 2001–2020 environmental kit inspected: all 21 hashes, one city / 26 barangays, seven native grids, NoData/ranges/coverage, source CSV categories and degree-slope alternative.
- SQLite replaces runtime JSON/configuration as the sole environmental registry; immutable candidates/history, trusted CLI imports and activation, separate app record tables.
- Server city/edge validation and raw native containing-cell extraction; decoded pH unchanged, primary slope percent, valid zero retained, gaps/unmapped categories explicit.
- Seven EPSG:3857 PNG derivatives with checksum/style caches; one initial rainfall overlay, factor switching, opacity, independent outlines/marker, actual legends and NoData transparency.
- Distinct real-data draft and simulated mock providers; unfinished rules configuration pending, missing shared factors insufficient for all crops; local cited draft import; no model activation.
- Read-only Environmental Data screen with safe provenance, previews, validation and release membership; current Home/Help/source text and API/design documents.
- Verified supplied pH reference plus actual zero/missing cells, derivative alignment/alpha/palettes, pinning and stale responses. Browser visual/mobile verification remains unavailable; see TESTING.md.

## 0.2.0 — 2026-10-08

- Smaller brand icon, persistent desktop icon-only sidebar toggle with accessible labels, and a shorter Location-Based Crop Recommendation header.
- Full-screen assessment map with floating Mati place search, name/postal-code cards, cancellation, and right-side environmental/crop panel; mobile uses a bottom sheet.
- Photon search proxy with bounded caching, single-process throttling, city-label filtering, safe error messages, and stale-response protection.
- Permission-triggered My Location with denial and late-callback handling.
- Seven-factor layer menu and verified tile/legend configuration support. Actual datasets remain unavailable; no fabricated overlays or terrain-basemap switching.
- Shared UI refresh, card/hover/entry animations, focus states, and reduced-motion support across pages.
- Documentation and regression checks updated; details in docs/TESTING.md. Scientific fixture versions and provider rules remain unchanged.

## 0.1.0 — 2026-10-08

- Initial local Flask prototype with supplied SELECROP logo, four-link desktop sidebar, and mobile drawer.
- Home, assessment stages, seven-factor profile, three crop cards/comparisons, draft criteria/sources, Help, and read-only admin preview.
- Isolated fictional fixture provider with explicit simulation labels, missing-data behavior, input validation, release pinning, and production configuration errors.
- Browser-tab selection retention, stale-request cancellation, and result invalidation on point/scenario changes.
- Project documentation; 10 backend and 5 synthetic-DOM frontend tests passed, both JavaScript syntax checks passed, and local home returned HTTP 200. Visual browser checks unavailable; details in docs/TESTING.md.
- Operational GIS, reviewed rules, ML, authenticated administration, database persistence, accounts, and exports remain deferred/blocked.
