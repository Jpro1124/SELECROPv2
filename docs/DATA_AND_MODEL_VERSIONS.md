# Data and model versions

## Provisional real-data selection (2026-12-02)

Local selected bundle: `models/provisional/mati-current-v2/`, identity `mati-provisional-001-0dff5311ff64744a`, configured in SQLite's separate `provisional_model_bundle` setting after a backup. It binds the user-supplied requirements as explicitly provisional content-addressed criteria, the original six native source hashes/boundary, dependency versions, spatial evaluation and available selected artifacts. Ube Random Forest is the only selected model; Cacao/Robusta have not-evaluable records because their fixed spatial partitions lack both classes. Expert review and production approval remain absent. No environmental release, source, reviewed criterion/model record or guest row was changed. See PROVISIONAL_MODELING_2026-12-02.md for the CSV, full metrics and limits.

## Temporary mock model versions (2026-12-01)

Fitted synthetic demo bundle added separately at `models/mock/generated/demo-v1/`, content identity `synthetic-mock-001-3ad0a4035f1b6a06`. Actual fitting used 1,500 generated fictional rows and nine candidate estimators; three selected Gradient Boosting pipelines are available for opt-in mock-only loading. Bundle metadata records seed, source fixture identity, training code hash, dependency versions and all artifacts. This version is not a scientific crop-model release and does not alter the JSON placeholder or operational registry. See TRAIN_MOCK_MODELS.md.

Added `models/mock/crop_models.json`: declared version mock-crop-models-001, current content identity `mock-crop-models-001-61293c8342786026`, with one simulated deterministic model per crop. Models declare `trained: false`; no fitted estimator, agricultural approval or accuracy metric is implied. Mock fixture versions are now prototype-003 / demo-values-003 / fictional-fixture-003, superseding earlier mock version rows below. Profile-to-assessment requests pin the shared content identity and each crop returns its own version suffix. Real GIS release IDs/source hashes, criteria approval, scientific model registry and production readiness are unchanged.

## Environmental scope (2026-12-01)

The current operational factors are rainfall, temperature, elevation, slope, pH and texture. The existing local source release ID remains unchanged; runtime layer and criteria reads restrict all pinned releases to these six factors. Fresh imports generate a distinct immutable ID containing only six factors plus the boundary; clients must use the returned ID. Supplied package contents/checksums and historical registry rows remain intact.

## 2026-11-12 - Soil texture source update

Current package: `Mati_Environment_OpenLandMap_Texture_2026-11-12`, active release `environment-2311a822f7761b7c`. Texture uses the supplied study-derived OpenLandMap v02 0–30 cm grid and its own dictionary. The other five operational factors and boundary retain their source hashes/metadata. See [replacement process and rollback](TEXTURE_UPDATE_2026-11-12.md) and [verification](texture_update_validation.json). Previous active release `environment-5ddea3ec11aacd9a` remains intact and pinnable.

## 2026-11-12 - Organization only (earlier operation)

Source modules and tests were relocated; app/design and API identifiers, source hashes, active environmental release, live database bytes, criteria/model availability and supplied data structure are unchanged. No source re-import, database migration, agricultural review or model activation was performed. New research/crop_requirements folders contain instructions only. The loose outer archive is preserved at review_trash/2026-11-12/archives/; the source_zip receipt location in historical validation evidence remains historical.


| Component | Identifier / status |
| --- | --- |
| App / design | 0.3.0 / 0.3.0 |
| API | 1.1 (legacy explicit prototype retains 1.0) |
| Active environmental collection | environment-2311a822f7761b7c |
| Import manifest SHA256 | 5686f7b885ebab3f1be3c357a0a6ce150ec9d9e2652f14876877b23dce431ea2 |
| Boundary SHA256 | 3986c7dfb73f0e922c57c8cf0c16a7c98ab10d36de18b402962efad69fc27279 |
| Analytical source versions | Six operational source SHA256 values; see environment_audit.json |
| Categorical legends | Supplied texture CSV SHA256 values stored in SQLite; see audit |
| Display products | Source + boundary + style hashes; EPSG:3857, 654×2048 for this extent |
| Agricultural criteria | In preparation; imported versions are draft dataset references only |
| Crop models | Unavailable for cacao, Robusta and ube; activation disabled |
| Mock fixtures | prototype-002 / demo-values-002 / fictional-fixture-002, simulated only |

All 110 current package hash entries match (111 required files including sums, 22.90 MiB). The current package is `Mati_Environment_OpenLandMap_Texture_2026-11-12`, under `data/releases/`. The November 2 collection remains unchanged with its original 81 checksum entries. Earlier starter-kit registrations require their original physical paths, which are absent in this compact checkout. Native grids: 0.01° climate, 30m UTM52N terrain, 250m interrupted Goode Homolosine pH, 0.002083333° texture. Texture is a study-derived depth-weighted 0–30cm estimate; pH remains H2O 0–30cm. Missing city-centre cells: pH 752, texture 237. Overlap-source NoData counts: pH 1,271, texture 658, climate 104 each, terrain 0. Observed texture codes: 1 Clay, 4 Clay loam, 6 Sandy clay loam, 7 Loam. Valid cell centres outside the city are intentional for cells positively overlapping the polygon; outside points remain rejected. These are cell counts, not area or accuracy metrics; centre counts do not guarantee coverage at every continuous point.

Physical units, periods, depths and preparation come from supplied methods/manifests and verified hashes; TIFF headers alone do not prove upstream preparation. Forty annual climate products remain included. Original raw daily NetCDF archives and pH depth grids are absent; their upstream processing was not repeated. The six supplied OpenLandMap sand/clay windows are included, and the supplier's derivation was reproduced with identical arrays for all four output rasters. External global downloads and field accuracy were not independently validated. Old HWSD numeric codes/crop crosswalks must not be reused for the new texture.

DB releases bind source hashes, validated metadata, display settings, CSV mappings and optional criteria references in assessment snapshots. Editing the kit manifest cannot alter an active registry. Source/legend/renderer changes create new immutable import/version/cache identities. Source hash verification detects replacement; old paths must remain available for reproduction. Records alone do not back up files.

The initial audit registrations environment-e65097e8aec12e7d and environment-f9a8f5af410a0732 are retained as historical development imports; the final release includes full metadata/legend identity and alternative-slope audit. No operational scientific model release is active. Real recommendations are blocked on validated trained inference; draft criteria never produce recommendations.
