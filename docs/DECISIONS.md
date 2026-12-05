# Decisions

## 2026-12-05 — Shared mobile Menu and page spacing

Use one stylesheet for Menu typography, colors and tap size. Keep focus within the open navigation by disabling the background and the mobile brand link while the Menu is open.

## 2026-12-05 — Use the assessment top row for search

Place Filter above Map layers and align both buttons to the right. Let each button size to its own content. Use the short Filter label on phones and keep the existing accessible name, Find areas by condition.

The follow-up places Menu to the left of search. The existing navigation and search controls retain their behavior.

Remove the floating brand chip from the assessment canvas and place search beside the Menu. Keep card font and button sizes fluid within readable and tappable bounds.

## 2026-12-05 — Size the selected-location card to the map

Use responsive CSS for the card’s footprint and bottom offset. Keep the full place text and the existing details disclosure.

## 2026-12-05 — Reuse navigation on the assessment map

The assessment opens the existing navigation as a floating panel on desktop and mobile. It reuses the same links and keyboard behavior. Menu state is independent of the legend and map tool state.

## 2026-12-04 — Label crop actions by result status

Use Recommend Crops for the validated response and Compare Provisional Crops for the existing provisional bundle. Keep the existing availability checks and demo path. The visible Map layers, Find areas by condition, and Use my location controls fit at the checked phone widths.

## 2026-12-04 — Pin the provisional Render bundle

Render draft mode verifies the deployment bundle on application startup and uses its hash on assessment requests. Bundle selection comes from repository configuration and can be reconstructed on a fresh instance. The deployment copy uses repository-relative paths in source metadata and preserves the fitted model and evaluation. Local selection continues through the existing CLI and registry.

## 2026-12-04 — Display the current draft values

The user requested public display of the current draft values. Criteria & Sources uses the active provisional criteria when available and the checked-in December 1 draft as a display-only reference otherwise. Agricultural review and inference activation continue to follow their existing gates.

## 2026-12-04 — Public criteria status and comparison copy

The crop requirements page shows adopted values once they are approved for public display. The active provisional requirements remain visible as provisional checks in the selected-point comparison. Home derives provisional readiness from the configured bundle. The hosted demo currently reports final models pending, and the local bundle supports provisional Ube inference. The manuscript lists soil drainage among seven factors and the active collection supplies six.

## 2026-12-04 — Restore available recommendations inside land conditions

The follow-up requests the recommendation action after opening land conditions. The real assessment now enables that action when the profile reports an available provisional or validated recommendation provider. Provisional recommendations use the API's recommendation list, with rule outcomes shown separately for all crops. The recommendation action stays within the profile and the earlier pending message applies when the provider is unavailable.

## 2026-12-04 — Show land conditions while recommendations are pending

The user requested a land-conditions-first assessment and reserved crop comparison for validated models. Treat the current provisional classifier as research evidence in Criteria & Sources. Keep comparison gated in the real assessment interface and show the requested pending message. The simulated comparison remains available in the labeled Demo area. Use the server's barangay and boundary results to drive the card and its outside-city recovery action.

## 2026-12-03 - Show honest confidence estimates and accessible metric evidence

The user requested percentages, calculations and generated evaluation images. Use actual selected-estimator probabilities, not invented confidence from accuracy or the count of passed factors. Label estimates uncalibrated and tied to provisional rule labels, not cultivation success. Do not silently enable SVM probability calibration or retrain with test data. Preserve missing-input/null/model-absence semantics and compute RF values using its fitted pipeline.

Provide five separate metric PNGs, three actual Ube model confusion figures and a downloadable report; show N/A explanations for unsupported Cacao/Robusta comparisons. Keep derived report files separate from immutable model/research artifacts and bind them to source hashes. No production/scientific approval or new model release is implied. Official scikit-learn 1.8 probability/metric documentation informed the explanation; see MODEL_PROBABILITIES_AND_REPORTS.md.

