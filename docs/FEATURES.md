# Feature register — app/design 0.3.0

## 2026-11-04 - Manuscript requirement audit

The supplied 81-page manuscript has now been reviewed against the actual code and live registry. See [the detailed gap review](MANUSCRIPT_GAP_ANALYSIS.md) for printed-page references and evidence. The GIS foundation is implemented; reviewed operational matrices/crosswalks, research dataset generation, EDA, spatial partitions, RF/SVM/Gradient Boosting development per crop, selected-model inference, real criteria explanations, authenticated administration and manuscript-level evaluation/deployment remain incomplete.

The manuscript requires model-powered classification and separate direct criteria explanations. The latest model-pending state remains correct while references/models are unfinished, but criteria explanations must be implemented once reviewed matrices exist. Working tables in the manuscript are not agricultural approval. Public registration/history is not required. Ranking/scores in the mockup conflict with the main requirements and must not be treated as an approved feature.

## 2026-11-04 - Legend toggle and model recommendation workflow

The floating Legend button starts enabled on every page load and shows the active overlay legend. Hiding it leaves the overlay, opacity, outlines and point unchanged; the preference survives factor switches within the page. A shared floating stack keeps the legend above the Selected Location card. The card now has a separate Recommend Crops action, and the former View Crop Results profile button is also Recommend Crops.

The card action validates actual city membership, loads the environmental profile when needed, and opens recommendation availability directly. It reuses current results, pins the profile's environmental release/criteria reference, blocks duplicate clicks, and rejects stale responses after point/provider/scenario changes. Outside points and failed profiles cannot continue.

Real mode no longer recommends crops by applying draft criteria. Complete data shows Trained model unavailable; missing shared data still makes all three crops Insufficient Data. Imported criteria are draft references for future training-dataset generation and cannot enable recommendations. Dataset generation, model training and inference remain unimplemented. Mock fixtures remain explicitly simulated and isolated. This revision supersedes the earlier real draft-rule comparison behavior.

## 2026-11-04 - Updated raster release

The supplied November 2 all-overlap ZIP is integrated as `environment-5ddea3ec11aacd9a`. All seven factors use the supplied native analytical TIFFs; percent slope remains primary, degree slope remains an alternative. All 81 checksum entries pass after restoring two checksum-listed GeoJSON filenames from byte-identical `.geojson.json` copies. All 56 TIFFs reopen successfully. Forty annual climate rasters remain supporting evidence, and coverage-fraction rasters remain geometry helpers.

Fresh databases import the new manifest automatically; the existing local database was explicitly activated after validation and all seven display products were built. Historical releases and original rasters remain intact, with a pre-update database backup under `instance/`. New integration tests cover empty-database/cache startup, every overlay, actual HTTP service startup, native values, incomplete profiles, overlap-edge membership, corrupt-package rejection and historical release pinning. `start.ps1` prepares the environment and starts the local server from the project directory. Draft rules/model availability are unchanged.

## 2026-11-02 ? Environmental layer loading repair

Layer availability now ends in a populated list, an explicit empty-registry message, or an unavailable state with Retry. Metadata and boundary requests abort after 15 seconds. Retries retain an already selected environmental release. Trusted re-import repairs relocated asset paths only when existing checksums, status and metadata match the verified import.

UI follow-up: zoom controls now share the bottom-right stack above My Location, including desktop panel and mobile sheet positions.

Authority: supplied project brief, UI instructions and environmental integration request, 2026-10-08. The updated environmental kit is supplied; manuscript, operational crop rules and trained models are not.

| ID | Feature | Status | Acceptance / dependencies |
| --- | --- | --- | --- |
| UI-01 | Small unchanged logo, collapsible sidebar, compact header | Implemented | Desktop icon mode; mobile drawer; accessible labels/focus |
| UI-02 | Home, Criteria & Sources, Help | Implemented | Current real-data provenance and draft/model status |
| AS-01 | Full-map profile/results workspace | Implemented | Place/ZIP card, cancellation, right panel/mobile sheet, seven factors and three crops |
| MAP-01 | Mati place search | Implemented | Explicit Photon requests, nullable ZIP, cache/throttle; real boundary check remains authoritative |
| MAP-02 | My Location | Implemented | Permission only on click; denied/late callbacks preserve selection |
| MAP-03 | One environmental overlay, legend, opacity | Implemented | Seven registered factors, one initially active, no terrain-basemap selector |
| MAP-04 | Actual factor derivatives | Implemented | EPSG:3857 PNGs; continuous bilinear/nearest validity, categorical nearest; NoData grey, outside transparent |
| MAP-05 | Real city/barangay outline and marker controls | Implemented | Independent visibility; outlines/marker above data pane |
| GIS-01 | One city / 26 barangays | Implemented | Validity, names/codes/CSV agreement, exact city/union agreement, hashes |
| GIS-02 | Seven native containing-cell values | Implemented | Each source CRS; no interpolation/rescaling; valid zero, categorical decode and nullable gaps |
| DB-01 | SQLite active layer registry | Implemented | Manifest is import only; paths/metadata/checksums/releases/status; one active DB setting |
| DB-02 | App record tables | Implemented infrastructure | Accounts, criteria, saved assessments, models remain separate; no guest research persistence |
| AS-02 | Mock provider | Implemented | Explicit simulation, deterministic scenarios, no training use |
| AS-03 | Real profile and model readiness | Interim implemented | Actual raster values; recommendations wait for trained inference; draft references do not recommend. Reviewed criteria explanations remain outstanding. |
| SCI-01 | Reviewed crop matrices and label references | Incomplete | Manuscript working Tables 3-4 supplied; finalization, code import, expert review and crop-to-GIS mappings remain outstanding. |
| SCI-02 | Supplied categorical crosswalks | Integrated | CSV checksum/version/code decoding; these are source legends, not crop requirements |
| ML-01 | Evaluated crop models | Blocked | No labels/splits/training/metrics/model activation |
| ADM-01 | Read-only Environmental Data | Implemented | Safe source/unit/version/validation/preview/legend/release membership; local trusted CLI imports/activation |
| ADM-02 | Authenticated web administration | Deferred | No public mutations; roles/CSRF/upload workflow must precede web editing |
| ACC-01 | Optional accounts/history UI | Deferred | Schema present; public assessments remain anonymous |
| UI-03 | Page styling/animations/reduced motion | Implemented | Visual desktop/mobile review still requires connected browser |
| VER-01 | Pinned environmental/criteria versions | Implemented | Old releases retained; originals must stay immutable; pinned absent criteria supported |
| EXP-01 | Exports/printing | Deferred | Not requested in this milestone |

Implementation is separate from verification; see TESTING.md. Real GIS integration is not agricultural/model validation.
