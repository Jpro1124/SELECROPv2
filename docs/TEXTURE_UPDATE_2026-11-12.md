# Soil texture update — 12 November 2026

Active collection: **environment-2311a822f7761b7c**. Only texture changed; the six other factors and Mati boundary retain identical source checksums and registered metadata. Real extraction remains the default, and trained crop recommendations remain unavailable.

| Item | Previous | Active |
| --- | --- | --- |
| Environmental release | `environment-5ddea3ec11aacd9a` | `environment-2311a822f7761b7c` |
| Source | HWSD v2.0 dominant component | Study-derived OpenLandMap v02 sand/clay fractions |
| Depth | D1, 0–20 cm | Derived depth average, 0–30 cm |
| Grid | 0.00833333333333333°, 101 rows × 34 columns | 0.002083333°, 403 rows × 130 columns |
| Observed classes | 5 Clay loam; 9 Loam; 10 Sandy clay loam | 1 Clay; 4 Clay loam; 6 Sandy clay loam; 7 Loam |
| Texture SHA256 | `4c927792a43373377c3100b218fd2d728aba487d79465d0c400dd8af08fe7232` | `8808b531a461cb5fc66eab8f13f77ede6fd731df9046ef7dfc18df0d6f674fec` |

The new layer is a supplied **study-derived estimate**, not an official published OpenLandMap 0–30 cm product, a field measurement or an agricultural approval. Its method assumes piecewise-linear variation between point-depth fractions: `(F0 + 3*F10 + 2*F30)/6` for sand and clay, silt as the remainder, then classification of the averaged percentages. Class codes are never averaged or translated with the old HWSD dictionary. The native grid and source gaps are preserved without horizontal resampling or filling.

## Active files

The incoming ZIP remains unchanged at `data/incoming/texture/Mati_OpenLandMap_Derived_0-30cm_2026-11-12.zip`.

```text
data/releases/Mati_Environment_OpenLandMap_Texture_2026-11-12/
  07_Soil_Texture/OpenLandMap_0-30cm_2026-11-12/
    Mati_Soil_Texture_OpenLandMap_Derived_0-30cm_AllOverlap.tif
    OpenLandMap_Texture_Legend.csv
    Mati_Soil_Texture_OpenLandMap_Derived_0-30cm_AllOverlap_Mati_Coverage_Fraction.tif
```

The first file is the active categorical predictor, the CSV is its dictionary, and the coverage TIFF supports geometry validation. The fraction/QA TIFFs, six source-window TIFFs, QML, methods, script, counts, validation and preview are supporting assets, not additional assessment factors.

The original November 2 release remains intact. Copied HWSD artifacts, older methods/audits/inventory and soil attributes in inherited exact-boundary vectors are historical supporting evidence, as explained by the new `README_RELEASE.md`. The new manifest selects only the OpenLandMap texture TIFF. Its combined reference audit is `09_Documentation/Release_Validation_2026-11-12.json`.

## Steps performed