## 2026-12-02 - Copy coordinates without changing the assessment

The user requested right-click coordinates and click-to-copy. Use a small Leaflet popup on the clicked map position, with explicit latitude and longitude labels, and copy latitude first to match the existing search input. Do not reinterpret a right-click as a new selected point or infer city membership/address/ZIP. Copy only on the user's button click, keep coordinates local, preserve the existing workflow and give accurate clipboard success/failure feedback.

## 2026-12-02 - Honor the requested real-data use without claiming validated criteria

The user explicitly requested using the current crop requirements for real profiles/models, more Mati samples, CSV labels and spatial algorithm comparison. This authorizes a clearly named provisional path; it does not authorize inventing expert review. Preserve six supplied required rules and all numeric endpoints, keep Heavy clay literal without a fabricated crosswalk and exclude ancillary drainage from labels/model features. Leave the strict reviewed workflow intact.

Use 250 m sampling cells with fixed 5 km geographic blocks, per-side 1 km buffers and label-independent native-cell purging. Preserve excluded rows in the CSV with reasons. Select on validation balanced accuracy/F1 before test scoring; never change splits/thresholds to manufacture both classes. Ube is evaluable; Cacao has three positives only in validation and Robusta has none. Therefore select only the Ube RF and report the other models unavailable. Enable provisional checks/available predictions locally after backing up SQLite; production remains blocked. These findings supersede earlier blanket draft-only limitations for this explicitly provisional branch.

## 2026-12-01 - Fix fictional criteria being queried as a real version

The browser correctly resends fictional-fixture-003 from the mock profile, but assessment coordination previously looked it up in SQLite before selecting the mock branch, causing a false refresh_required error. Move real criteria resolution below the mock return and validate explicit fictional versions in MockProvider. Preserve rejection of stale real criteria and stale mock criteria separately. Extend tests with the complete browser request payload; do not register fictional criteria, retrain models or suppress all version validation.

## 2026-12-01 - Generate trained mock files without fabricating a research model

The user requested how to train/generate mock model files. Provide a working command and actually fit demo estimators using independent synthetic examples and explicitly arbitrary fictional rules. Do not bypass agricultural review or relabel the Mati dataset to manufacture study models. Compare the three requested algorithms per crop with fixed synthetic partitions, train-only preprocessing and validation selection. Export selected pipelines and provenance under the mock folder. Offer opt-in local mock loading while keeping ordinary defaults, real-data inference and production gates. Generated binary files stay local/ignored; no model activation/publishing is performed.

## 2026-12-01 - Separate model folders and files

The user requested dedicated model organization. Move the mock artifact/README from the application package into `models/mock/` and its loader from services into `selecrop/models/mock.py`. Reserve `models/trained/` for future validated artifacts without fabricating a trained model or moving sealed research outputs. Preserve the JSON bytes and resulting mock identity; update all current paths/imports and deployment requirements without altering inference behavior or release activation.

## 2026-12-01 - Supply a temporary mock model now

The user clarified that the app should use a mock model before final trained models exist. Provide a versioned JSON artifact and inference adapter using the existing fictional scenarios. Identify it as deterministic, simulated and not trained; do not invent trained RF/SVM/GB parameters, metrics, probabilities or reviewed thresholds. Keep it in explicit mock mode with real data as the default. Expose available mock metadata separately from final model readiness. Pin content hashes across requests, reject incompatible/missing artifacts and include the file in deployment requirements. Learned-model integration still awaits reviewed labels/evaluation.

## 2026-12-01 - Proceed with research preparation while review is pending

Transcribe supplied requirements without implying agricultural approval. Keep all roles pending, propose the six core factors as required, and leave drainage rules/roles and Heavy clay mapping unresolved. Preserve Robusta ≤20.5°C exactly; observed sampled temperatures (23.57–28.01°C) cannot satisfy it. Actual labels and training require documented review and viable binary classes in all partitions. Code checks review metadata but cannot authenticate qualifications.

