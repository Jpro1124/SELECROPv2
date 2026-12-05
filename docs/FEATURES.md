# Feature register — app/design 0.3.0

## 2026-12-05 — Shared mobile Menu and page spacing

Home, Criteria & Sources, Help, and Assess a Location share a compact mobile Menu on the left. The reading pages keep the SELECROP brand on the right.

## 2026-12-05 — Assessment map space

Filter sits above Map layers in the upper-right area of the assessment map. Both buttons fit their labels. Menu uses the same white and green colors.

Menu sits to the left of the search bar and opens the navigation panel beneath it.

The assessment map shows search and Menu along its top edge. The selected-location card scales its text, actions, width and padding with the viewport and stays above the bottom controls on phones.

## 2026-12-05 — Compact selected-location card

The map’s selected-location card uses a compact layout on narrow or short screens and stays above the bottom map controls.

## 2026-12-05 — Floating assessment navigation

On /assess, the logo chip and Menu float above the map, with search below. The Menu opens the existing site links. The Legend button starts closed and opens its key on request.

## 2026-12-04 — Cacao farm homepage and assessment actions

Home uses the supplied cacao farm photo in a responsive WebP hero. View Land Conditions opens the selected point’s profile. The footer shows Recommend Crops for validated results, Compare Provisional Crops for the draft comparison, or a short availability message. Help uses the same labels.

## 2026-12-04 — Provisional crop comparison for the Render demo

The draft deployment loads a bundled Ube Random Forest so **Compare crops** can open the three crop checks from land conditions. The matching evaluation report and downloads are included. Cacao and Robusta coffee retain their model-unavailable status.

## 2026-12-04 — Current crop requirement tables

Criteria & Sources displays the six current requirement values for each crop, including ranges, units, and soil texture categories. The page identifies the source and shows that agricultural review is pending.

## 2026-12-04 — Public pages and assessment guidance

Home offers Start Assessment without an account and links each crop to its own requirements section. Assessment uses View land conditions and Compare crops across the public workflow. It displays missing values with a reason and keeps model availability and service errors separate. Criteria & Sources links directly to the active environmental datasets and includes technical metadata in a disclosure. Help opens with the assessment guide and keeps map tools and frequently asked questions in expandable sections.

## 2026-12-04 — Map control order and profile recommendations

Use my location sits below zoom. On phones, Map layers sits above Find areas by condition and Soil uses the same two-column factor layout as Climate and Terrain. Once land conditions load, the panel offers Recommend crops for available real results. The current bundle displays provisional results, with factor explanations, available model probabilities and a link to evaluation. Unavailable providers keep the pending message. Simulated comparisons remain available through the Demo area.

## 2026-12-04 — Land conditions first

The map fits the registered Mati boundary on load. Map tools and location permission have visible labels. The selected card shows the verified barangay, coverage and View land conditions, with coordinates and any supplied postal code under Location details. Outside points get a Back to Mati City action. Land conditions keep the three factor groups, readable values and Data source disclosures, with a bottom sheet on phones. Advanced filters contain custom ranges. The Demo area provides simulated comparisons, and Compare crops for real assessments requires explicit validated-model availability.

## 2026-12-03 - Model probability and visible evaluation reports

Provisional result cards now show model confidence in the predicted rule label and the probability of Meets All, explicitly uncalibrated and distinct from crop success/accuracy. Missing inputs/models have no percentage. Added Model evaluation & reports under Criteria & Sources and result links, with all five metric charts, all three fitted Ube confusion matrices, class availability and honest Cacao/Robusta N/A figures. Added verified CSV/JSON/PNG/HTML/ZIP downloads from a separate derived report folder. No retraining or source/model/label change occurred. See [calculations and files](MODEL_PROBABILITIES_AND_REPORTS.md).

## 2026-12-02 - Right-click coordinate copying

Right-clicking the Leaflet map opens a coordinate popup with separate latitude/longitude labels and a Copy coordinates button. Clicking copies a six-decimal latitude, longitude pair, with success feedback or selectable manual-copy text if clipboard access fails. This inspection action does not replace the selected assessment point, request environmental values or save a location. Existing search can accept the copied pair.

## 2026-12-02 - Current requirements on real profiles and a larger labeled CSV

