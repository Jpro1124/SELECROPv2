# Design system 0.3.0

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