1. **Inspected and safely extracted the ZIP.** Checked paths, duplicates, size and symlinks before extracting into its own incoming subfolder. ZIP SHA256: `6bd55e5b1af6c6f3b7f85943a537ddc1d7caf9b12f399d14cecba86240d8dbf9`.
2. **Validated the 25 supplied checksum entries and actual rasters.** Checked encoding, NoData 0, EPSG:4326 grid, co-registration, depth, the twelve-class legend, source arithmetic, QA masks and class counts. The incoming boundary GeoJSON is byte-identical to the already supplied canonical export. Decimal-export roundoff against GeoPackage coordinates was checked with normalized comparison and zero symmetric-difference area. The registered GeoPackage remains the runtime boundary; no geometry was replaced or invented.
3. **Reproduced the supplied derivation.** Reviewed and ran its processing script using the six bundled sand/clay inputs into `tmp/texture-update/reproduced/`. The categorical, fraction, coverage and QA raster arrays all match exactly. The supplier's representative/boundary cases and 20,301-composition lattice checks passed. This establishes supplied-input reproducibility, not field accuracy or agricultural review. Global source downloads were not repeated.
4. **Prepared a separate complete release.** `scripts.prepare_texture_release` verifies the base/incoming packages, copies inherited checksum-listed assets into a new directory, adds the unchanged texture package, and writes a new manifest, provenance, reference audit and checksums. It refuses to overwrite an existing release directory. The result contains 110 checksum entries, 111 required files including sums, and 22.90 MiB.
5. **Adapted import metadata.** The adapter accepts an explicit checksum-verified validation-record path and source/depth descriptions. Category import accepts the declared `texture` label column while retaining `class` as its legacy default. Duplicate/missing labels are rejected. The new dictionary is registered independently; old HWSD numeric meanings are never reused.
6. **Verified the candidate in disposable state.** Imported both releases without activating the new one initially; compared boundary/six factor records; tested extraction, filters, overlays, missing data, corruption rejection, restart and historical pinning. Full results are in TESTING.md.
7. **Backed up the live database and audit evidence.** Backup: `instance/backups/selecrop-before-texture-update-20261112.sqlite3`. Previous current audit/reference JSON files are retained in `docs/history/environment-5ddea3ec11aacd9a/`.
8. **Imported, built displays, then activated.** The first two commands below left the old release active. After checks, the third selected the new validated release. Historical registry rows and physical sources remain intact; no user/criteria/model/research records changed.
9. **Updated and checked fresh defaults.** `selecrop/config.py` points fresh installations to the new manifest. Existing databases still follow their selected registry release. Checked all seven overlays, public pages, current/old profiles and an empty-database startup. Refreshed current audits with `python -m scripts.verify_environment`. UI source files and the six other returned factor records are unchanged.

## Commands used

One-time preparation, using a nonexistent output directory:

```powershell
.\.venv\Scripts\python.exe -m scripts.prepare_texture_release --base-manifest data/releases/Mati_Updated_Rasters_All_Overlapping_Cells_2026-11-02/layer_registry.json --texture-package data/incoming/texture/Mati_OpenLandMap_Derived_0-30cm_2026-11-12 --output data/releases/Mati_Environment_OpenLandMap_Texture_2026-11-12
```

Live operations were run separately in this order:

```powershell
.\.venv\Scripts\python.exe -m flask --app app import-environment data/releases/Mati_Environment_OpenLandMap_Texture_2026-11-12/layer_registry.json
.\.venv\Scripts\python.exe -m flask --app app build-displays --release-id environment-2311a822f7761b7c
.\.venv\Scripts\python.exe -m flask --app app activate-environment environment-2311a822f7761b7c
```

Local command receipts remain under ignored `tmp/texture-update/`. Durable evidence: [texture_update_validation.json](texture_update_validation.json), [current audit](environment_audit.json), and the release provenance/reference records.

## Observed result and missing data

At `(7.068618391915484, 126.28371843512271)`, texture changed from **HWSD 10 / Sandy clay loam** to **OpenLandMap 4 / Clay loam**. The six other returned factor records are identical. This is a source/depth difference, not proof of improved local accuracy.

The new raster has 14,222 overlapping cells: 13,564 valid and 658 missing; 237 inside-city cell centres are missing. There are 462 valid centres outside the polygon whose cells overlap it; outside selected points remain rejected. These are cell counts, not hectares. Missing texture remains null/source_nodata and makes all three crops insufficient. It is never automatically treated as unsuitable soil.

Existing tabs deliberately pin their release. Reload `/assess` for new metadata/legend; restart Flask to load changed code/defaults if already running. No static assets or page layout were edited.

## Rollback

To select the previous collection in the current database:

```powershell
.\.venv\Scripts\python.exe -m flask --app app activate-environment environment-5ddea3ec11aacd9a
```

A durable rollback for fresh installations also requires restoring the November 2 default manifest in config.py. Keep any package still referenced by a release. No staging, commit, push, merge, publication, criterion approval or model activation was performed.