Added explicitly provisional use of the supplied six-factor crop requirements against real native GIS values. Generated 12,178 points (one per clipped 250 m grid cell), labeled CSV/JSONL, factor checks and class counts. Buffered 5 km geographic partitions exclude 4,675 rows and retain zero shared core native cells. Compared all three algorithms for Ube and selected RF on validation balanced accuracy/F1 with a deterministic tie-break; Cacao/Robusta have honest not-evaluable entries due to class shortages. The local real-profile workflow now shows provisional checks and selected model output separately. Source assets, mocks, reviewed criteria and production gates remain separate. See [results/files](PROVISIONAL_MODELING_2026-12-02.md).

## 2026-12-01 - Mock profile recommendation round-trip fix

Mock assessments now resolve their fictional criteria version inside the mock provider, without looking it up in the real criteria registry. Browser requests can echo the profile's criteria/model/environment versions and receive simulated recommendations for either JSON or trained-synthetic mocks. Unknown mock criteria still require refresh; real criteria validation is unchanged. No criteria registration or retraining is needed.

## 2026-12-01 - Train/export synthetic demo classifiers

Added `python -m scripts.train_mock_models` to generate fictional rows, fit RF/SVM/Gradient Boosting per crop, compare validation/test scores and export three selected pipelines plus nine candidates. The completed local 1,500-row run is in `models/mock/generated/demo-v1/`. `MOCK_TRAINED_BUNDLE` optionally connects those files to explicit mock mode with integrity/schema/version checks, trained-but-synthetic metadata and missing-input suppression. Default JSON mocks, real extraction, scientific research gates and production blocking remain separate. See [commands](TRAIN_MOCK_MODELS.md).

## 2026-12-01 - Dedicated model folders

Model artifacts now live under top-level `models/mock/` and reserved `models/trained/`. Model loading/prediction code is separate in `selecrop/models/mock.py`; service orchestration and offline research keep their own locations. Imports, deployment inventory, tests and current model links follow the new paths. Mock artifact bytes/content versions and application behavior are unchanged. See [model folder guide](../models/README.md).

## 2026-12-01 - Temporary mock models connected to the app

Added `models/mock/crop_models.json` with three deterministic placeholders and a dedicated loader/predictor. The existing mock selection now shows Temporary mock model · Simulated and returns versioned simulated predictions. Missing shared values suppress predictions; artifact failures are configuration errors. Content hashes are pinned from profile to assessment. This is mock interface integration, not trained inference or application of unreviewed rules to real GIS values. Default real mode and production gates remain unchanged. See [artifact and usage](../models/mock/README.md).

## 2026-12-01 - Offline data modeling

Added the isolated `research.pipeline` prepare/label/train CLI. Real preparation generated 905 random grid samples, seven research-only aligned/clipped GIS derivatives, fixed geographic splits, a correlation heatmap and factor dendrogram. Recorded the user's crop ranges as a pending-review draft. Reviewed labeling and nine-candidate RF/SVM/Gradient Boosting comparison/export are implemented and tested with artificial fixtures; actual crop labels/training and web integration remain gated. The public six-factor scope and model-unavailable behavior remain unchanged. See [methods, outputs and blockers](DATA_MODELING.md).

## 2026-12-01 - Stack soil texture below pH

The selected-point Environmental Profile modal now stacks soil texture below soil pH in the Soil card at all screen widths.

## 2026-12-01 - Six environmental factors

The assessment now uses rainfall, temperature, elevation, slope, soil pH and soil texture. Removed soil drainage from profiles, completeness checks, crop comparisons, overlays, legends, filters, source tables and mock scenarios. New imports register only these six factors. Existing releases and draft criteria are restricted to the same scope at runtime. Any missing required factor still makes all three crops insufficient; complete real profiles still await a trained model.

The current six-factor scope supersedes factor counts and drainage references in the dated implementation history below.

## 2026-11-12 - OpenLandMap 0–30 cm texture activated

Replaced the active texture source through a new immutable complete collection, environment-2311a822f7761b7c. The supplied study-derived OpenLandMap v02 raster, twelve-class legend and native 0.002083333° grid replace HWSD D1 texture; the six other factors and boundary retain identical source hashes/metadata. Missing source cells stay null. Added a reproducible release-preparation command and eight actual-data regressions; existing filter tests resolve source-specific codes by label. Current/fresh-install defaults agree, older release pinning works, and UI source files remain unchanged. See TEXTURE_UPDATE_2026-11-12.md and texture_update_validation.json. No model or agricultural approval was added.


