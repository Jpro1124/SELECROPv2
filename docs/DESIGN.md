# Design system 0.3.0

## 2026-12-05 — Shared mobile Menu and page spacing

The shared mobile Menu uses a 13 px label, a 44 px tap target, and the assessment palette. Phone layouts use tighter side spacing and card padding.

## 2026-12-05 — Fluid sizing for the selection card

The upper-right controls use separate rounded buttons sized to their labels, with a gap between them and the same safe-area-aware inset as Menu. At phone widths the compact Filter label leaves room for search.

The assessment aligns Menu, the search bar, and their panels using the shared menu width and gap.

The card uses bounded viewport-relative sizes for its footprint, text, padding and controls. The search bar uses the space to the left of Menu, and the assessment navigation panel retains the brand.

## 2026-12-05 — Bottom-anchored selection card

The compact card keeps its summary and primary action side by side. A safe-area-aware offset clears the Legend and location buttons, and expanded details can scroll within the card.

## 2026-12-05 — Floating map controls

The assessment reserves a safe-area-aware top row for the logo chip and Menu. Search sits below, with the tool buttons stacked beneath search on phones. The narrow-screen legend key scrolls within the available space.

## 2026-12-04 — Responsive photo and crop tables

The homepage pairs warm off-white copy with the cacao photo on desktop and stacks them on phones. The photo frame keeps both foreground pods visible. At narrow widths the profile footer stacks its message and action, and the crop tables use compact column widths and padding.

## 2026-12-04 — Shared comparison workflow on Render

The assessment uses the existing API availability field for the Compare crops action on both hosts. The deployed report links and comparison requests use the bundle ID from the assessment profile.

## 2026-12-04 — Readable crop requirements

Each existing crop anchor leads to a table with one row per factor. Range formatting preserves inclusive and exclusive bounds, and the shared draft badge and source accompany the three tables.

## 2026-12-04 — Shared public layouts and copy

Home uses one headline and one primary action, followed by crop cards and a short walkthrough. The mobile Menu shows its open state and supports Escape and keyboard focus return. Public source cards wrap to fit the viewport. Criteria sections and data sources use named anchors, and the assessment profile keeps the comparison action in the footer of the mobile sheet.

## 2026-12-04 — Consistent phone controls and a visible profile action

Follow markup order for zoom and GPS. Stack the two upper tools in one right-aligned mobile column and position their panels below the stack. Reset Soil’s desktop row positions at the phone breakpoint so all three groups share the same grid. Keep the profile action in a fixed footer within the dialog and scroll the profile content above it. Recommendation requests use the release and model identifiers from the loaded profile. Provisional and validated responses have distinct labels.

## 2026-12-04 — Assessment card and land conditions panel

Give the card one primary action, keep location metadata in a native disclosure, and use a distinct outline for the city above the factor overlays. Back to Mati City clears the outside selection and fits the registered city bounds. On phones the land conditions dialog opens from the bottom and respects reduced motion. Display formats are applied after extraction so numeric rounding affects only the screen. Factor disclosures retain source, available period, resolution and version.

Use the profile response to gate comparison. Real comparisons require available validated results and use plain statuses with See why details. Simulated comparisons require the explicit demo mode or legacy prototype mode. The results view lists all matching crops and retains the release and model pins for comparison requests.

## 2026-12-03 - Separate point probability from held-out evaluation

Read `predict_proba` only after a complete required feature vector, use `classes_` to map probabilities and validate finite [0,1] values/sum. Expose class probabilities and predicted-class probability with calibration=false. Keep rule status/recommendation guards unchanged and retain null for missing/unsupported probabilities.

Generate derived figures/reports from hash-verified sealed evaluation data without editing a research run or bundle. Validate metric arithmetic against confusion counts. Bind report identity to the current bundle/research manifest and serve only listed, integrity-checked files. Add a report page linked from the existing Criteria navigation, preserving its four sidebar items. Chart/table percentages are display conversions of raw fractions; unavailable crops get explicit status figures, not fabricated performance charts. Scientific plots use Matplotlib; app page uses existing tokens and responsive grids.

