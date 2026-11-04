# Changelog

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
