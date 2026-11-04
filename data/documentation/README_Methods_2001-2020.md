# Mati City final research datasets

Updated 7 October 2026. This version uses a common **2001-2020** rainfall and temperature baseline. Original source preparation was completed on 6 October 2026.

The active climate files are in `10_Updated_Climate_2001-2020`. The original `03_Temperature` 1991-2020 product is retained for supplementary comparison. The original root dataset ZIP and original documentation describe the earlier package. Use this updated methods version for the active baseline.

## Scope and boundary

The mask is the union of all **26 HDX barangay polygons** where `adm3_pcode = PH1102509` (City of Mati, Davao Oriental). The barangay codes are unique and all geometries are valid. The union matches the supplied HDX ADM3 city geometry, with numerical round-off only. The source records have `valid_on = 2025-02-13`, version `v03`. Computed city area is approximately 708.80 km² using UTM zone 52N.

The separate `Mati Boundary.shp` in the input folder has OpenStreetMap attributes and a different outline. It was inspected but was not used as the processing mask because the requested administrative source is HDX. All outputs therefore use the same HDX scope. Use `Mati_Boundaries.gpkg` for boundary access: its city and 26 barangay features passed the audit. The original `Mati_Barangays.geojson` export was found to be truncated; do not use that export unless it has been replaced by the verified repaired copy.

## Main files

| Folder | Main dataset | Values and resolution |
|---|---|---|
| 01_Administrative_Boundary | Mati_Boundaries.gpkg | Layers `barangays` (26 features) and `city_boundary` (1 dissolved feature), EPSG:4326 |
| 10_Updated_Climate_2001-2020 | Mati_Mean_Annual_Rainfall_2001-2020_mm.tif | Mean annual rainfall, mm/year; source 0.01° grid, EPSG:4326 |
| 10_Updated_Climate_2001-2020 | Mati_Mean_Annual_Temperature_2001-2020_C.tif | Mean annual air temperature, °C; source 0.01° grid, EPSG:4326 |
| 04_Elevation | Mati_Elevation_FABDEM_30m_UTM52N.tif | Elevation in metres; 30 m, EPSG:32652 |
| 05_Slope | Mati_Slope_Degrees_FABDEM_30m_UTM52N.tif | Slope in degrees; 30 m, EPSG:32652 |
| 05_Slope | Mati_Slope_Percent_FABDEM_30m_UTM52N.tif | Slope in percent; same grid as degree slope and elevation |
| 06_Soil_pH | Mati_pH_H2O_0-30cm_SoilGrids250m.tif | Estimated depth-weighted pH in water; actual pH units, 250 m native Homolosine grid |
| 07_Soil_Texture | Mati_Soil_Texture_HWSD2_D1_0-20cm.tif | USDA texture class codes; HWSD D1 = 0-20 cm; native 30 arc-second grid, EPSG:4326 |
| 08_Soil_Drainage | Mati_Soil_Drainage_HWSD2.tif | Drainage class codes; dominant HWSD soil component; same grid as texture |
| 09_Documentation | Methods, legends, source inventory and validation | Processing and quality records |

Rainfall `Annual_Years` contains 20 yearly totals. The original temperature `Annual_Years` archive contains 30 yearly means for 1991-2020; **only the 20 years 2001-2020 contribute to the updated main temperature raster**. These preserve the requested individual years alongside the period summaries. No daily national data or unclipped source raster is included in this final folder. In the Drive folder, the individual yearly rasters are packaged as `Annual_Years.zip` within each climate folder. The complete dataset ZIP contains them as unpacked `Annual_Years` subfolders.

## Raster clipping and NoData

Raster containers have rectangular extents. Every cell whose **centre is outside the Mati polygon** is NoData, including cells within the rectangular bounding box but outside the city. Edge-cell footprints can cross the line because raster cells cannot be cut into partial cells. All raster checks found zero valid cell centres outside Mati.

Continuous layers use NoData `-9999`. HWSD categorical layers use NoData `0`. Original source gaps are retained and are never assigned invented values. SoilGrids masks some land-cover types, including water and urban areas, so some NoData can remain inside the city. The validation table reports these gaps. The audit confirmed 752 missing pH cells among 11,381 city grid-cell centres (6.61%), plus one missing cell among 839 centres in each HWSD categorical layer. These source gaps remain NoData. An application should return insufficient data where a required factor is unavailable. Valid zero elevations and zero slopes are retained.