## 2026-12-02 - Map coordinate popup

Use a Leaflet contextmenu popup with DOM text nodes, a native button and a polite status announcement. Normalize wrapped-world longitude while preserving signs/zero, and present six-decimal latitude, longitude order consistently with coordinate search. Keep this local inspection separate from selectPoint and assessment state. Stop popup click propagation, use the Clipboard API on the explicit user click, fall back to temporary textarea selection-copy with cleanup/focus restoration and report failure without claiming success. Each popup owns its feedback so an old clipboard promise cannot overwrite a newer popup. Reuse the existing map/design tokens.

## 2026-12-02 - Provisional real-data criteria/model branch

Keep reviewed import/training gates unchanged and add an explicit provisional adapter for the user's supplied requirements. Content-address the criteria source and bundle, preserve thresholds and use literal texture labels without invented mappings. Generate independent offline grid points, apply label-independent geographic buffers/native-cell purging and fit only crops with both classes in all retained partitions. Report unsupported crops without metrics or placeholder classifiers.

SQLite's separate provisional selection setting pins a trusted local bundle path/hash after a backup; it does not set agricultural approval or production readiness. Real draft-mode requests validate source/feature/dependency/model compatibility and pin environment, criteria and bundle versions. Direct rules determine criteria_status; selected classifier predictions are separate. Recommendations require both to pass. Missing required values bypass inference. The frontend renders real provisional states with an unvalidated warning, while mock rendering/persistence protections stay independent. See PROVISIONAL_MODELING_2026-12-02.md.

## 2026-12-01 - Keep mock criteria lookup isolated

Branch on the validated provider before resolving registry criteria. The mock branch retains real environmental-release and city validation but delegates fictional criteria pinning to MockProvider.CRITERIA_VERSION. Only the real branch resolves crop-criteria registry IDs or pins their absence. The browser continues echoing both model and criteria versions; no fictional row is inserted to satisfy a real registry lookup.

## 2026-12-01 - Synthetic trained mock adapter

Keep demo training in `scripts/train_mock_models.py`, outside the reviewed research pipeline. It accepts only generated-row count/seed/output, never a GIS/dataset input. Save pipelines, fictional rules, generated rows, evaluation and a hash-covered manifest together beneath `models/mock/generated/`. The optional `MOCK_TRAINED_BUNDLE` config flows through mock-only provider wiring; real/production paths never instantiate `TrainedMockCropModels`. The adapter validates paths/scope/schema/units/dependencies/hashes before trusted local joblib loading and pins the bundle content version. Missing values skip estimator calls; separate direct reference checks explain fictional labels without claiming model attribution. UI warnings distinguish trained synthetic demos from unfitted JSON placeholders.

## 2026-12-01 - Separate model assets and adapters

Use `models/` for model artifacts and `selecrop/models/` for loading/prediction adapters. `models/mock/crop_models.json` is resolved relative to the adapter's project root, independent of working directory. `models/trained/` currently contains guidance only. Keep HTTP/provider coordination in services and model development in `research/pipeline/`; sealed research outputs remain in their existing runs. Folder placement does not activate inference.

## 2026-12-01 - Mock model inference boundary

`MockProvider` passes fictional factors to `MockCropModels`; the JSON artifact contains per-crop expected vectors and declared units. The loader validates an explicitly simulated/untrained schema and exposes content-addressed versions. The frontend pins `versions.mock_model` as `mock_model_version`, shows simulated predictions/versions and clears them on mode/point/scenario changes. Real extraction and production never load the artifact. Deployment inventory includes it without adding it to GIS manifests, the SQLite model registry or research inputs.

## 2026-12-01 - Research data flow

