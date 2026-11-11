# Startup and assessment flow

1. `start.ps1` uses the project virtual environment and runs `app.py`; hosting imports `app:app` through Gunicorn.
2. `create_app()` applies `config.default_config()` plus explicit overrides and initializes `database.registry.Registry` at the existing database path.
3. Only an empty registry in default draft mode automatically validates/imports the configured environmental package. Existing registrations are not replaced on restart.
4. The factory creates environment, overlay, filter, recommendation and place-search services, then registers the route blueprints and local commands.
5. The browser loads the unchanged assessment template and scripts, obtains layer metadata, pins its release, and loads its boundaries and overlay.
6. Map clicks, coordinate entry, place-result selection or permission-triggered GPS select a point. Place text alone may be sent to Photon; typed coordinates/GPS do not go to Photon.
7. `/api/location` validates numerical coordinates and actual Mati membership using the pinned registered boundary. Edge policy is unchanged.
8. `/api/environment` transforms coordinates into each native source CRS and reads rainfall, temperature, elevation, percent slope, pH, texture and drainage. Category codes use registered legends. Missing values remain null with reasons.
9. `/api/assess` returns the same versioned profile plus crop model availability. Complete real profiles show trained-model unavailability; incomplete profiles give all three crops `insufficient_data`. Explicit mocks alone exercise fictional match/fail states.
10. Point/provider/scenario changes invalidate earlier profiles/results. The unchanged browser code aborts requests and rejects stale replies. Browser session selection is convenience only; guest points are never saved as research records.

Independent operations: `/api/filter-search` combines choices by OR within each factor and AND across factors. PNG overlay generation uses source/boundary/style identities; extraction never samples those PNGs. Trusted imports/builds/activation remain Flask CLI commands, with no public mutation routes.

Future research dependency order: reviewed crop criteria and category mappings; reproducible spatial dataset/splits; training/evaluation; validated versioned pipelines; explicit runtime inference integration. No stage is supplied merely by creating its folder.
