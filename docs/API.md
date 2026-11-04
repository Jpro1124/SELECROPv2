# API 1.1 — environmental integration

Public requests are read-only or calculate responses without persisting points. No upload/activation/training routes exist.

| Method / path | Contract |
| --- | --- |
| GET /api/layers | SQLite release_id, active_release, boundary summary, seven safe records: availability, checksum/version, source/unit/CRS/resolution/period/depth, NoData/counts/min/max, actual category labels, legend/breaks/method/resampling, style_version, bounds, registered image_url |
| GET /api/sources | Same safe collection contract |
| GET /api/boundary | release_id, city_boundary and barangays WGS84 GeoJSON FeatureCollections |
| GET /api/overlays/<registered-key>.png | EPSG:3857 derivative; optional release_id, checksum ETag and X-Display-Style; no arbitrary file/path selector |
| POST /api/location | Named coordinates and optional release_id; return actual membership/barangay and pinned release |
| POST /api/environment | Seven-factor profile; provider draft/default or mock; optional release_id, criteria_version; mock accepts scenario |
| POST /api/assess | Same real profile plus model availability and three crop status cards; recommended_crop_ids stays empty until validated model inference is implemented. Mock results remain simulated. |
| GET /api/criteria | Current or pinned draft version/rules/citations; review and models remain unavailable |
| GET /api/places?q=... | Photon records filtered by Mati/PH labels; name/address/latitude/longitude/nullable postcode |

Layer/source/boundary endpoints accept registered release_id; omitted means DB active release. Candidate/historical collections can be previewed explicitly. Client pins metadata first, then its boundary/image URLs, membership, profile and assessment. A new active release never silently changes a pinned workflow. Old asset paths must remain intact.

Coordinates are finite numeric latitude (-90..90) and longitude (-180..180), excluding booleans. GeoJSON/transforms use longitude/x first with always_xy=True. City covers includes exact edges; shared barangay edges select the lowest code. Outside returns HTTP 422 outside_city without factors/results.

Response: schema_version=1.1, request_id, mode/provider, values_simulated/results_simulated, warning, location, factors, complete, missing_factors, versions, crops, recommended_crop_ids, configuration_state, error. Factors include key/label/group/unit, nullable value/code/decoded_label, available/missing_reason, source/checksum version/verified, period/depth/resolution/CRS, native row/column and extraction_method. Source precision is preserved; only UI text rounds.

NoData is inspected per dataset (-9999 continuous; 0 categorical). Missing reasons: source_nodata, outside_raster_coverage, unmapped_category or asset_unavailable. Valid 0 remains available. Unmapped categories retain their code and have null value/decoded_label.

Real results have configuration_state=model_configuration_pending, recommendation={method:trained_model, available:false, status:not_available, criteria_role:draft_dataset_reference}, an empty recommended_crop_ids, and unavailable model versions/predictions. Complete profiles have null criteria_status on every crop; no fixed-rule match/fail decisions are computed. Each crop retains seven factor records in comparisons for contract compatibility, with state=model_pending or unavailable, no operator/citation, and no limiting factors. Incomplete profiles always give insufficient_data for all three crops, independently of model availability. No new public suitability status is invented. Mock values/results remain explicitly simulated with isolated fictional equality checks. Criteria imports select draft dataset references only; they cannot enable recommendations, generate training records or activate inference.

Versions pin app/design 0.3.0, environmental release, seven source checksums, criteria version/null, legend checksums and unavailable model versions. Explicit criteria_version:null pins absence even if a draft is later activated; omission selects current draft. Named criteria versions are immutable.

JSON errors contain error/message/mode. Invalid JSON/coordinates/IDs/provider:400; unknown layer:404; missing/purged release:409 refresh_required; outside:422; infrastructure integrity failure/disabled production:503. No mock fallback. A path query cannot select a file.

ASSESSMENT_MODE=prototype retains isolated legacy API 1.0 fixtures for regression compatibility. Default draft mode uses real collection and model-readiness status, plus explicitly selected mock fixtures. Production returns configuration_not_ready; model activation is unavailable.
