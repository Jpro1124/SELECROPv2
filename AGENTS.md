# Project instructions

- Keep the supplied logo unchanged as a small icon. Use collapsible sidebar navigation: Home, Assess a Location, Criteria & Sources, Help. Header: Location-Based Crop Recommendation.
- Assessment uses a full map, floating Mati search, cancellable place/ZIP card, right-side data panel, permission-triggered My Location, and seven factor overlays. Never fabricate ZIP codes, boundary validation, or spatial datasets. No terrain-basemap selector.
- Use Flask/Jinja, HTML/CSS/JavaScript, Bootstrap, and Leaflet. Preserve reusable design tokens.
- Default to real environmental extraction with draft rules pending (0.3 milestone). Explicit mock mode labels values and results simulated. Never invent approved thresholds, boundary geometry, expert review, metrics, or trained models.
- Required factors: rainfall, temperature, elevation, slope, pH, texture, drainage. Preserve null plus explicit reason for missing values; zero may be valid.
- Exact public states: meets_all, fails_one_or_more, insufficient_data. All missing shared factors make all three crops insufficient. Configuration/service errors are separate.
- Keep demonstrations isolated from operational GIS, criteria, training, and release activation. Production must fail explicitly until assets are validated.
- Public assessments require no account. Do not persist guest points in research logs. Browser session selection is user convenience only.
- Point/scenario changes must clear profiles/results and cancel or reject stale requests. Pin one release for the workflow.
- Run relevant checks and update FEATURES, DESIGN, DECISIONS, PROGRESS, TESTING, and CHANGELOG honestly.
- Do not publish, push, merge, commit, or delegate to parallel agents without authorization. Preserve unrelated work.
