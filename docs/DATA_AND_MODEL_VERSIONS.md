# Data and model versions

## 2026-11-12 - Organization only

Source modules and tests were relocated; app/design and API identifiers, source hashes, active environmental release, live database bytes, criteria/model availability and supplied data structure are unchanged. No source re-import, database migration, agricultural review or model activation was performed. New research/crop_requirements folders contain instructions only. The loose outer archive is preserved at review_trash/2026-11-12/archives/; the source_zip receipt location in historical validation evidence remains historical.


| Component | Identifier / status |
| --- | --- |
| App / design | 0.3.0 / 0.3.0 |
| API | 1.1 (legacy explicit prototype retains 1.0) |
| Active environmental collection | environment-5ddea3ec11aacd9a |
| Import manifest SHA256 | 2b6d5246e4b04de56730f9fdc7ec98d378f6f9b59ed89bea7bbe50d7f05131a6 |
| Boundary SHA256 | 3986c7dfb73f0e922c57c8cf0c16a7c98ab10d36de18b402962efad69fc27279 |
| Analytical source versions | Seven individual SHA256 values; see environment_audit.json |
| Categorical legends | Supplied texture/drainage CSV SHA256 values stored in SQLite; see audit |
| Display products | Source + boundary + style hashes; EPSG:3857, 654×2048 for this extent |
| Agricultural criteria | In preparation; imported versions are draft dataset references only |
| Crop models | Unavailable for cacao, Robusta and ube; activation disabled |
| Mock fixtures | prototype-001 / demo-values-001 / fictional-fixture-001, simulated only |

All 81 updated package hash entries match. The current package is `Mati_Updated_Rasters_All_Overlapping_Cells_2026-11-02`, stored under `data/releases/`. The previous `environment-83c0304ed2f48f5b` source tree and records remain available. Raw grids remain separate: 0.01° climate, 30m UTM52N terrain, 250m interrupted Goode Homolosine pH, 30 arc-second categorical soils. Soil texture is D1 0–20cm; pH is H2O 0–30cm, decoded once; drainage is component-level. Current pH has 752 missing city-centre cells; texture/drainage each have one. All-overlap source-NoData counts are separately pH 1,271, texture/drainage 114 each, rainfall/temperature 104 each and terrain 0. Valid cell centres outside the city are intentional when their cells positively overlap the polygon; outside selected points remain rejected. Missing cell-centre counts are not a guarantee every continuous point inside the polygon has a valid containing cell.

Physical units, periods, depths and original-source preparation come from the supplied methods/manifest and their verified hashes; TIFF headers alone do not prove upstream preparation. Forty annual climate products are included and their twenty-year means were independently compared with the active period rasters. Original raw daily NetCDF archives and pH depth grids are not included; upstream raw-source processing was not repeated.

DB releases bind source hashes, validated metadata, display settings, CSV mappings and optional criteria references in assessment snapshots. Editing the kit manifest cannot alter an active registry. Source/legend/renderer changes create new immutable import/version/cache identities. Source hash verification detects replacement; old paths must remain available for reproduction. Records alone do not back up files.

The initial audit registrations environment-e65097e8aec12e7d and environment-f9a8f5af410a0732 are retained as historical development imports; the final release includes full metadata/legend identity and alternative-slope audit. No operational scientific model release is active. Real recommendations are blocked on validated trained inference; draft criteria never produce recommendations.
