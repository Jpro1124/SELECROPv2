# API 1.1 — environmental integration

## 2026-12-03 - Class probabilities and evaluation downloads

Each provisional crop model now adds `probabilities` (meets_all/fails_one_or_more fractions or null), `predicted_class_probability`, `probability_calibrated:false`, `probability_method`, `probability_interpretation` and an unavailable reason. These come from the fitted pipeline's predict_proba with actual class order; unsupported estimators, missing inputs and absent models have no fabricated percentage. Recommendation/rule guards remain unchanged. The score is an uncalibrated estimate for the provisional rule label, not crop success or held-out accuracy.

GET `/model-evaluation` shows the selected provisional report. Optional `bundle=<profile versions.model_bundle>` pins its identity; stale selections return 409. GET `/model-evaluation/files/<listed-name>` serves hash-verified PNG/CSV/JSON/HTML/ZIP artifacts; `download=1` requests an attachment. HTML is always downloaded. Unknown files return 404 and missing/tampered/incompatible report data return 503 model_report_unavailable. No arbitrary file paths, models/pickle downloads, report generation or writes are accepted via these routes. Empty selections display a clear report-page message. See MODEL_PROBABILITIES_AND_REPORTS.md.

## 2026-12-02 - Provisional real-data criteria/model selection

When SQLite has a trusted `provisional_model_bundle` selection, real `provider: draft` responses include `provisional: true`, configuration_state `provisional_rule_agreement`, real (not simulated) values/results and explicit unvalidated warnings. `versions.criteria` is content-addressed; `versions.model_bundle` identifies the selected bundle. Clients echo `criteria_version` and `model_bundle_version` from the profile, alongside the environmental release. A changed identity gives 409 refresh_required; incompatible sources/artifacts/dependencies give 503 provisional_configuration_error without mock fallback.

Each crop retains exact public `criteria_status` from all six required direct provisional checks, plus a separate model prediction/availability/algorithm. Models with insufficient class support return available=false, prediction=null and an explanation; this is not environmental insufficient_data. Required missing values still make every shared-factor crop insufficient and skip inference. Only a required-rule match plus a selected model match enters recommended_crop_ids. GET /api/criteria and /criteria show active provisional requirements only in real draft mode; absent selection preserves the earlier pending behavior. Production remains configuration_not_ready. This extension supersedes the blanket real-model-pending statements below only when explicitly selected locally.

## 2026-12-01 - Temporary mock models

Mock requests that supply `criteria_version` must echo the profile's fictional criteria ID (`fictional-fixture-003`). It is validated by the mock provider and is never resolved or inserted in SQLite's real criteria registry. A stale mock ID gives 409 `refresh_required` with a mock-specific message. Real provider requests retain their existing registered-version/null-pinning behavior. This fixes the false criteria-unavailable response when the browser recommends from an otherwise valid mock profile.

Optional server config `MOCK_TRAINED_BUNDLE=models/mock/generated/<run>` now selects fitted synthetic demo pipelines for the same explicit mock provider. These return `kind: synthetic_trained_mock`, `trained: true`, `simulated: true`, `training_scope: synthetic_demo_only`, `agriculturally_validated: false`, algorithm and bundle/crop versions. Missing required factors suppress estimator calls and return null prediction. `reference_status` describes the separate direct fictional checks, and `agrees_with_demo_reference` records agreement without implying model attribution. No public request selects a bundle/path or starts training. The default JSON placeholder remains `trained: false`. Real/production behavior is unchanged. See [training/use commands](TRAIN_MOCK_MODELS.md).

Explicit `provider: mock` uses `models/mock/crop_models.json`, not trained scientific models. `recommendation.method` is `mock_model`, status is `simulated`, and crop models have `available: true`, `simulated: true`, `trained: false`, kind `deterministic_fixture_model`, a content-addressed version and a simulated public-state prediction. Required missing values give `insufficient_data` with null prediction. No probability or performance score is returned.