Use configurable initial 1 km cells / 5 km blocks / seed 42; retain the same geographic split across algorithms. Do not change thresholds or reshuffle blocks to obtain favorable class balance. Record shared coarse cells and the absence of an exclusion buffer before any generalization claim. Prioritize validation balanced accuracy then F1, lock selection before test scoring, and export research-only pipelines. Preserve six operational factors and isolate the manuscript's seventh research drainage factor. Public integration awaits actual validated artifacts. See [workflow](DATA_MODELING.md).

## 2026-12-01 - Stack soil texture below pH

Follow the requested vertical soil layout using the existing factor-key CSS selectors. The Soil grid uses one column and explicitly places texture below pH, including at mobile breakpoints.

## 2026-12-01 - Remove soil drainage from assessment scope

The user removed soil drainage from the environmental factors, superseding the former seven-factor requirement. A shared six-factor allowlist restricts registry layer reads and draft criteria reads, including existing pinned releases; retired overlays return unknown_layer and filters/criteria imports reject the retired key. Imports select the required six layers from supplied packages without changing original manifests, rasters or checksums. Historical database rows remain intact. Mock fixture versions advance to 002, use texture for the default missing scenario and use a fictional texture mismatch to retain the demonstrated result states. Source records and dated evidence below describe their original scope.

The current six-factor scope supersedes factor counts and drainage references in the dated implementation history below.

## 2026-11-12 - Activate supplied texture through a new complete release

The user requested applying the incoming texture update. Inspect and reproduce the supplied study-derived 0–30 cm product, keep the original ZIP/package unchanged, prepare a self-contained collection containing the six inherited factors/boundary and the new texture with its own code/depth metadata, validate as a candidate, back up SQLite, build displays and explicitly activate. Never overwrite an active TIFF or silently reinterpret old codes. Preserve old registry rows/source paths and previous audit/reference evidence. Include supplied fraction inputs/QA/methods as support, not extra predictors. Record source gaps, derivation assumptions and lack of field/agricultural validation. Production/model availability remains blocked. No source staging, commit, publication or unrelated old_rasters changes are part of the operation.


## 2026-11-12 - Organize source without migrating scientific data or live state

Use focused packages rather than one large factory and flat module collection. Keep existing service method contracts, public URLs, entry points, error/result semantics, release pinning and explicit production blocking. Preserve GIS files, package structure, historical paths and the live database; no schema migration or release activation is needed. Keep current static assets at their existing paths to preserve presentation. Introduce research/criteria directories with honest README status only. Separate test types while preserving recursive discovery. Retain original historical documentation. Quarantine only named non-runtime local artifacts with checksum inventory; retain the original outer archive as a backup candidate and never equate folder placement with criterion/model approval. No staging, commit, push, merge or publication is part of this change.


## 2026-11-04 - Display the calendar date alongside time

Add a visible Philippine calendar date to the existing clock rather than leave it only in the tooltip. Recompute from the same Date each tick so date/time remain consistent across midnight. Retain a text fallback for cached templates without the new child spans. This is a header presentation change and does not imply live environmental data.

## 2026-11-04 - Local coordinate parsing before place search

The user's explicit request supersedes the separate coordinate-entry form. Parse decimal coordinate pairs locally before calling /api/places. Preserve latitude-first order; reject invalid/range-swapped input rather than guess. Coordinate selection goes through selectPoint so stale profile/results/location requests are cancelled and the pinned real boundary check still determines city membership. Do not infer a postal code or address from coordinates, or forward valid/recognized malformed pairs to Photon. Keep place-name search unchanged.

## 2026-11-04 - Preserve custom filtering alongside legend choices

The user's clarification requires both multiple preset choices and custom numeric input. Use checkbox dropdowns for legend classes and editable custom ranges, without replacing precise input with presets alone. Combine all choices within one factor by union (OR), then intersect factors (AND); never collapse disjoint ranges into an envelope that includes unwanted gaps.