## 2026-11-12 - Package organization and reversible review folder

Separated Flask configuration, command registration, route blueprints, services, shared validation/errors, SQLite access and data import. Moved existing tests into backend/frontend folders and updated CI/active commands. Added recursive nested-Python deployment inventory and management-command regressions. Templates, CSS, JavaScript, icons, logo, public URL/method contracts and source GIS retain their existing bytes/behavior. New crop-requirements and research folders are documented scaffolding only. Added SYSTEM_OVERVIEW, SYSTEM_FLOW and FOLDER_GUIDE. Moved 92 local manuscript/outer-archive artifacts into review_trash with per-file hashes and restore guidance; no permanent deletion or scientific release activation. See TESTING.md for verification.


## 2026-11-04 - Visible header date and time

The header now shows the current Philippine date beside the ticking time, with the label Date & time. On phones the date and time stack compactly; both remain visible. The date changes automatically at Philippine midnight and catches up when the page becomes visible.

## 2026-11-04 - Coordinate selection in the main search bar

Removed Latitude, Longitude and Select coordinates from Filter search. The main search field now accepts place names or decimal coordinates in (latitude, longitude) order, for example (6.955, 126.216); plain latitude, longitude also works. Valid pairs select/center the point and use the existing pinned-release city check. Invalid/out-of-range pairs show a format error without replacing the selection. Coordinate queries bypass external place search, and older place requests cannot revive stale suggestions.

## 2026-11-04 - Multiple legend choices and custom ranges

Environmental filters now use dropdowns with checkboxes for multiple available legend ranges/categories, including multiple drainage and texture classes. Numeric filters also retain editable custom minimum/maximum fields without number spinners and an Add custom range action. Equal custom limits select a specific value; either limit may be left blank. Any value clears that factor; Clear resets all choices and extra rows.

Choices within a factor combine with OR, while different factors combine with AND. Legend dropdowns come from registered breaks/labels or observed category legend entries, excluding No Data. Their exact source precision is preserved. Custom limits remain inclusive; missing selected values remain excluded. Existing highlight cancellation, pinning and model separation remain in place.

## 2026-11-04 - Environmental Filter search

Renamed Selection tools to Filter search. Below Select coordinates, the panel now offers inclusive minimum/maximum fields for rainfall, temperature, elevation, slope and pH, plus registered texture and drainage category selectors. Blank controls are unrestricted; all selected conditions combine with AND. Highlight matches draws a pink layer inside the validated Mati boundary and adds a legend entry. Clear resets filters/highlights while preserving the selected point and regular factor overlay. Inputs use the current pinned release and source periods.

Filtering samples native containing cells at shared map-pixel centers without interpolation. Missing or unmapped selected values are excluded; zero remains valid. Highlights and pixel counts are visual samples, not farm boundaries, area estimates, suitability criteria, recommendations or training data. Real-data mode is required. Editing controls, clearing or switching data mode cancels pending work and rejects late responses/images. Empty results, invalid ranges, service errors, timeouts and image failures have explicit feedback.

## 2026-11-04 - Aligned environmental profile cards

Soil pH and Soil texture now share the first row of the Soil card, with drainage spanning the row below. All three desktop factor cards share equal height, with source disclosures aligned along their bottom edges. Values, units and missing reasons remain visible and wrap when needed.

## 2026-11-04 - Lower mobile/tablet selection card

Selected Location now sits nearer the map bottom at mobile/tablet widths instead of being lifted toward the middle. A reserved right-side lane keeps it beside the target/zoom controls, with the Legend toggle below it. Profile, recommendation and cancellation actions are preserved.

## 2026-11-04 - Compact profile and recommendation modals

Both dialogs now use a wider, denser desktop layout. Environmental Profile presents Climate, Terrain and Soil side by side, with all seven values, units and missing reasons retained. Crop Recommendations presents the three crops side by side. Smaller padding, shared status badges, shorter introductory copy and removal of repeated summary disclaimers reduce vertical height. Source/version disclosures remain available and closed initially. Small screens, enlarged text and expanded details can scroll rather than clip content.

## 2026-11-04 - Corner controls, separate dialogs and live clock

The white Legend button stays at the bottom left when opened or closed; its enabled-by-default content expands above it. Search/status messages constrain the legend height. The bottom real-overlay/model-pending notice is removed. An icon-only target and the zoom controls share the bottom-right corner. Narrow layouts reserve vertical space for the centered selected card.

