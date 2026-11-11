# Mati updated rasters — all overlapping cells — 2 November 2026

This dated release contains seven environmental factors, with slope provided in two alternative units: eight main rasters, forty annual climate rasters (2001–2020), and eight main-layer coverage-fraction rasters. Original project and Drive files are preserved.

Every analytical raster retains available whole source-grid cells with positive-area overlap with the supplied Mati city polygon, even when a cell centre lies outside Mati. Original source NoData remains NoData. This release contains no nearest-cell estimates or spatial gap filling.

## What was updated and verified

The older full-coverage package preserved an original unfilled boundary-overlap reference ZIP. All 79 files covered by that reference's checksum manifest were verified. Its rainfall, terrain and soil source-derived pixels and native grids are reused without numerical alteration; they already follow the requested positive-overlap policy. These layers were not downloaded and recomputed from raw sources again on 2 November.

The 20 annual temperature rasters and the 2001–2020 mean were refreshed from the independently rebuilt original daily tmean data. All 7,305 expected daily steps and complete calendars were checked, and the twenty raw-archive hashes match the earlier provenance records. Source masks are unchanged. Temperatures remain mean annual air temperature averaged across 2001–2020, in degrees Celsius; this is a 20-year period average.

Boundary masks were checked independently on all four native grids. A few extra fringe candidates produced by rasterization were tested with exact polygon intersections and had zero actual overlap; they were correctly excluded. All fifty-six TIFFs were reopened, and the annual/period climate consistency checks passed.

| Main layer | Valid overlapping cells | Original source NoData within overlap | Valid cell centres outside Mati |
|---|---:|---:|---:|
| Soil pH | 10,983 | 1,271 | 354 |
| Soil texture | 928 | 114 | 90 |
| Soil drainage | 928 | 114 | 90 |
| Elevation | 794,818 | 0 | 7,288 |
| Slope (degrees) | 794,818 | 0 | 7,288 |
| Slope (percent) | 794,818 | 0 | 7,288 |
| Annual rainfall | 651 | 104 | 73 |
| Mean annual air temperature | 651 | 104 | 73 |

Counts describe raster cells, including partial edge cells; they are not counts of wholly missing land cells or square kilometres. NoData is not a crop suitability class.

## Using the files

Load the main TIFF in each factor folder, together with the city_boundary layer from 01_Administrative_Boundary/Mati_Boundaries.gpkg. Matching QML styles are supplied for the eight main rasters. Keep the city outline visible. Pixels extending outside the outline are intentional and do not expand the study area.

Generate sample locations inside the actual Mati polygon and check that all required environmental values exist at each point. The eight factors retain different native grids; do not treat them as an already aligned raster stack. Slope degrees and slope percent are alternatives. Soil pH is already in actual pH units and must not be divided by ten again. Soil texture and drainage are categorical codes with companion legend CSVs.

Mati_Coverage_Fraction TIFFs describe the fraction of each native cell covered by Mati, independently of whether the environmental value is missing. They are geometry helpers, not additional predictors. Use appropriate physical area weights for statistics; do not count whole edge pixels as fully inside Mati.

The exact-boundary GeoPackage under 10_Exact_Boundary_Vectors provides climate and HWSD cell/polygon intersections for a clean outline. Missing environmental values remain NULL. Temperature attributes agree with the refreshed temperature raster. Those vector layers are display/geometry alternatives to whole-pixel rasters, not new measurements.

## Sources and processing records

Climate: user-supplied DOST-PAGASA daily NetCDF archives (2001–2020); mean annual rainfall is the average of complete annual daily-rainfall sums, and temperature is the average of complete annual means of daily tmean. Source archive IDs, hashes and calendar records are under 09_Documentation. These are locally calculated derivatives, not newly issued official PAGASA products.

Soils: SoilGrids mean pH predictions, thickness-weighted 0–30 cm; HWSD v2.0 dominant-component texture at D1 0–20 cm and dominant-component drainage. Terrain: FABDEM v1-2 derivatives at 30 m in EPSG:32652, retaining the original buffered slope calculation. Boundary: supplied HDX v03 Mati union of 26 barangays, PH1102509. Underlying source dates and licenses are preserved in the source records; the date in this folder name is the current release date.

FABDEM and its derivatives retain CC BY-NC-SA 4.0 attribution/license. Other source ownership and terms remain with their providers.

The earlier methodology and verification records are preserved in Previous_Release_Documentation_2026-10-15.zip. Current checks are in Release_Validation_2026-11-02.json and Raster_Inventory_and_Coverage_2026-11-02.csv. No crop requirements, labels or trained models were changed.