Numeric legend bins use exact registered display_breaks. Match the renderer's boundary convention: lower-inclusive/upper-exclusive, with the final upper bound included. Custom limits remain inclusive. Category dropdowns expose only observed registered legend codes, excluding No Data; the existing API still accepts any registered category code. Retain the original single min/max API for compatibility and add validated bins/ranges lists. No crop criteria, source data, model or release is changed.

## 2026-11-04 - Environmental filtering is separate from crop recommendation

Use user-entered environmental limits, never draft crop criteria, to search the real registered rasters. Numeric bounds are inclusive and optional; category codes are validated against the registered mappings, not treated as ordered numbers. Combine selected conditions with AND. Exclude missing/unmapped values only for selected factors. Require an explicit pinned release and reject invalid, unavailable or changed assets without fallback.

Different native grids/CRSs prevent a literal shared native-cell intersection. Sample native containing-cell values at the existing 654x2048 EPSG:3857 map grid centers using chunked coordinate transforms, retaining original values and validity masks without interpolation or imputation. Clip map-pixel centers to the validated city geometry. Return an ephemeral PNG and engineering pixel counts with method/versions; do not claim precise polygons/hectares or produce criteria, training rows or model predictions. Serialize computation within a process to bound memory; no unbounded filter cache or guest persistence is added.

Use a separate noninteractive highlight pane and independent request epoch/controller so filter changes, Clear and mode changes cannot revive stale responses or images. Regular factor/point workflows remain independent. Leaflet's official ImageOverlay reference informed overlay load/error handling: https://leafletjs.com/reference.html#imageoverlay . Rasterio's official sampling/resampling documentation was consulted; the implementation uses explicit native-cell sampling rather than interpolated display values: https://rasterio.readthedocs.io/en/stable/topics/resampling.html .

## 2026-11-04 - Equal profile card heights without clipping

Reposition soil fields rather than impose a fixed card height. Place texture beside pH by factor key, keep drainage below, and stretch the desktop grid cards equally. Preserve all values, category codes, units, missing reasons and source details. Existing rendering/interaction checks are sufficient for this reversible presentation change; no markup-mirroring tests are added.

## 2026-11-04 - Reserve horizontal room for mobile map controls

The supplied screenshot shows that lifting the card above the full right control stack places it too close to the map center. Lower the card and reserve horizontal room beside those controls. Keep a small vertical gap above the stationary Legend button. Implement this as responsive CSS without changing selection, validation, requests or modal behavior.

## 2026-11-04 - Fit primary modal content without clipping

Use horizontal groups and tighter spacing to satisfy the request for compact dialogs. Avoid forcing overflow hidden, truncating missing-data explanations or shrinking text dynamically. Keep source/version details expandable and preserve scrolling when the viewport or expanded content requires it. Remove duplicate global recommendation wording while retaining the visible model/simulation warning and each crop explanation. This is a presentation change with existing interaction regression checks, public-page smoke checks and desktop visual review; no new markup-mirroring test or GIS recomputation is needed.

## 2026-11-04 - Direct dialogs, verified GPS label and clock semantics

The user's explicit request for separate profile/recommendation modals supersedes the project instruction describing a right-side data panel. Remove stage navigation entirely. Direct recommendation may load the profile first, but must never switch the visible recommendation dialog to the profile dialog. Keep the release pinned and cancel/reject stale work on close, point or provider changes.

Use the browser position and its reported accuracy. Resolve its name using existing validated local barangay geometry; do not send GPS coordinates to an external reverse-geocoder or fabricate a street/ZIP. Geolocation accuracy is device-dependent, so the interface reports it rather than promising exact positioning.

Interpret the requested real-time live counter as the actual Philippine-time clock, as stated in the implementation update. Keep raster source periods and model-pending explanations where the data/results are presented. No live-weather feed or trained-model capability is implied.

## 2026-11-04 - Independent floating card and constrained legend