The grids preserve the useful source resolution: rainfall and temperature 0.01° (about 1.1 km); HWSD 30 arc-seconds (about 0.9 km); pH 250 m; terrain 30 m. QGIS can display their differing CRSs together. They are not a single aligned raster stack. If performing a cell-by-cell overlay later, choose an explicit common grid; use nearest-neighbour for texture and drainage, and an appropriate continuous-variable resampler for the other layers. A finer output grid does not create finer source information.

## Rainfall: 2001-2020

The 20 ZIP archives contain daily NetCDF `precip`, labelled mm, on a 0.01° WGS84 grid. Only the spatial window around Mati was read for aggregation. Each year was checked for its calendar year, 365/366 expected daily steps, and unique dates.

For each valid source grid cell:

`Annual rainfall(year) = sum of all daily rainfall values in that year`

`Mean annual rainfall(2001-2020) = sum of the 20 annual totals / 20`

Annual sums require every expected daily observation. The period raster requires all 20 valid annual totals. Missing daily data are not treated as zero, and no annual total is inferred from an incomplete year. The city mask is applied without spatial interpolation or changing the source grid.

## Temperature: 2001-2020

The active raster is mean air temperature, not soil temperature. It was recalculated from the 20 prepared yearly `tmean` rasters for 2001 through 2020. The original source data are daily temperature in degC, described as merged station-reanalysis mean temperature. The earlier processing records report complete calendar-year coverage, expected 365/366 daily steps and unique dates.

`Annual mean temperature(year) = sum of daily mean temperatures / days in that year`

`Mean annual temperature(2001-2020) = sum of the 20 annual means / 20`

Each year receives equal weight; leap years use 366 daily values for their own annual mean. The updated period raster requires a valid annual mean in all 20 years. No missing values are converted to zero. The update used Float64 arithmetic and wrote Float32 values, preserving the native grid, units and Mati mask without spatial interpolation.

The new raster contains 578 valid city grid cells and no missing cells inside the city mask. The range is **24.183268 to 28.011368 degrees Celsius**. Its unweighted average across valid city grid cells is **26.526794 degrees Celsius**; this is not an exact polygon-area-weighted city mean. All 20 yearly grids and masks were checked, and the maximum Float32 rounding difference is less than 0.000001 degrees Celsius. The uploaded temperature file was downloaded and confirmed to match the validated local file byte for byte.

This update independently verifies the aggregation of prepared yearly rasters. It does not independently reprocess every original daily NetCDF. The 1991-2020 temperature raster remains a supplementary product; it is not the temperature input for the common 2001-2020 baseline.

Both active climate layers are **20-year historical period averages**, not standard 30-year climatological normals. Annual totals and annual means remain available for year-by-year analysis.

## Elevation and slope

The source is FABDEM v1-2. The N06E126 and N07E126 tiles were mosaicked around the city. Elevation was resampled bilinearly from the source 1 arc-second grid to a **30 m metric grid in WGS84 / UTM zone 52N (EPSG:32652)**. Heights remain in metres.

Slope was calculated before applying the final city mask, using terrain in a 600 m buffer. This prevents the administrative border from acting as an artificial elevation edge. Horn's 3×3 weighted finite-difference method was used. Both horizontal distance and elevation are in metres.

For a 3×3 elevation neighbourhood `z1 z2 z3 / z4 z5 z6 / z7 z8 z9`:

`dx = ((z3 + 2*z6 + z9) - (z1 + 2*z4 + z7)) / (8*30)`

`dy = ((z1 + 2*z2 + z3) - (z7 + 2*z8 + z9)) / (8*30)`

`Slope degrees = atan(sqrt(dx² + dy²)) * 180 / pi`

`Slope percent = 100 * tan(slope degrees * pi / 180)`

Missing terrain neighbourhoods remain NoData. Degree slope, percent slope and elevation have matching transforms, dimensions and CRS. No slope suitability classes were imposed; apply the classification prescribed by your research method.

## Soil pH: 0-30 cm

The input rasters are the SoilGrids **mean prediction** layers for 0-5, 5-15 and 15-30 cm. They were confirmed to be one-band Int16 numeric data, with identical 250 m grids and NoData `-32768`. Their stored values are pH × 10.

Let `R05`, `R515`, `R1530` denote the stored raster values. First decode pH:

