# Files awaiting review

Organized on 2026-11-12. Nothing was permanently deleted. This folder is outside runtime, import, training and release-activation paths. Its dated payload is excluded from Git; this guide and INVENTORY.json can be tracked.

| Location | Contents | Suggested decision |
| --- | --- | --- |
| `2026-11-12/generated/pdfs/manuscript/` | 81 extracted manuscript text pages, page metadata and nine rendered page images | Regenerable review output. Safe to discard after checking that the original root `SELECROP Manuscript.pdf` is retained and no annotations are needed. |
| `2026-11-12/archives/` | Original outer updated-package ZIP | Not needed by Flask. Keep as a source backup unless another verified backup exists. The extracted active release remains in `data/releases/`. |

INVENTORY.json lists all 92 original paths, review paths, byte sizes, SHA256 fingerprints and suggested decisions. Every moved file was verified after moving. To restore, close any program using the file, create the original parent folder if necessary, and move the review file back to its `original` path. Do not overwrite an existing file; compare fingerprints first. Restoring `generated/pdfs/` as a folder to `tmp/pdfs/` restores the entire manuscript extraction.

Files deliberately retained in place:

- All current release files, including annual rasters, coverage fractions, QGIS styles, exact-boundary vectors, aliases and nested archives. The supplied package structure remains intact.
- Earlier `data/rasters/`, `data/alternatives/`, `data/boundaries/`, legends and manifest. Historical registry releases and real-data tests still use them.
- `instance/selecrop.sqlite3`, its pre-update backup, display products, current/historical audits, criterion reference image, and the original manuscript.
- `.venv/`, Git metadata, source code, tests and project instructions.

Other regenerable items you may clean later: Python `__pycache__/` folders, `tmp/reorganization/` verification scratch output, and generated `instance/display/` PNGs. Removing display PNGs causes regeneration on demand. Keep SQLite and original GIS assets. Rebuilding `.venv/` requires reinstalling dependencies and may need internet; keep it for now.

See `docs/FOLDER_GUIDE.md` for the new source layout. Old flat Python modules were relocated into packages, with their working imports and tests updated; they were not copied into this review folder as competing runnable implementations.