The user's Google Maps reference supersedes the earlier lower-left shared legend/card stack. Put the compact selected-location card in its own bottom-center dock. Keep notifications after search in natural layout flow and constrain the legend to the remaining left-column height, rather than positioning it above a taller card with an absolute offset. Reserve selection clearance for the legend and location controls so the card cannot cover them.

Use existing SVG icons and design tokens; no fictitious mini-map, postal code or new imagery is introduced. Compact coordinate text retains an explicit accessible latitude/longitude label. Existing profile/recommend/cancel IDs and event handlers are preserved. The work is a reversible layout change: verify with existing interaction regressions, actual template/static responses and Chrome inspection rather than adding markup-only tests or repeating unrelated backend GIS checks.

## 2026-11-04 - Prepare GitHub/Render updates without publishing

Use main for the tested hosted demo and development for ongoing local work. A GitHub Actions workflow runs the actual updated-release integration suite and frontend checks on Linux; Render is configured to deploy main after checks pass. The Blueprint explicitly chooses Free, Singapore, Python 3.14.3 and ASSESSMENT_MODE=draft. Gunicorn belongs to requirements-render.txt so Windows development keeps its existing launcher. One worker retains in-process search throttling and avoids duplicating GIS memory; the timeout is not a benchmark claim.

Do not include workstation SQLite files or the Windows virtual environment in source deployment. Preserve the complete checksum-listed release, including supporting annuals, coverage, vectors and cited documentation. Ignore only unlisted duplicates plus local research/generated material. Existing staged files are left in the user's index; .gitignore does not unstage them. The read-only --check-index preflight blocks missing required files and ignored files that remain staged/tracked.

Environmental auto-import and the new preflight share one default manifest constant. Source code deployment does not synchronize runtime SQLite edits, approve criteria or activate models. New persistent deployments will require an explicit import/activation/migration plan. No commit, branch, push, merge, account connection or public deployment was performed. Optional historical-kit tests skip in a compact checkout where their original binary inputs are deliberately absent; current-release integration checks remain mandatory.

## 2026-11-04 - Manuscript audit and unresolved method alignment

Reviewed the supplied manuscript and its image-based flowcharts/mockups/appendix. Preserve the user's trained-model recommendation direction. The manuscript also explicitly retains direct criteria checks for factor explanations, in addition to using reviewed criteria for dataset labels. The current real-mode comparison removal is an interim implementation gap; do not re-enable draft-rule recommendations. Define the model/criteria disagreement policy before final inference activation rather than inventing one.

Resolve inconsistent climate-source wording (CliMapv2.0 in Table 2 versus WorldClim in its paragraph), common-CRS wording versus actual native-grid point extraction, and the ranking/score mockup versus the unranked main specification. Working matrices require expert review and explicit endpoint/categorical decisions before labels are generated. No criteria, dataset or model was imported or activated in this read-only audit. See MANUSCRIPT_GAP_ANALYSIS.md for evidence and dependencies.

## 2026-11-04 - User-confirmed trained-model recommendation method

The user clarified that recommendations must come from a trained model; crop criteria are still being processed as references for generating a future training dataset. This explicitly supersedes the earlier public real-data draft-rule recommendation path. The API no longer evaluates imported criteria against guest profiles or derives recommended crop IDs from matches. Its legacy draft provider identifier and pinned criteria-version fields remain compatible, but criteria now carry draft_dataset_reference semantics only.

No trained model, training dataset, labels, architecture, probabilities, rankings, metrics or activation is invented. Real responses report model_configuration_pending and recommendation.method=trained_model, available=false; complete crop criteria_status remains null. Missing shared factors preserve insufficient_data for all crops. Configuration readiness is separate from those public states. The draft expression helper is used solely to validate imports. Explicit mock fixtures remain isolated simulation and must not become research records.

Keep the newly requested Recommend Crops button actionable so it can explain actual model readiness while the researcher prepares criteria; it must not manufacture recommendations. The direct card shortcut runs the existing profile/status sequence, with the same city validation, release pinning, cancellation and stale-response guards. The floating legend toggle starts enabled and is independent of overlay selection. No new account, training, publishing or deployment workflow is added.