The selected card opens an Environmental Profile dialog; its green Recommend Crops action opens a separate Crop Recommendations dialog without the previous numbered stage navigation. Profile extraction happens inside the recommendation workflow when needed, with one pinned environmental release. Closing a pending dialog cancels its request and rejects late responses. Retry actions, keyboard Escape, focus restoration, real missing-data reasons and the trained-model-unavailable state remain available.

My Location requests a fresh high-accuracy browser position. The card shows coordinates and reported GPS accuracy, then the verified local boundary/ barangay label from /api/location. If validation fails, coordinates remain the location label; no street address or postal code is invented. The header now displays a Philippine-time clock ticking every second. This clock does not claim the source rasters are live observations.

## 2026-11-04 - Compact centered Selected Location card

Selected Location is now a compact horizontal card centered along the bottom of the map, following the supplied Google Maps reference. It keeps the actual location name, nullable postal code, compact coordinates, profile action, Recommend Crops and cancellation. A standalone selection dock replaces the previous shared legend/card stack.

Search, notification and legend now occupy an independent left column. Search and notification take their natural height; the remaining space constrains the scrollable legend, so it cannot grow behind the notification. Selection clearance keeps the legend and location/zoom controls above the card. Existing legend toggling, point validation and recommendation-readiness behavior are retained.

## 2026-11-04 - Continuous-development deployment preparation

Prepared a free Render demo Blueprint, separate Gunicorn deployment requirements, Python 3.14.3 pin, Linux GitHub Actions checks, a read-only source/checksum/index preflight and an illustrated-by-steps development guide in DEVELOP_AND_DEPLOY.md. The planned workflow is local development -> development branch -> tested pull request to main -> Render deployment after checks pass.

Ignore rules exclude local generated files and unlisted archive/GeoJSON duplicates while preserving every active checksum-listed source file. A compact checkout preview retained all 81 checksums and about 20.8 MiB including source, documentation and tests. Publishing and provisioning have not occurred; the current staged selection still needs the user's first-commit cleanup. Model training/inference, approved criteria and durable hosted storage remain outside this preparation.

## 2026-11-04 - Manuscript requirement audit

The supplied 81-page manuscript has now been reviewed against the actual code and live registry. See [the detailed gap review](MANUSCRIPT_GAP_ANALYSIS.md) for printed-page references and evidence. The GIS foundation is implemented; reviewed operational matrices/crosswalks, research dataset generation, EDA, spatial partitions, RF/SVM/Gradient Boosting development per crop, selected-model inference, real criteria explanations, authenticated administration and manuscript-level evaluation/deployment remain incomplete.

The manuscript requires model-powered classification and separate direct criteria explanations. The latest model-pending state remains correct while references/models are unfinished, but criteria explanations must be implemented once reviewed matrices exist. Working tables in the manuscript are not agricultural approval. Public registration/history is not required. Ranking/scores in the mockup conflict with the main requirements and must not be treated as an approved feature.

## 2026-11-04 - Legend toggle and model recommendation workflow

The floating Legend button starts enabled on every page load and shows the active overlay legend. Hiding it leaves the overlay, opacity, outlines and point unchanged; the preference survives factor switches within the page. A shared floating stack keeps the legend above the Selected Location card. The card now has a separate Recommend Crops action, and the former View Crop Results profile button is also Recommend Crops.

The card action validates actual city membership, loads the environmental profile when needed, and opens recommendation availability directly. It reuses current results, pins the profile's environmental release/criteria reference, blocks duplicate clicks, and rejects stale responses after point/provider/scenario changes. Outside points and failed profiles cannot continue.

Real mode no longer recommends crops by applying draft criteria. Complete data shows Trained model unavailable; missing shared data still makes all three crops Insufficient Data. Imported criteria are draft references for future training-dataset generation and cannot enable recommendations. Dataset generation, model training and inference remain unimplemented. Mock fixtures remain explicitly simulated and isolated. This revision supersedes the earlier real draft-rule comparison behavior.

## 2026-11-04 - Updated raster release

The supplied November 2 all-overlap ZIP is integrated as `environment-5ddea3ec11aacd9a`. All seven factors use the supplied native analytical TIFFs; percent slope remains primary, degree slope remains an alternative. All 81 checksum entries pass after restoring two checksum-listed GeoJSON filenames from byte-identical `.geojson.json` copies. All 56 TIFFs reopen successfully. Forty annual climate rasters remain supporting evidence, and coverage-fraction rasters remain geometry helpers.

