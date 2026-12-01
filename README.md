# SELECROP

## Provisional real-data analysis (2026-12-02)

Current supplied requirements now drive real provisional checks and available rule-agreement models. The labeled CSV has 12,178 Mati locations. Ube has a selected Random Forest; Cacao/Robusta lack both classes across geographic partitions and have no selected model. Agricultural review is pending and production remains blocked. See [dataset, comparisons and usage](docs/PROVISIONAL_MODELING_2026-12-02.md). Restart Flask to load the updated real-profile workflow.

## Model folders (2026-12-01)

Model artifacts are separate under [`models/`](models/README.md): current simulated placeholders in `models/mock/`, and a reserved `models/trained/` folder for future validated pipelines. Loading/prediction code lives in `selecrop/models/`; offline preparation/training/evaluation stays in `research/pipeline/`. The app's explicit mock mode uses the relocated artifact; actual trained inference remains unavailable. Restart Flask after loading the reorganized modules.

## Current environmental scope (2026-12-01)

Assessments use **six factors: rainfall, temperature, elevation, slope, soil pH and soil texture**. Soil drainage is excluded from the application, including existing pinned releases. Fresh imports select six factors from the supplied packages and generate a distinct release ID; original source bundles and their checksums remain intact. Dated source/update records describe their original scope. Restart Flask and reload the browser to load the updated code.

## Active texture update (2026-11-12)

The existing local collection is `environment-2311a822f7761b7c`, package `Mati_Environment_OpenLandMap_Texture_2026-11-12`. It uses supplied study-derived OpenLandMap v02 **0–30 cm** texture with its own dictionary; the five other operational factors and boundary retain their source values. [Exact steps, assumptions, files and rollback](docs/TEXTURE_UPDATE_2026-11-12.md). Current package checks: 110 hashes, 111 required files, 22.90 MiB. Old sources remain intact; reload the map to use the new pinned release. Final reviewed models remain unavailable; local provisional models are documented above.


## Source organization (2026-11-12)

Start with [system overview](docs/SYSTEM_OVERVIEW.md), [end-to-end flow](docs/SYSTEM_FLOW.md) and [folder/migration guide](docs/FOLDER_GUIDE.md). Backend logic is grouped under `selecrop/routes`, `services`, `database` and `data_import`. Tests live in `tests/backend` and `tests/frontend`; use `node --test tests/frontend/frontend.test.cjs`. Existing startup commands, URLs and UI remain the same. Restart a running Flask process to load the new modules.

[Review folder](review_trash/README.md) and [inventory](review_trash/INVENTORY.json) explain the 92 recoverable manuscript/outer-archive moves and deletion suggestions. The original loose ZIP now resides in `review_trash/2026-11-12/archives/`; the complete extracted package and historical sources remain in place. New research/criteria directories contain planned-work instructions, with trained recommendations still unavailable.


Location-Based Crop Recommendation for Mati City. App/design **0.3.0** integrates the supplied kit into Flask, Leaflet and SQLite. Real environmental extraction is the default. Crop criteria are being prepared as draft references for a future training dataset; trained models are unavailable.

To develop locally while a tested demo is hosted, follow [Develop and deploy with GitHub and Render](docs/DEVELOP_AND_DEPLOY.md). Deployment/CI files are prepared; publishing the repository and creating the Render service still require the account steps in that guide.

## Run locally (PowerShell)

From this project directory:

~~~powershell
.\start.ps1
~~~

The launcher creates `.venv` if needed, installs the pinned requirements, and runs with the project Python from the correct directory. If script execution is restricted, use `powershell -NoProfile -ExecutionPolicy Bypass -File .\start.ps1`. Alternatively run `.\.venv\Scripts\python.exe app.py` with the existing environment. Open http://127.0.0.1:5000/assess. Read-only Environmental Data is at http://127.0.0.1:5000/admin/environment. The development server binds to loopback.

The new current collection is under `data/releases/Mati_Environment_OpenLandMap_Texture_2026-11-12/`. Fresh databases validate/import this manifest. The current database explicitly selects `environment-2311a822f7761b7c`. The November 2 package remains intact under its original directory and is still addressable by its release ID. First-run checks use disposable databases/caches. Dependency installation, map tiles and CDN libraries may require internet.

A fresh database imports the manifest once. Existing databases use their registered release; JSON changes never edit live settings. Missing/inconsistent assets report unavailable status without switching to simulated data.

## What works