## 2026-11-04 - Versioned updated raster integration

Use the supplied `Mati_Updated_Rasters_All_Overlapping_Cells_2026-11-02` package as the fresh-database default and explicitly activate it in the current SQLite registry. Preserve the old source tree, manifest, release and pre-update database backup. Never update the live registry merely because manifest JSON changes. Pin all existing workflows as before.

Adapt the new supplied `layers` schema in memory; do not rewrite its manifest or analytical pixels. Require all package checksum entries, the seven factors, boundary and alternative slope to pass before registering this updated release. The outer ZIP renamed two GeoJSONs with an extra `.json`; restore canonical copies only after byte hashes match the original manifest. Both renamed files and the input ZIP remain intact.

Validate positive-area masks independently using actual cell/polygon intersections in each native CRS. Require identical positive-area masks, matching supplied cell counts, native metadata, ranges and original source gaps. Companion fractions agree within an absolute 0.0001 cell fraction (0.01% of a cell); the observed terrain discrepancy is at most 0.0000532. This numerical geometry tolerance does not alter any analytical value or decide crop suitability. Clip intersections by tiles to avoid repeating the full 63,573-vertex coastline for every fringe cell; a fresh validation took approximately eight seconds locally.

Retain percent slope as the seventh-factor system's only slope unit. Preserve genuine NoData, use pH already decoded, and keep the supplied 2001?2020 climate period. All-overlap masks improve edge availability without imputing source gaps or expanding the study area. No agricultural approval, threshold, model or metric is introduced.

## 2026-11-02 ? Verified relocation and honest layer errors

The local SQLite registry retained absolute paths from the former project folder, causing boundary integrity verification and `/api/layers` to return 503. Preserve the environmental release identity when trusted re-import finds identical checksums, validation status and metadata; update only asset locations in the import transaction. Any disagreement rolls back the transaction. Do not silently search for replacement GIS files during public requests. Layer service failures must replace the loading placeholder and offer Retry; bound metadata/boundary requests to 15 seconds and pin retries to the existing release.

UI follow-up (2026-10-08): the user requested zoom above My Location. Move the existing Leaflet control into the shared location-control stack and preserve its native zoom behavior.

## 2026-10-08 — App/design 0.3.0 environmental integration