Fresh databases import the new manifest automatically; the existing local database was explicitly activated after validation and all seven display products were built. Historical releases and original rasters remain intact, with a pre-update database backup under `instance/`. New integration tests cover empty-database/cache startup, every overlay, actual HTTP service startup, native values, incomplete profiles, overlap-edge membership, corrupt-package rejection and historical release pinning. `start.ps1` prepares the environment and starts the local server from the project directory. Draft rules/model availability are unchanged.

## 2026-11-02 ? Environmental layer loading repair

Layer availability now ends in a populated list, an explicit empty-registry message, or an unavailable state with Retry. Metadata and boundary requests abort after 15 seconds. Retries retain an already selected environmental release. Trusted re-import repairs relocated asset paths only when existing checksums, status and metadata match the verified import.

UI follow-up: zoom controls now share the bottom-right stack above My Location, including desktop panel and mobile sheet positions.

Authority: supplied project brief, UI instructions and environmental integration request, 2026-10-08. The updated environmental kit is supplied; manuscript, operational crop rules and trained models are not.

| ID | Feature | Status | Acceptance / dependencies |
| --- | --- | --- | --- |
| UI-01 | Small unchanged logo, collapsible sidebar, compact header | Implemented | Desktop icon mode; mobile drawer; accessible labels/focus |
| UI-02 | Home, Criteria & Sources, Help | Implemented | Current real-data provenance and draft/model status |
| AS-01 | Full-map profile/results workspace | Implemented | Place/ZIP card, cancellation, right panel/mobile sheet, seven factors and three crops |
| MAP-01 | Mati place search | Implemented | Explicit Photon requests, nullable ZIP, cache/throttle; real boundary check remains authoritative |
| MAP-02 | My Location | Implemented | Permission only on click; denied/late callbacks preserve selection |
| MAP-03 | One environmental overlay, legend, opacity | Implemented | Seven registered factors, one initially active, no terrain-basemap selector |
| MAP-04 | Actual factor derivatives | Implemented | EPSG:3857 PNGs; continuous bilinear/nearest validity, categorical nearest; NoData grey, outside transparent |
| MAP-05 | Real city/barangay outline and marker controls | Implemented | Independent visibility; outlines/marker above data pane |
| GIS-01 | One city / 26 barangays | Implemented | Validity, names/codes/CSV agreement, exact city/union agreement, hashes |
| GIS-02 | Seven native containing-cell values | Implemented | Each source CRS; no interpolation/rescaling; valid zero, categorical decode and nullable gaps |
| DB-01 | SQLite active layer registry | Implemented | Manifest is import only; paths/metadata/checksums/releases/status; one active DB setting |
| DB-02 | App record tables | Implemented infrastructure | Accounts, criteria, saved assessments, models remain separate; no guest research persistence |
| AS-02 | Mock provider | Implemented | Explicit simulation, deterministic scenarios, no training use |
| AS-03 | Real profile and model readiness | Interim implemented | Actual raster values; recommendations wait for trained inference; draft references do not recommend. Reviewed criteria explanations remain outstanding. |
| SCI-01 | Reviewed crop matrices and label references | Incomplete | Manuscript working Tables 3-4 supplied; finalization, code import, expert review and crop-to-GIS mappings remain outstanding. |
| SCI-02 | Supplied categorical crosswalks | Integrated | CSV checksum/version/code decoding; these are source legends, not crop requirements |
| ML-01 | Evaluated crop models | Blocked | No labels/splits/training/metrics/model activation |
| ADM-01 | Read-only Environmental Data | Implemented | Safe source/unit/version/validation/preview/legend/release membership; local trusted CLI imports/activation |
| ADM-02 | Authenticated web administration | Deferred | No public mutations; roles/CSRF/upload workflow must precede web editing |
| ACC-01 | Optional accounts/history UI | Deferred | Schema present; public assessments remain anonymous |
| UI-03 | Page styling/animations/reduced motion | Implemented | Visual desktop/mobile review still requires connected browser |
| VER-01 | Pinned environmental/criteria versions | Implemented | Old releases retained; originals must stay immutable; pinned absent criteria supported |
| EXP-01 | Exports/printing | Deferred | Not requested in this milestone |

Implementation is separate from verification; see TESTING.md. Real GIS integration is not agricultural/model validation.
