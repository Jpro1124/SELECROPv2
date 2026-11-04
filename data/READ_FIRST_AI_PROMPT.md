# SELECROP environmental-data preparation and AI integration prompt

Prepared 8 October 2026. This is an implementation guide and a focused follow-up to the SELECROP master prompt. It does not claim that the web system, crop criteria or trained models are complete.

## What to give your AI agent

1. Your existing application folder/repository, if you have started coding.
2. The supplied **SELECROP_Environmental_Starter_Kit.zip**, extracted into a project-accessible folder.
3. Your current manuscript and the SELECROP master prompt, if available.
4. Your draft crop criteria and their references, supplied separately. Identify them as draft and state whether each requirement has a usable numeric rule or category set.
5. A preferred mockup screenshot, if you want the agent to follow a particular layout. The map drawing in a generated mockup is an illustration, not a geographic boundary source.

For a coding agent working on your laptop, place the extracted kit in the project and give its actual relative path, such as `data/environment/`. For an agent in a cloud workspace, upload the ZIP and ask it to extract the contents. A Drive link alone works only if that agent has permission and tools to read it. Ask the agent to report missing/inaccessible files explicitly.

The starter kit contains copies of the existing prepared environmental assets. The main inputs are one boundary GeoPackage and seven rasters. An additional degree-slope raster is included as an alternative, not an eighth environmental factor. Do not include both slope units as separate model features.

## Included data

| Input | What the agent should know |
|---|---|
| `boundaries/Mati_Boundaries.gpkg` | `city_boundary`: one city feature; `barangays`: 26 features. CRS EPSG:4326. Barangay name field: `adm4_name`. |
| Rainfall period raster | Mean annual rainfall, mm/year, **2001–2020**, already aggregated. |
| Temperature period raster | Mean annual air temperature, °C, **2001–2020**, already aggregated. |
| Elevation raster | FABDEM-derived elevation, metres, 30 m projected grid. |
| Percent-slope raster | FABDEM-derived slope in percent; selected as the primary slope in the registry. |
| Soil-pH raster | SoilGrids-derived 0–30 cm thickness-weighted estimate, already in actual pH units. **Do not divide by 10 again.** |
| Texture raster and CSV legend | HWSD D1, **0–20 cm**; category codes, not a continuous measurement. |
| Drainage raster and CSV legend | HWSD soil-component drainage categories; do not describe this as a separate 0–30 cm measurement. |

`layer_registry.json` records paths, units, source descriptions, CRS, resolution, NoData, numerical range summaries, category mappings and hashes. The numerical summaries come from the previously prepared validation records; the receiving agent should check the actual files before using them.

`alternatives/` contains degree slope for criteria that use degrees. It must be explicitly selected or converted using a documented formula if needed. Keep the primary registry and adopted criteria units consistent.

`documentation/` includes the updated methods and validation/source records. These documents may reference annual rasters or original daily archives not included in this small integration kit. The app can start with the period-summary rasters; daily NetCDFs and every annual intermediate are not needed to display layers or extract the seven final factors.

## How to prepare your draft criteria

Provide a spreadsheet, CSV, JSON or readable document with **one row/rule for each crop and factor**. For each rule specify: crop; factor; unit; operator (`between`, `at_least`, `at_most`, `allowed_categories`, etc.); values/categories; whether limits are inclusive; citation/page; status; and any unresolved interpretation.

There are seven factors for each of the three crops. An unfinished rule must remain unfinished. “Approximately” needs an explicitly justified operational interpretation; the agent must not invent an exact-equality rule, tolerance or acceptance range. Do not use existing farmers' crop choices as proof of passing environmental criteria.

Texture/drainage source-code decoding is included. Which decoded classes satisfy a crop's requirements is a separate agricultural crosswalk that needs your reviewed criteria. Do not treat a map legend as that crop crosswalk.

Original datasets should remain unchanged. The agent can prepare display copies and cached tiles in a separate generated folder. Do not force all source rasters to one CRS or resolution just to put them in the same folder. Coordinate transformations can be applied during extraction, and web-display copies can be reprojected separately.

## Copy-ready implementation prompt

Use the following prompt after attaching/extracting the files. Replace the bracketed project path with your actual path.

---

Act as my development collaborator for SELECROP. Apply this environmental-data integration milestone to my existing system. My project location is **[PROJECT PATH OR REPOSITORY]** and my extracted environmental kit is **[KIT PATH]**. Read the current manuscript, project instructions and master prompt if supplied.

**Goal:** integrate actual Mati boundaries and environmental rasters into a clean interactive map and environmental-profile workflow. Manage the collection through one database-backed layer registry. Keep the original GeoPackage/GeoTIFF files intact. Support draft criteria and mock prediction providers while trained models are unfinished.

### A. Inspect and register the files

Read `layer_registry.json`, `documentation/README_Methods_2001-2020.md`, the categorical CSV legends and the actual dataset metadata. Verify file hashes, raster readability, CRS, dimensions, native resolution, units, NoData and coverage. Inspect the boundary GeoPackage layers and geometry validity. Confirm one city feature, 26 barangays and their name/code fields.

Use the supplied updated 2001–2020 period rainfall and temperature rasters. Do not replace them with old 1991–2020 temperature or WorldClim labels. Soil pH is already decoded; do not rescale it again. Primary slope is percent, with degree slope available as an alternative.

Register the boundary and seven factor layers in the application database. Store identifiers, validated server-side paths, source metadata, checksums, version, layer type, units, periods/depths, CRS, NoData, category legend or numeric display settings and active status. The JSON registry is a seed/import manifest; the database becomes the app's active registry. Avoid two conflicting editable sources of truth.