- **User-authorized milestone:** actual boundaries/rasters, database registry, real extraction, environmental display, draft/mock providers and safe management supersede earlier default-simulation/missing-asset decisions. Original files remain intact; no deployment/delegation.
- **Storage:** SQLite is the sole runtime registry. Seed JSON is import-only; sources remain GeoPackage/GeoTIFF, with separate account/criteria/history/model tables. Imports create immutable metadata identities and candidates; local trusted CLI manages activation. Public web management is read-only until authenticated administration exists.
- **Sampling:** server validates WGS84 named coordinates, longitude/x-first transformations, city covers including exact edges, lowest-code shared barangay tie. Read raw native containing cell; no rescaling, interpolation, imputation or PNG sampling. Verify registered hashes and retain zero values.
- **Display:** simplest city-scale derivative is a 2048-high EPSG:3857 RGBA PNG with inverse-projected bounds for Leaflet imageOverlay. Continuous bilinear plus nearest validity mask, categorical nearest; five equal-width valid-value display bins, source CSV present categories. Inside NoData grey; outside transparent. Single factor overlay with opacity; outline/marker panes above it. Display ranges do not establish crop suitability.
- **Practice:** default actual environmental profile / draft comparison; explicit mock simulation remains isolated. Unfinished operational rules produce null decision + configuration pending, not missing environmental data. Any missing shared factor makes all crops insufficient. No rankings, scores, fake metrics or model predictions.
- **Pinning:** retain metadata/boundary/image/extraction/assessment environmental release and criteria version (including explicit absence). Old records remain addressable while their originals remain immutable/available; metadata is not a backup.
- **Research assumption:** preserve separate rule/model evidence and flag future disagreement for administrator review, pending final method confirmation. No model disagreement processing is active.
- **Evidence limits:** raw-file/rasterio reference and numeric reprojection/palette checks, not QGIS or agricultural validation. Browser inventory is empty; visual desktop/mobile and live CDN/map behavior remain unverified.
- **Technical references:** [Rasterio reprojection](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [resampling](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [PyProj Transformer](https://pyproj4.github.io/pyproj/stable/api/transformer.html), [Shapely transform](https://shapely.readthedocs.io/en/latest/reference/shapely.transform.html), [covers](https://shapely.readthedocs.io/en/stable/reference/shapely.covers.html), and [OGC GeoPackage](https://www.geopackage.org/spec/).

## 2026-10-08 — App/design 0.2.0 map revision

- **Approved user decisions:** small logo icon; top-right desktop icon-only sidebar toggle; shorter header named Location-Based Crop Recommendation; full-map assessment with floating Mati place search, cancellable place/ZIP card, right-side data panel, My Location, and seven factor layer switches; refreshed pages with animations.
- **Scope extension:** these explicit instructions supersede the brief's earlier approximately two-thirds map / one-third selection layout and enable the previously optional search/geolocation/layer controls. The map now stays behind profile/results; mobile uses a bottom sheet.
- **Implementation choice:** use Photon for low-volume explicit-submit place search, checked against its official API/project policy. Cache in memory and limit uncached requests to one per second. Filter by city/country metadata, preserve missing ZIP codes, and keep city membership unverified. Search is not authoritative boundary validation.
- **Implementation choice:** request geolocation only on click, retain selection on denial, reject late callbacks after newer selections, and do not reverse-geocode or send user coordinates to the search provider.
- **Implementation choice:** retain a trusted tile/legend registry for all seven factors. Disable unavailable layers; never present fictitious environmental coverage. Elevation/slope are factor datasets, not a terrain-basemap selector.
- **Versions:** app/design 0.2.0; API schema 1.0 and scientific fixture identifiers remain unchanged. Search/layer endpoints are additive. Multi-process deployments need shared throttling or a dedicated provider; current use is local.
- **Outstanding verification:** no connected browser is available; real visual/mobile/CDN/map behavior remains unverified. Scientific dependencies from the initial prototype remain blocked.

## 2026-10-08 — Initial local prototype

- **Approved user decision:** use `selecrop_logo-removebg-preview.png` unchanged and sidebar navigation.
- **Implementation choice:** start app/design 0.1.0 because the workspace held only the logo, without existing code or Git metadata. Use the brief's Flask default. Work stays local; no publication, commit, or deployment.
- **Implementation choice:** standalone exact-equality fictional fixtures demonstrate the three allowed statuses. Operational criteria remain null/draft, avoiding inferred agronomic thresholds.
- **Implementation choice:** allow prototype point exploration while reporting city membership unverified. Do not invent geometry or label a selected point inside Mati. Outside-city scenario is an explicitly simulated error. Production is disabled.
- **Implementation choice:** retain coordinates/scenario in browser session storage only; reload profiles after leaving the workspace. No guest research persistence, database, or accounts is needed in this milestone.
- **Deferred scope:** GIS/ML dependencies, SQLite, authentication, CSRF-protected admin changes, uploads, operational releases, optional accounts/exports. Add infrastructure only when the respective functional milestone is requested.
- **Unresolved research decisions:** adopted crop rules/operators; categorical crosswalks; slope units; actual raster periods/resolution/CRS/depth/scaling; geometry/edge policy; reference sampling/spatial split; model selection and evaluation.
- **Proposed, not manuscript-mandated:** future rule/model disagreement policy should retain both results, explain reviewed rule outcomes publicly, and record disagreement for administrator review. Requires researcher confirmation before production activation.