`pH05 = R05 / 10`, `pH515 = R515 / 10`, `pH1530 = R1530 / 10`.

Apply the thickness weights 5, 10 and 15 cm:

`pH(0-30) = (5*pH05 + 10*pH515 + 15*pH1530) / 30`

Combining decoding and weighting gives the exact processing formula:

**`pH(0-30) = (5*R05 + 10*R515 + 15*R1530) / 300`**

No intermediate rounding was used. Calculation used floating-point values, and the final raster is Float32 in actual pH units. **Do not divide the finished raster by 10 again.** A final value of 5.3 means pH 5.3. A cell is valid only if all three input depths have valid data. The result is a thickness-weighted arithmetic estimate of predicted pH, not a laboratory measurement of a physically mixed 0-30 cm sample.

Worked example from a retained pixel (row 17, column 65, zero-based indices in the clipped raster):

`R05 = 49; R515 = 50; R1530 = 51`

`(5×49 + 10×50 + 15×51) / 300 = 5.033333`

## HWSD texture and drainage

The Philippine rasters already encode the dominant soil component (`SEQUENCE=1`) from HWSD v2.0. They were clipped without interpolation or changing their category codes. The source pixel grid was preserved. The texture dataset covers **D1, 0-20 cm**; it is not a 0-30 cm texture dataset. Drainage is a soil-component property and does not represent a separate 0-30 cm raster interval.

Categories present in Mati:

| Factor | Code | Class |
|---|---|---|
| Texture | 5 | Clay loam |
| Texture | 9 | Loam |
| Texture | 10 | Sandy clay loam |
| Drainage | 4 | Moderately well drained |
| Drainage | 6 | Poorly drained |

The legend CSV files retain all source class definitions and flag which classes occur in Mati. The adjacent QML files supply QGIS category colours. Categories were not averaged or renumbered. Dominant-component mapping does not show every minor soil component within a HWSD mapping unit.

## Open the datasets in QGIS

1. Download the folder or extract the ZIP.
2. Drag `01_Administrative_Boundary/Mati_Boundaries.gpkg` into QGIS and select both layers. Put `barangays` above the rasters. Label it with `adm4_name` to see the 26 barangay names. The CSV lists names and codes separately.
3. Add the main TIFF from each thematic folder. Soil class styles can be loaded from the matching QML if QGIS does not load them automatically. For continuous rasters use Singleband pseudocolor.
4. Choose the degree or percent slope file according to your research criteria. The units are different.
5. Use both period rainfall and temperature TIFFs from `10_Updated_Climate_2001-2020` for the common 2001-2020 baseline. The `Annual_Years` subfolders are for year-by-year analysis.

## Audit and references

The updated documentation folder contains this methods PDF, the overview PNG, the methods Markdown file, `raster_validation_2001-2020.csv`, `climate_completeness_2001-2020.csv`, `climate_source_metadata_2001-2020.json`, `Processing_Scripts_2001-2020.zip` and `SHA256SUMS_2001-2020.txt`. The raster table covers 48 active rasters: 40 annual climate files, two period summaries and six terrain/soil files. The overview is a display figure; use the GeoTIFFs for analysis. The updated checksum file uses paths relative to the final dataset root and covers the active climate files plus this documentation version. It does not claim to replace the original full-package checksum list.

The original `source_inventory.csv` lists every data file in the seven source folders, its original name, Drive ID, size, date and URL. The updated climate metadata and completeness files select the 40 source-year records for rainfall and temperature in 2001-2020, without asserting a new daily-data audit. The original 50 source-year records remain in the original documentation. `raster_validation_2001-2020.csv` gives the active CRS, resolution, values and city-coverage checks. Category-code means are left blank because averaging class codes has no physical meaning.

Official documentation:

- SoilGrids property units, depth intervals, mean predictions and soil mask: https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html
- PAGASA CliMap v2.0 daily climate data: https://www.pagasa.dost.gov.ph/climate/climate-change/dynamic-downscaling/climap-v2
- GDAL terrain and Horn slope documentation: https://gdal.org/en/stable/programs/gdaldem.html
- HDX Philippines administrative boundaries: https://data.humdata.org/dataset/cod-ab-phl

FABDEM source metadata specifies **CC BY-NC-SA 4.0** for non-commercial use. Its elevation and slope derivatives retain that attribution and licence. Source data ownership and licences remain with their respective providers.
