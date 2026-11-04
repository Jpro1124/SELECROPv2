# Decisions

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
