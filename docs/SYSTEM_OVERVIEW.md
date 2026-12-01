# SELECROP system overview

## Environmental scope (2026-12-01)

Operational assessments use six factors: rainfall, temperature, elevation, slope, soil pH and soil texture. Registry reads restrict existing releases and draft criteria to these factors; new imports register six factors plus the boundary. All layers, profiles, filters and comparison records use this scope. The dated collection update below records the original texture replacement.

## Active collection update (2026-11-12)

The current collection is environment-2311a822f7761b7c. Only texture changed to the supplied study-derived OpenLandMap v02 0–30 cm grid/dictionary. Other factors/boundary, architecture, API schemas and UI sources remain unchanged. See TEXTURE_UPDATE_2026-11-12.md for the actual candidate/import/build/activation process and scientific limitations.


SELECROP app/design 0.3.0 is a Flask/Jinja and Leaflet application for selected-point environmental screening in Mati City. Real registered environmental extraction is the default. Three crop cards cover cacao, Robusta coffee and ube; validated trained inference remains unavailable. Source organization does not change scientific status or API version.

```mermaid
flowchart LR
    Browser[Browser: templates and static assets] --> Routes[HTTP route blueprints]
    Routes --> Services[Application services]
    Services --> Registry[SQLite registry]
    Services --> GIS[Native GIS readers]
    GIS --> Sources[Registered GeoTIFF and GeoPackage sources]
    CLI[Trusted local CLI commands] --> Imports[Asset and draft-reference validation]
    Imports --> Registry
```

`app.py` calls the `create_app()` factory. `selecrop/config.py` defines project-root-based defaults; the factory connects the registry, wires services and registers routes/commands. Route modules obtain per-application service instances through `current_app.extensions`, preserving separate application/test configurations. The existing `logo` endpoint and all public URL/method pairs remain available. Other internal Flask endpoint names are namespaced by blueprint.

SQLite stores release/layer identity, criteria references and display metadata, with account/history/model scaffolding. Numerical source rasters and boundary geometry stay in their original files. Existing databases retain their active release and all historical source paths. JSON manifests are import inputs rather than live editable configuration.

Point extraction reads original containing cells in each native CRS without interpolation. Display PNGs are separate EPSG:3857 derivatives. Filters use native-cell samples at map-pixel centres; their highlights are not crop recommendations or area measurements. Null values carry reasons; valid zero is retained. Any missing shared factor makes all three crops insufficient. Complete real profiles report model configuration pending. Explicit mocks remain simulated and production remains blocked.

Templates, CSS, browser JavaScript, icons and the supplied logo retain their original paths and bytes. New research and crop-requirements directories contain status/instruction READMEs only. They are not automatically scanned or loaded. See [system flow](SYSTEM_FLOW.md), [folder guide](FOLDER_GUIDE.md), [API contract](API.md), and [version register](DATA_AND_MODEL_VERSIONS.md).