The compact logo, collapsible sidebar, full-map workspace, floating Mati search, place/ZIP card, right data panel/mobile bottom sheet and My Location remain. Actual city/barangay outlines appear above one initially active rainfall overlay. Choose one of six factors, adjust opacity, or independently hide outlines/marker. Legends show actual environmental ranges/classes and No Data. The floating Legend toggle starts enabled; hide/show it independently of the overlay. The Selected Location card and profile both offer Recommend Crops, which opens model availability after validating the point and loading its profile. Display breaks are never crop requirements.

Selecting a point checks city membership on the server. Exact boundary edges are included; shared barangay edges select the lowest code. Latitude/longitude are named JSON fields; transformations use longitude/x first. Each factor is read from its original containing cell in its own CRS, without interpolation. Values retain native precision, units and grid resolutions. Zero elevation/slope are valid; source NoData and unmapped categories stay nullable. Both climate layers use 2001–2020; slope is percent; pH is already decoded and is not rescaled.

Real assessments use the locally selected provisional criteria/model bundle when configured. Direct six-factor rule checks and classifier predictions are shown separately; the current selected Ube model measures rule agreement, while Cacao and Robusta lack enough spatially distributed passing examples. All requirements remain unvalidated. Without a selected provisional bundle, real mode reports final model availability. Shared missing data yield Insufficient Data for every crop. Mock mode remains a separate simulated workflow; production remains disabled.

## Data and management

instance/selecrop.sqlite3 is the only live registry, with separate tables for releases/layers, display products, accounts, criteria, saved assessments and model records. Accounts/history are not exposed; guest points are never saved to SQLite or research logs. Tab session storage remembers selection only. No public web mutations exist; authenticated web administration remains unfinished. Trusted local operators manage imports through Flask CLI:

~~~powershell
.\.venv\Scripts\python.exe -m flask --app app import-environment data/releases/Mati_Environment_OpenLandMap_Texture_2026-11-12/layer_registry.json
.\.venv\Scripts\python.exe -m flask --app app activate-environment <printed-release-id>
.\.venv\Scripts\python.exe -m flask --app app build-displays
~~~

Import without activation creates a candidate; --activate explicitly activates on import. Old records remain addressable by release_id. Keep old source directories intact: database metadata is not a raster backup, and replacing originals fails checksum verification. Public APIs expose safe metadata, never filesystem paths or arbitrary file selectors. The original logo, GeoPackage, TIFFs, ZIP and kit manifest/legends are unchanged.

PNG derivatives are reprojected to EPSG:3857 on a 654×2048 grid for this city extent, bounded using inverse projected corners for Leaflet imageOverlay. Continuous display resampling is bilinear with a nearest validity mask; categorical resampling is nearest neighbour. Outside is transparent; missing cells within the boundary are grey. Display resolution does not improve coarse source resolution. Extraction never reads PNGs. Cache keys contain source checksum, boundary checksum and style version.

Draft criteria import is optional and local:

~~~powershell
.\.venv\Scripts\python.exe -m flask --app app import-draft-criteria path/to/draft.json --activate
~~~

See [draft format](docs/CRITERIA_FORMAT.md). No crop thresholds or agricultural approval were supplied in the kit.

## Verify

~~~powershell
.\.venv\Scripts\python.exe -m scripts.verify_environment
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --check static/js/assessment.js
node --check static/js/navigation.js
node --test tests/frontend/frontend.test.cjs
~~~

The original Methods pH reference location matches its worked calculation; row/column indices are recomputed in the updated raster window. Actual zero cells, missing pH, categories, boundary/CRS checks, PNG alignment/alpha, release pinning and stale interactions were checked. See [verification](docs/TESTING.md), [audit](docs/environment_audit.json), [raw-cell references](docs/gis_reference.json) and [API](docs/API.md). Live map/CDN behavior and visual desktop/mobile layout remain unverified. QGIS validation is not claimed.

Leaflet, Bootstrap/fonts and attributed OpenStreetMap tiles need internet. Coordinate entry/backend extraction remain usable if the map library fails. Explicit Photon search sends query text and a fixed Mati bias, preserves nullable ZIP codes, filters address labels, caches 128 queries/24 hours and throttles uncached requests to one/second in this local process. Search labels do not replace boundary validation. My Location asks permission only on click; coordinates are not sent to Photon. Multi-worker deployment requires shared throttling or a dedicated search provider.

Dataset licences/citations remain in data/documentation/README_Methods_2001-2020.md, including FABDEM CC BY-NC-SA 4.0. This milestone is local and has not been published or deployed.
#   S E L E C R O P v 2  
 