`versions.mock_model` identifies the artifact; `versions.models` lists per-crop versions. Clients send the profile's shared version as `mock_model_version` on mock assessment. A stale version returns 409 `refresh_required`; missing/invalid artifacts return 503 `mock_model_unavailable`. Fictional fixture versions advance to prototype-003 / demo-values-003 / fictional-fixture-003; mock slope is now percent. Draft-mode requests still pin the actual environmental release and validate real city membership, while mock values/results remain simulated. Production and real model availability are unchanged. These explicit mock fields supersede earlier mock-unavailable descriptions below.

## 2026-11-12 - Texture source version update

Public keys/schemas are unchanged. The current texture factor is a study-derived OpenLandMap v02 0–30 cm estimate with a new source hash, depth/grid metadata and twelve-class dictionary; observed codes are 1/4/6/7. Do not reuse HWSD numeric meanings (for example, new code 4 = Clay loam). Clients must use each pinned release's categories/legend and version metadata. Older release IDs retain their previous values/mappings. NoData behavior, production blocking and model unavailability are unchanged. See TEXTURE_UPDATE_2026-11-12.md.


## 2026-11-12 - Internal package organization

HTTP URL/method pairs, API schemas, payloads, error contracts and release semantics are unchanged. Implementations now live in selecrop/routes/ and call per-app services. See FOLDER_GUIDE.md for Python import paths. The existing /brand/logo.png URL and logo template endpoint remain available.


## Filter search extension - multiple legend bins and custom ranges

POST /api/filter-search now also accepts numeric conditions such as {"bins":[0,2],"ranges":[{"min":5.3,"max":5.35},{"min":5.5,"max":5.5}]}. Bin indices are zero-based in the pinned layer's display_breaks; the associated labels are in /api/layers. At least one bin or nonempty custom range is required; up to 32 custom ranges are allowed. Unavailable/invalid registered breaks fail explicitly. Numeric bin bounds are lower-inclusive/upper-exclusive, with the final upper bound included, matching the existing display renderer. Custom bounds remain inclusive, accept a single open side and retain zero.

Bins and custom ranges within a numeric factor combine by OR. Category arrays such as {"codes":[4,6]} also combine by OR. Different factors combine by AND. Disjoint choices do not fill their intervening gaps. Normalized bins/ranges and source versions are returned. The older {"min":...,"max":...} single-range condition remains supported; it cannot be mixed with bins/ranges in the same condition. Categorical conditions still accept registered integer codes only; the UI displays observed legend codes rather than the full category dictionary. Sampling, missing-data exclusion, pinned releases, no persistence and model isolation are unchanged.

## POST /api/filter-search - environmental map matches

