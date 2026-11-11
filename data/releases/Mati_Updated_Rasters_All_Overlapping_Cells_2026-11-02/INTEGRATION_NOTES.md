# SELECROP integration - 2026-11-04

The supplied outer ZIP is preserved unchanged at the project root. Files were safely extracted here without changing the supplied manifest, rasters, styles or legends.

The outer archive names the two checksum-listed administrative GeoJSON files with an extra `.json` suffix. Byte hashes match the SHA256SUMS.txt entries. Canonical `.geojson` copies were restored alongside those original `.geojson.json` files; all 81 listed checksums now match. The GeoPackage is the system boundary source.

The application adapts the supplied schema in memory and registers seven factors only. Degree slope remains an alternative, annual climate products are supporting evidence, coverage fractions are geometry helpers, and exact boundary vectors remain supplied supporting assets. No source gap filling or point rescaling is performed.

See docs/updated_package_validation.json, docs/environment_audit.json and docs/TESTING.md in the project root for independent checks and limits.