Offline research reads a pinned validated registry release without writes, retaining native extraction, units, categorical legends, null reasons and source-cell provenance. Manuscript drainage is a separate research factor; no public seventh overlay is restored. Common EPSG:32652 / 250 m derivatives are convenience products; source grids supply authoritative rows. Seeded one-point-per-clipped-cell sampling precedes whole-block splits and any labels. Each later stage verifies parent artifact hashes and writes a new run. Reviewed labels preserve missing-data precedence; fitted preprocessing stays inside each classifier pipeline. Research outputs never activate public inference. See [DATA_MODELING](DATA_MODELING.md).

## 2026-12-01 - Stack soil texture below pH

Use a single column for the modal Soil card, with pH in row one and texture in row two. This replaces the earlier side-by-side soil layout and keeps texture labels free to wrap.

## 2026-12-01 - Six-factor profiles and map controls

Use Climate (rainfall, temperature), Terrain (elevation, slope) and Soil (pH, texture), with two factors in each group. The Soil card has pH beside texture, with no extra row. Compute the completeness denominator from the returned factor collection. Map layers, filters and provenance show the six operational factors. Retain the existing tokens, responsive layout, logo, release pinning and stale-request guards.

The current six-factor scope supersedes factor counts and drainage references in the dated implementation history below.

## 2026-11-12 - Source-specific texture metadata and immutable replacement

The active texture comes from the new supplied OpenLandMap-derived 0–30 cm class grid. Register its own code dictionary, depth, provenance and matching coverage grid; never reuse HWSD codes or advertise the derived estimate as an official published depth layer. The manifest adapter now supports an explicit checksum-verified validation record and source/depth descriptions. CSV category import supports a declared label column with the legacy class-column default retained. All seven source values still use native containing cells; texture display is nearest-neighbour. Its new checksum/legend create a distinct display/cache identity. Template/CSS/JS/icon/logo bytes, request schemas, states and stale-response behavior are unchanged. Existing tabs retain their pinned release until reload.


## 2026-11-12 - Internal organization with stable public presentation

The factory now wires per-app services and registers page/environment/recommendation/map blueprints. Routes obtain instances from current_app.extensions. Shared errors, coordinates and crop identifiers are independent of mocks; native GIS helpers stay reusable in gis.py. Real place search is independent of the legacy mock overlay-metadata helper. Draft-expression checking lives in criteria_service, distinct from criteria_import. Configuration keeps project-root paths and existing default mode/database/cache/manifest values. The root logo endpoint is retained for existing templates; internal blueprint endpoint names are namespaced. UI source files are unchanged. Review artifacts are outside runtime/import/research activation paths. See FOLDER_GUIDE.md for the exact move map.


## 2026-11-04 - Date and time header badge

Replace Live clock with Date & time and display a short-month date including year beside the time. Keep the shared ISO datetime, full-date tooltip, Asia/Manila timezone and silent per-second updates. On widths up to 650px, stack date above time and hide only the label to preserve header space. Raster source periods remain independent of this browser clock.

## 2026-11-04 - One search entry for places and coordinates

Filter search now starts directly with environmental controls. Remove its coordinate form and the separator spacing that previously followed that form. Update the floating search label, placeholder and tooltip to show the latitude-first comma format. Decimal pairs, signs, whitespace and zero are supported, with optional balanced parentheses. Invalid coordinate-like strings stay local and show an error; normal place names continue through place search. Map clicks, GPS, selected-card actions and boundary validation remain available.

## 2026-11-04 - Multi-select filter dropdowns with custom inputs

Each factor now has a native details/summary dropdown styled as a button with an arrow. Its checkbox options show actual legend labels/colors and stay open for multiple selections. Category choices use observed legend codes mapped to the registered category labels. Numeric choices reference registered display-break indices, never rounded label strings. Summaries show the selected label/count and custom-range count.