Draft real-data mode only. JSON body: {"release_id":"<pinned registered ID>","filters":{"rainfall":{"min":1800,"max":2100},"ph":{"min":5},"texture":{"codes":[10]}}. Examples are arbitrary user search conditions, not adopted crop criteria. At least one of rainfall, temperature, elevation, slope, ph or texture is required. Numeric min/max are inclusive finite numbers, with either side optional; zero is retained. Categories must use registered integer codes. Omitted factors are unrestricted; selected conditions combine with AND. No provider/scenario or arbitrary layer/path is accepted.

Returns release_id, normalized filters, selected source checksum versions, Leaflet bounds, projected bounds/CRS, grid width/height, matched_pixels, evaluated_pixels, excluded_missing_pixels, color, method, note and an inline PNG image_data_url. Empty results return 200 with matched_pixels=0 and a transparent image. Cache-Control is no-store. No results, filter records, points, criteria, labels or models are persisted. Invalid input:400; unavailable/purged release:409; unavailable/changed assets or disabled prototype/production mode:503. Request size remains capped at 16KiB.

Highlights sample native containing-cell values without interpolation at a fixed EPSG:3857 display grid's centers, clipped to validated city geometry. Source NoData, masks, nonfinite values and unmapped category codes are unavailable; missing selected factors do not match. Counts are map pixels, not native cell counts, hectares, exact farm boundaries or crop recommendations. Source periods are unchanged and available in /api/layers. Existing point extraction remains authoritative for a selected coordinate.

Public requests are read-only or calculate responses without persisting points. No upload/activation/training routes exist.

| Method / path | Contract |
| --- | --- |
| GET /api/layers | SQLite release_id, active_release, boundary summary, six safe records: availability, checksum/version, source/unit/CRS/resolution/period/depth, NoData/counts/min/max, actual category labels, legend/breaks/method/resampling, style_version, bounds, registered image_url |
| GET /api/sources | Same safe collection contract |
| GET /api/boundary | release_id, city_boundary and barangays WGS84 GeoJSON FeatureCollections |
| GET /api/overlays/<registered-key>.png | EPSG:3857 derivative; optional release_id, checksum ETag and X-Display-Style; no arbitrary file/path selector |
| POST /api/location | Named coordinates and optional release_id; return actual membership/barangay and pinned release |
| POST /api/environment | Six-factor profile; provider draft/default or mock; optional release_id, criteria_version; mock accepts scenario |
| POST /api/assess | Same real profile plus model availability and three crop status cards; recommended_crop_ids stays empty until validated model inference is implemented. Mock results remain simulated. |
| GET /api/criteria | Current or pinned draft version/rules/citations; review and models remain unavailable |
| GET /api/places?q=... | Photon records filtered by Mati/PH labels; name/address/latitude/longitude/nullable postcode |

Layer/source/boundary endpoints accept registered release_id; omitted means DB active release. Candidate/historical collections can be previewed explicitly. Client pins metadata first, then its boundary/image URLs, membership, profile and assessment. A new active release never silently changes a pinned workflow. Old asset paths must remain intact.

Coordinates are finite numeric latitude (-90..90) and longitude (-180..180), excluding booleans. GeoJSON/transforms use longitude/x first with always_xy=True. City covers includes exact edges; shared barangay edges select the lowest code. Outside returns HTTP 422 outside_city without factors/results.

Response: schema_version=1.1, request_id, mode/provider, values_simulated/results_simulated, warning, location, factors, complete, missing_factors, versions, crops, recommended_crop_ids, configuration_state, error. Factors include key/label/group/unit, nullable value/code/decoded_label, available/missing_reason, source/checksum version/verified, period/depth/resolution/CRS, native row/column and extraction_method. Source precision is preserved; only UI text rounds.

NoData is inspected per dataset (-9999 continuous; 0 categorical). Missing reasons: source_nodata, outside_raster_coverage, unmapped_category or asset_unavailable. Valid 0 remains available. Unmapped categories retain their code and have null value/decoded_label.

Real results have configuration_state=model_configuration_pending, recommendation={method:trained_model, available:false, status:not_available, criteria_role:draft_dataset_reference}, an empty recommended_crop_ids, and unavailable model versions/predictions. Complete profiles have null criteria_status on every crop; no fixed-rule match/fail decisions are computed. Each crop retains six factor records in comparisons for contract compatibility, with state=model_pending or unavailable, no operator/citation, and no limiting factors. Incomplete profiles always give insufficient_data for all three crops, independently of model availability. No new public suitability status is invented. Mock values/results remain explicitly simulated with isolated fictional equality checks. Criteria imports select draft dataset references only; they cannot enable recommendations, generate training records or activate inference.

Versions pin app/design 0.3.0, environmental release, six source checksums, criteria version/null, legend checksums and unavailable model versions. Explicit criteria_version:null pins absence even if a draft is later activated; omission selects current draft. Named criteria versions are immutable.

JSON errors contain error/message/mode. Invalid JSON/coordinates/IDs/provider:400; unknown layer:404; missing/purged release:409 refresh_required; outside:422; infrastructure integrity failure/disabled production:503. No mock fallback. A path query cannot select a file.

ASSESSMENT_MODE=prototype retains isolated legacy API 1.0 fixtures for regression compatibility. Default draft mode uses real collection and model-readiness status, plus explicitly selected mock fixtures. Production returns configuration_not_ready; model activation is unavailable.
