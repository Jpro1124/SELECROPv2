# Verification — app/design 0.3.0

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
