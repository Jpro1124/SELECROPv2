# Data and model versions

## 2026-11-12 - Soil texture source update

Current package: `Mati_Environment_OpenLandMap_Texture_2026-11-12`, active release `environment-2311a822f7761b7c`. Texture uses the supplied study-derived OpenLandMap v02 0–30 cm grid and its own dictionary. Other six factors/boundary retain identical hashes/metadata. See [replacement process and rollback](TEXTURE_UPDATE_2026-11-12.md) and [verification](texture_update_validation.json). Previous active release `environment-5ddea3ec11aacd9a` remains intact and pinnable.

## 2026-11-12 - Organization only (earlier operation)

Source modules and tests were relocated; app/design and API identifiers, source hashes, active environmental release, live database bytes, criteria/model availability and supplied data structure are unchanged. No source re-import, database migration, agricultural review or model activation was performed. New research/crop_requirements folders contain instructions only. The loose outer archive is preserved at review_trash/2026-11-12/archives/; the source_zip receipt location in historical validation evidence remains historical.


| Component | Identifier / status |
| --- | --- |
| App / design | 0.3.0 / 0.3.0 |
| API | 1.1 (legacy explicit prototype retains 1.0) |
| Active environmental collection | environment-2311a822f7761b7c |
| Import manifest SHA256 | 5686f7b885ebab3f1be3c357a0a6ce150ec9d9e2652f14876877b23dce431ea2 |
| Boundary SHA256 | 3986c7dfb73f0e922c57c8cf0c16a7c98ab10d36de18b402962efad69fc27279 |
| Analytical source versions | Seven individual SHA256 values; see environment_audit.json |
| Categorical legends | Supplied texture/drainage CSV SHA256 values stored in SQLite; see audit |
| Display products | Source + boundary + style hashes; EPSG:3857, 654×2048 for this extent |
| Agricultural criteria | In preparation; imported versions are draft dataset references only |
| Crop models | Unavailable for cacao, Robusta and ube; activation disabled |
| Mock fixtures | prototype-001 / demo-values-001 / fictional-fixture-001, simulated only |

All 110 current package hash entries match (111 required files including sums, 22.90 MiB). The current package is `Mati_Environment_OpenLandMap_Texture_2026-11-12`, under `data/releases/`. The November 2 collection remains unchanged with its original 81 checksum entries. Earlier starter-kit registrations require their original physical paths, which are absent in this compact checkout. Native grids: 0.01° climate, 30m UTM52N terrain, 250m interrupted Goode Homolosine pH, 0.002083333° texture, and 30 arc-second drainage. Texture is a study-derived depth-weighted 0–30cm estimate; pH remains H2O 0–30cm; drainage remains component-level HWSD. Missing city-centre cells: pH 752, texture 237, drainage 1. Overlap-source NoData counts: pH 1,271, texture 658, drainage 114, climate 104 each, terrain 0. Observed texture codes: 1 Clay, 4 Clay loam, 6 Sandy clay loam, 7 Loam. Valid cell centres outside the city are intentional for cells positively overlapping the polygon; outside points remain rejected. These are cell counts, not area or accuracy metrics; centre counts do not guarantee coverage at every continuous point.

Physical units, periods, depths and preparation come from supplied methods/manifests and verified hashes; TIFF headers alone do not prove upstream preparation. Forty annual climate products remain included. Original raw daily NetCDF archives and pH depth grids are absent; their upstream processing was not repeated. The six supplied OpenLandMap sand/clay windows are included, and the supplier's derivation was reproduced with identical arrays for all four output rasters. External global downloads and field accuracy were not independently validated. Old HWSD numeric codes/crop crosswalks must not be reused for the new texture.

DB releases bind source hashes, validated metadata, display settings, CSV mappings and optional criteria references in assessment snapshots. Editing the kit manifest cannot alter an active registry. Source/legend/renderer changes create new immutable import/version/cache identities. Source hash verification detects replacement; old paths must remain available for reproduction. Records alone do not back up files.

The initial audit registrations environment-e65097e8aec12e7d and environment-f9a8f5af410a0732 are retained as historical development imports; the final release includes full metadata/legend identity and alternative-slope audit. No operational scientific model release is active. Real recommendations are blocked on validated trained inference; draft criteria never produce recommendations.
