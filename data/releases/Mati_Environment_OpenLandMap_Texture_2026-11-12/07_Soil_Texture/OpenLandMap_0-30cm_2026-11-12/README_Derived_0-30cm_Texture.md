# Mati City derived 0–30 cm USDA soil texture

Prepared 12 November 2026 for SELECROP CAPSTONE 2.

## Which raster to use

Use `Mati_Soil_Texture_OpenLandMap_Derived_0-30cm_AllOverlap.tif` as the one-band categorical texture input when the study adopts a depth-averaged 0–30 cm topsoil texture. Use its companion QML style, OpenLandMap_Texture_Legend.csv, and new coverage-fraction raster. It is a study-derived estimate, not an official OpenLandMap 0–30 cm product, a field measurement, a worst-layer restriction, or the texture of a soil-mass-weighted laboratory composite.

The old HWSD class-code dictionary must not be reused. The current output uses the standard OpenLandMap numeric legend: 1 Clay, 2 Silty clay, 3 Sandy clay, 4 Clay loam, 5 Silty clay loam, 6 Sandy clay loam, 7 Loam, 8 Silt loam, 9 Sandy loam, 10 Silt, 11 Loamy sand, 12 Sand. 0 is NoData. If a trained model or crop lookup uses the old HWSD codes, update the preprocessing and re-evaluate/retrain as appropriate before switching.

## Scientific definition and calculation

Input variables are the OpenLandMap v02 mean sand and clay percentages at point depths 0, 10 and 30 cm, accessed directly from the provider's public `predicted250m` COG archive. Only a small Mati-bounds window was read from each global object. Means were selected (`_m_`), not medians (`_md_`). Input subset TIFFs, their hashes, complete source URLs, provider object sizes and ETags are included under `source_inputs`.

At each point depth, derive silt = 100 - sand - clay. All six source values must exist. Values outside 0–100% or negative residual silt cause that cell to be marked invalid, not forced into a class. No invalid compositions occurred within the available overlap in this extraction.

Assume each fine-earth percentage varies linearly from 0 to 10 cm and from 10 to 30 cm. Its depth average over the 30 cm interval is the trapezoidal integral:

    F_mean = [10*(F0 + F10)/2 + 20*(F10 + F30)/2] / 30
           = (F0 + 3*F10 + 2*F30) / 6

Apply this separately to sand and clay; silt is the remainder to 100 (equivalently, the same weighted average of valid residual silt at the point depths). Classify the averaged percentages into USDA texture classes using the numerical definitions in the USDA Soil Survey Manual (2017), chapter 3, pages 122–124. Class codes are never averaged or voted. This is depth weighting, not weighting by bulk density or soil mass. The interpolation assumption should be stated in the study methodology.

Classification reference: https://www.nrcs.usda.gov/sites/default/files/2022-09/SSM-ch3.pdf
OpenLandMap sand source: Hengl (2018), v02; https://doi.org/10.5281/zenodo.2525662
OpenLandMap clay source: Hengl (2018), v02; https://doi.org/10.5281/zenodo.2525663
Official catalog descriptions:
https://developers.google.com/earth-engine/datasets/catalog/OpenLandMap_SOL_SOL_SAND-WFRACTION_USDA-3A1A1A_M_v02
https://developers.google.com/earth-engine/datasets/catalog/OpenLandMap_SOL_SOL_CLAY-WFRACTION_USDA-3A1A1A_M_v02
Provider COG access guide: https://gitlab.com/openlandmap/global-layers/-/blob/master/tutorial/OpenLandMap_COG_tutorial.md
OpenLandMap data and derived product license: CC-BY-SA-4.0. Boundary provider terms continue to apply.

## Boundary, grid and overlapping cells

The boundary is exactly the same supplied HDX v03 union of 26 Mati barangays (PH1102509; valid_on 2025-02-13) used by the previous release. Its SHA-256 is recorded in Derivation_Validation.json and its GeoJSON is included.

The six fraction inputs share the same provider grid, EPSG:4326, with pixel spacing 0.002083333 degrees, nominally about 250 m. The output preserves this grid, cropping outward to complete cells: 403 rows by 130 columns. No horizontal resampling was performed.

This grid differs from the earlier user-supplied Philippines Earth Engine class export (0.002245788210298804 degrees; Mati crop 374 rows by 121 columns). Therefore these files do not have matching row/column indexes or counts. Also, the present fraction inputs are from the global provider files and are not constrained by that export's Philippines clipping mask. The different counts do not indicate gap filling. Use the new matching coverage raster, and do not treat either dataset as part of an already aligned stack.

Every whole source-grid cell with strictly positive polygon intersection area is retained, including cells whose centre lies outside Mati. A cell merely touching an edge or point is excluded. Source gaps remain NoData. Never count the outside parts of retained cells as part of Mati; sample within the actual polygon. Coverage fractions measure polygon/cell area ratios in source geographic coordinate units, not physical square-kilometre area weights.

## Files

- Main categorical TIFF and same-name QML: final derived texture and QGIS palette.
- `Mati_OpenLandMap_Derived_0-30cm_Sand_Silt_Clay_Percent.tif`: three-band supporting numerical raster; bands are sand, silt, clay percentages in that order; NoData -9999.
- `..._Mati_Coverage_Fraction.tif`: matching geometry helper, 0–1 within overlap and -9999 outside. Geometry fractions remain present even where source soil values are missing.
- `Mati_OpenLandMap_Derived_0-30cm_Data_Status.tif`: 0 outside overlap, 1 valid estimate, 2 required source value missing, 3 invalid source composition. 0 is the raster NoData value. This is QA, not a predictor.
- Legend CSV, class-count CSV, preview, boundary GeoJSON, JSON validation and checksum manifest.
- `source_inputs`: six small source-window TIFFs (uint8, original NoData 255) and source metadata. The rectangular windows intentionally contain cells outside Mati so the derivation is independently reproducible.
- `derive_texture_0_30cm.py`: reproducible processing and validation script.

## Verification and results

The classifier was checked against 19 representative/boundary cases and 20,301 compositions on a 0.5-percentage-point lattice across the USDA triangle; each composition matched exactly one class. The weighted calculation independently matched the trapezoidal integral. All six inputs were checked for co-registration. The exact intersection fractions reconstruct polygon area within numerical precision, and all four output rasters were reopened and checked.

There are 14,222 positive-overlap cells: 13,564 valid estimates and 658 cells missing at least one required source value. No available overlap cells had invalid compositions. There are 462 valid cells with centres outside Mati. Texture counts are:

| Code | Class | Valid whole cells |
|---|---|---:|
| 1 | Clay | 18 |
| 4 | Clay loam | 12,633 |
| 6 | Sandy clay loam | 851 |
| 7 | Loam | 62 |

These are whole-cell counts, not land-area percentages or field observations. NoData is neither a texture class nor an automatic crop-criteria failure. Local survey/test information is needed to assess local accuracy.

## Reproduce

Requirements: Python, numpy, rasterio and shapely 2.x.

    python derive_texture_0_30cm.py --inputs source_inputs --boundary Mati_City_Boundary.geojson --output reproduced

The script recreates the four analytical/QA TIFFs, style, legend, counts and core validation from the bundled source windows. The preview, this narrative and final checksum/ZIP packaging are supplementary. Existing HWSD files and earlier depth-specific extracts were not overwritten.