Below numeric dropdowns, decimal text inputs replace spinners and permit custom minimum/maximum values. Add/remove controls support up to 32 custom ranges per factor; equal limits mean a specific value. The first remaining row is retained on reset, extra rows are removed, and all selections return to Any. Input edits immediately clear stale highlights. Escape closes an open choices dropdown before closing the tool panel; adding/removing rows manages focus. Options scroll within the popover; phone custom inputs use 16px text.

Cards, modals, coordinate entry and map corner placement are unaffected. No new browser/device visual pass is claimed for this revision.

## 2026-11-04 - Filter search controls and map highlight

The renamed Filter search popover keeps coordinate selection first, then a separate environmental filter form, followed by the data-mode controls. Five numeric factors have side-by-side minimum/maximum fields with registered units, source periods and observed bounds as placeholders only. Texture/drainage use named registered categories, with Any category as default. Fields never default to agricultural thresholds. The popover is 350px wide within existing responsive limits and scrolls when needed.

Highlight matches combines selected conditions with AND and adds a pink (#d5267a) noninteractive image in a dedicated Leaflet pane above factor shading and below the validated outlines/marker. After image load, the panel closes and the map shows the study extent, status and legend. Existing factor overlays remain independently selectable. Changing a filter immediately removes the previous result; Clear also resets inputs. No matches leave the map without a pink layer and show an explicit message. Errors preserve point/profile/results and permit retry.

## 2026-11-04 - Soil profile arrangement

Use stable factor-key attributes and group classes for presentation. Soil uses two columns: pH on the left, texture on the right, drainage across both columns below. Categorical text uses 16px type to fit the compact card. Stretch profile cards to a shared grid-row height and push provenance disclosures to their bottom edges. Keep automatic height and wrapping so missing reasons, long labels and expanded details remain accessible; phone sections still stack.

## 2026-11-04 - Mobile/tablet card placement correction

At viewport widths up to 1100px, reduce the selection dock bottom offset from 164px to 82px. Reserve 84px on its right (68px at widths up to 650px), allowing the card to sit lower beside the target/zoom stack. Keep 18px left padding (14px on phones). Reduce the open legend's selection margin from 220px to 160px to follow the lower card. This supersedes the earlier large vertical corner-control clearance; wide desktop placement and modal styles are unchanged.

## 2026-11-04 - Compact modal content

Dialogs are up to 960px wide with 18px body padding, compact headings and 10px grid gaps. Profile status badges share one row, followed by a short note and availability count. Climate, Terrain and Soil use three columns with vertical factor values; crop cards also use three columns. Smaller margins and removal of repeated summary explanations keep primary content visible in desktop viewports. Scientific names, per-crop explanations, missing reasons, units and expandable provenance are preserved. At widths of 650px or less, sections stack and profile values use two columns; scrolling remains available for small/short screens, text zoom and expanded disclosures.

Chrome screenshots confirmed the full default profile and action button fit without scrolling in narrow and maximized desktop windows. Recommendation rendering was not visually completed because user input was detected and the browser moved into DevTools; no further UI input was sent.

## 2026-11-04 - Stationary legend and independent assessment dialogs

This revision supersedes the earlier panel and selection-clearance layout below. The bottom-left legend uses a reversed flex stack: the white button stays below a separately scrollable legend card. Search and notifications stay in natural flow above it. The target is an accessible icon-only button above zoom at bottom right. The selected card stays centered; at map widths of 1100px or less it moves above the corner-control stack, and the legend reserves the card height.

Two native HTML dialogs replace the right panel and numbered stepper. Each has a heading, close button, selected coordinates, contextual status and retry actions. Native modality traps focus and makes the underlying map inert; close/Escape restores the corresponding card action. Source periods, provenance, model readiness and explicitly simulated mock results remain inside their relevant dialogs. Shared design tokens and supplied icon/logo assets are preserved.

The header clock uses tabular numerals, Asia/Manila time and an ISO datetime. Seconds update without a screen-reader announcement every second. Its full date appears in the tooltip. The clock label contracts on narrow screens.

## 2026-11-04 - Google Maps reference: bottom-center selection

The selected-location card is up to 520px wide, approximately 110-120px tall in the observed desktop layouts, and centered in the available map area 52px above the bottom. It uses a compact horizontal pin/detail/action layout, a separate close control, a pill-shaped Recommend Crops action and a short View profile label. Coordinates display as latitude, longitude while an accessible label spells out their meaning. Long names use visual ellipsis without removing the text from the button's accessible content.

The new map-floating.css component styles keep search, status notification and legend in a left-column flex flow. The legend uses remaining height and scrolls internally; it no longer shares a card stack or grows into the notification. A has-selection class reserves 144px below the left dock and lifts location/zoom controls above the selection. The card centers in the remaining map space beside an open desktop panel; it is hidden with an open panel at narrower widths. Mobile CSS reduces padding/type, hides the decorative pin at very small widths, and retains the bottom-sheet layout.

Chrome visual review covered a maximized desktop and a narrower desktop window, with an actual outside-city notification, enabled legend and selected card visible together. Physical phone/mobile emulation and the open-panel visual states were not reviewed in this pass. Existing design tokens, source geometry and data semantics remain intact.

## 2026-11-04 - Development/release workflow

The hosted application is planned as the existing research demo: real data with unavailable model recommendations. The public UI and map design do not change. Developer instructions, Git branch operations and Render configuration are kept in DEVELOP_AND_DEPLOY.md rather than added to public assessment screens.

The proposed single Render service runs one Gunicorn worker with two threads and uses the current layer-metadata endpoint as its health check. The first hosted acceptance pass must also verify a nonempty seven-factor collection, pinned boundary/overlay, extraction, model-unavailable notices and desktop/mobile behavior. A passing metadata health request is not proof of complete UI or scientific readiness.

## 2026-11-04 - Manuscript result-design review

The manuscript's operating description requires crop-specific model results together with reviewed criteria meet/fail/missing explanations and citations. The current model-unavailable cards are a truthful interim state, not the completed results interface. Keep the model prediction and criteria explanation roles distinct when implementing the final workflow. Missing shared factors continue to make all three crops insufficient.

Figure 17's suitability scores/ranking and single highest crop conflict with the main text's three states, multiple qualifying crops and no forced ranking. Print/Export appears in that mockup only. These are unresolved manuscript-design inconsistencies, not authorization to add scores or change public states. See MANUSCRIPT_GAP_ANALYSIS.md. No UI behavior was changed by this review.

## 2026-11-04 - Floating controls and recommendation readiness

The floating legend has an accessible native toggle button with aria-pressed, aria-expanded and aria-controls. It starts enabled, displays the current legend when an overlay is active, and retains its visibility preference when the factor changes. Hiding it does not remove the overlay. With no active factor, the legend content is hidden while the toggle remains available. A responsive flex stack positions it above the location card and constrains scrolling separately from card actions.

Selected Location retains its environmental-information button and separate cancellation control, with a sibling Recommend Crops button below. Both recommendation entry points use the same pinned profile/status workflow. Busy and outside-city states disable the direct action. The right panel's third stage is Recommendations and shows trained-model readiness, without fixed-rule pass/fail cards in real mode. Existing factors, map controls, logo and design tokens remain unchanged.

Real-mode explanatory text identifies criteria as draft dataset references and the model as unavailable. No fabricated training or model output is displayed. Simulated mock results retain clear simulation labels. Layout was reviewed through source and synthetic DOM behavior; live visual verification was blocked by browser URL verification.

## 2026-11-04 - Overlap coverage semantics

The UI layout, logo and reusable tokens are unchanged. Updated analytical sources retain whole native cells with positive-area overlap with the actual city polygon. A valid cell centre may lie outside Mati; the selected point must still pass the existing server geometry check. Display derivatives remain clipped to actual city geometry, with transparent outside pixels and grey source NoData. No coverage fractions are used as predictors or to multiply point samples.

Criteria & Sources explains overlap coverage and genuine source gaps. Environmental Data distinguishes missing city-centre cells from source NoData within all overlapping cells. These counts describe native cells, not hectares or fully missing land area. Extraction remains the unmodified native containing-cell value, including valid zero. Seven factors remain visible and no terrain selector is introduced.

## 2026-11-02 ? Layer request states

The Environmental layers list reports busy state during loading, replaces the placeholder on failures, and provides an inline Retry button beside the service error. A 15-second timeout covers each metadata/boundary request, including response parsing. Successful empty collections explicitly report no registered layers. Boundary retries use the pinned release; mismatched releases are rejected.

UI follow-up: Leaflet's existing zoom buttons sit directly above My Location in one responsive stack, moving together when the information panel opens.

The original logo remains unchanged at 31–36px. Retain forest green #24583c, ink #263a30, warm neutral #f7f8f4, soft borders and gold focus accents. Shared styles/tokens remain in app.css/ui.css.

Desktop navigation collapses to accessible icons and stores the layout preference. Below 650px, use the inert closed drawer/backdrop/focus containment and Escape dismissal. Header height is 48px desktop/42px mobile; label Location-Based Crop Recommendation.

Assessment fills the available screen. Floating place search is top-left; Layers and Selection tools are top-right; My Location is bottom-right. A place/nullable ZIP card appears lower-left. Cancellation clears selection/profile/results. Clicking the card opens the right-hand data panel; mobile uses a scrollable bottom sheet. Coordinates remain available without Leaflet. The selected point is checked server-side before profile access; unavailable/outside membership cannot produce an assessment.

The actual city outline and barangay lines occupy an outlines pane at z450, above the environmental image pane at z300. Markers use Leaflet markerPane above both. Boundary GeoJSON is WGS84; source grid data are separate EPSG:3857 PNGs fitted to projected bounds. Panes do not capture map clicks. Outline and marker visibility are independent of the single active factor. Checkbox controls support switching or removing that factor; removal removes its legend. Opacity is adjustable 0–100%.

Legends use five equal-width intervals between valid source min/max, excluding NoData; categories use actual present CSV-decoded classes. Units, 2001–2020 climate period, source, native resolution and display resampling are visible. Grey is No Data inside actual city geometry; outside is transparent. Colors describe environmental values, never suitability. A uniform display grid does not improve coarse native resolution.

Profiles group seven factors into Climate/Terrain/Soil and show completeness, named missing factors, decoded codes/labels and expandable provenance. Raw source values retain precision; rounded text is display-only. Crop cards use the three public outcome labels and draft/simulated qualifiers. Complete profiles with unfinished rules show criteria configuration pending, with null criteria_status; incomplete profiles give all three crops Insufficient Data. Neither condition becomes a fabricated failure score.

Practice provider selection defaults to real values / draft rules. Explicit Mock reveals scenario controls, labels both values/results simulated and leaves real map overlays clearly identified. Provider/point/scenario changes invalidate prior profiles/results. Separate AbortControllers/generation tokens reject stale search, city check, profile and assessment responses; geolocation uses a selection-intent token. Pin the metadata release to its boundary/overlays/profile/results and pin criteria version or explicit absence.

Selection/scenario are kept only in tab session storage, never guest database records. Place ZIPs come only from search metadata. Query text goes to Photon; precise selected coordinates are not sent there. Actual inside-city status comes only from the registered geometry.

Environmental Data shows safe registry metadata, registered PNG previews, validation, legend/display settings and active/candidate/historical membership. All public pages are read-only. Trusted local CLI manages environmental/draft imports; authenticated web mutation remains future work.

Keep existing keyboard access, skip link, live messages, focus outlines, subtle page/card motion and reduced-motion support. No connected browser was available for visual/mobile/CDN verification; synthetic interaction checks and numeric map alignment are documented separately.