Keep accounts, criteria, saved assessments and model records in the application database. The GeoPackage stores the boundaries and the GeoTIFFs store numerical factors. Do not convert every raster into an all-in-one GeoPackage for this milestone. If any supplied file is unavailable or inconsistent, report it and continue independent interface work with explicit unavailable status.

### B. Display the map, overlays and legends

Use Leaflet and a suitable attributed basemap. Serve validated boundary GeoJSON from the backend. Display the Mati outline and selected marker above environmental overlays. Use actual administrative geometry, never the outline in a mockup image.

Provide a Layers control for rainfall, temperature, elevation, slope, pH, texture and drainage. Use one active environmental overlay initially; retain independent boundary and marker visibility. Add opacity adjustment and a legend that follows the active layer. Removing the overlay removes its legend. If multiple overlays are supported later, clearly identify the visible layer order and associated legends.

Create map-display derivatives as correctly georeferenced raster tiles or an appropriately reprojected overlay. Choose the simplest approach that works at Mati's extent and document it. Preserve numerical source rasters separately. Store generated display products under a checksum/version-based cache path. Never extract scientific values from colored PNGs, RGB tiles or screenshots.

Continuous-factor legends show actual numeric ranges and units; climate legends also show 2001–2020. Derive and document display breaks from valid values, excluding NoData. Display breaks are not crop requirements. Categorical legends decode source codes using the supplied CSVs and show actual present classes. Use nearest-neighbour category reprojection/resampling, never interpolate class codes. Preserve continuous-variable precision and document display resampling.

Show missing areas distinctly within the study boundary and identify No Data in each relevant legend. Outside-city transparency is not a crop-failure category. Add readable source/resolution information. Do not label environmental color ranges as suitable/unsuitable unless an explicitly separate, reviewed crop-assessment layer is developed.

### C. Extract the selected-point profile

Validate longitude/latitude and city membership on the server. Document coordinate order and how edge points are handled. Transform the point into each raster's own CRS before reading its appropriate cell. Use the raw analytical raster and the documented extraction method.

Retrieve all seven factors, including soil drainage. Return a nullable value, unit, availability/missing reason, source/version and decoded label/code where applicable. For continuous rasters the current NoData is -9999; categorical NoData is 0. Read and verify the actual metadata instead of applying a universal missing-value rule. Valid zero elevation or slope must remain valid.

Preserve the native differences in grid resolution. Classify an unmapped category explicitly as unavailable/unmapped rather than guessing its meaning. Show climate, terrain and soil groups in the profile, with missing-factor names and completeness. When the point moves, invalidate old results and prevent stale requests from updating the new selection.

### D. Connect practice assessments correctly

Keep two distinguishable practice providers behind a stable interface:

1. **Mock provider:** deterministic simulated responses for testing interface states.
2. **Draft-rule provider:** compares actual extracted values with supplied operational draft criteria.

Mark mock results as simulated. Mark draft-rule outputs as awaiting agricultural review, and identify whether profile values are real or simulated. Neither provider establishes trained-model performance or agricultural validation. Keep production model activation disabled while those dependencies remain incomplete.

Use the final-shaped response structure: coordinates/location, seven factors, missing list, results for cacao/Robusta/ube, all seven comparisons per crop, limiting factors, all passing crops, mode/provider and asset versions. Preserve the public outcomes Meets All Adopted Criteria, Fails One or More Adopted Criteria and Insufficient Data, with the visible prototype/draft qualifier where applicable.

For complete profiles, operational draft rules can support a draft assessment. If a rule is unfinished, show criteria configuration pending; do not invent a threshold or mark it as missing environmental data. For incomplete profiles, return Insufficient Data for all three crops under the seven-factor method. Do not feed incomplete records into prediction or silently impute them.

Do not create crop ranks, FAO classes, suitability scores, fabricated probabilities or fake accuracy figures. Keep draft-rule evidence separately identifiable from simulated/model predictions. Use the previously documented model/rule disagreement policy as an explicit engineering assumption requiring final research-method confirmation.

### E. Application structure, management and versions

For a new app use Python/Flask, JavaScript/Leaflet and SQLite. Preserve an existing functioning stack. Separate the layer registry, file inspection, boundary checks, point extraction, display generation, criteria checks and prediction provider.

Suggested interfaces: a public layer-metadata endpoint, a boundary endpoint, overlay/tile endpoints and `POST /api/environment`. Return safe public metadata, not arbitrary internal filesystem paths. Users can select only registered layers; a request parameter must not permit reading an arbitrary server file.

Expose the registered collection in an administrator Environmental Data screen with source/unit/version information, preview, validation state, display/legend settings and draft-versus-active release membership. Limit mutations to authenticated administrators; public users remain read-only and can assess without accounts.

Pin a consistent environmental release for extraction, displayed metadata and draft assessment. Keep old releases available for reproducibility as appropriate. A style or legend change must not modify analytical values. Update the feature register, API documentation, design decisions, changelog and progress record for this milestone. Do not overwrite unrelated work or deploy without authorization.

### F. Verify and deliver

Perform meaningful checks: one point matching a verified GIS reference; outside-city rejection; coordinate-order/CRS transformations; a retained zero value; categorical decoding; missing pH or another factor; different overlay/legend selections; map alignment; mobile layout; and stale responses after moving the marker. Use actual reference values or extract them from QGIS; do not invent reference points or expected values.

Report what is implemented, what is prototype-only, what was actually checked, any blockers and the local run instructions. Deliver working integration within the requested milestone, not only a proposed plan. Continue independent work while agricultural criteria/model integration remains blocked.

---

## What you should expect from the agent

A working environmental map with matching legends, an actual seven-factor point profile, one layer-management registry, explicit missing-data handling, clearly identified practice assessment modes, and updated project documentation. This milestone does not require training a fake model, reprocessing all daily climate files or filling source NoData with invented values.
