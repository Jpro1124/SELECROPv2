# Folder guide after organization — 2026-11-12

## Dedicated model structure (2026-12-01)

Evaluation report extension (2026-12-03): `reports/model-evaluation/<bundle-content-id>/` contains the generated PNG charts, standalone HTML, metrics CSV/JSON and ZIP; see its root README. `scripts/generate_model_reports.py` creates reports from sealed metrics without retraining. `selecrop/services/model_report_service.py` validates reports/downloads; `templates/model_evaluation.html` serves the in-app viewer. These derived files are separate from immutable research/model runs.

Current extension: `models/provisional/mati-current-v2/` holds the real-data provisional criteria, Ube RF pipeline and evaluation/source metadata. `research/runs/mati-250m-provisional-analysis-v2/` holds its full labeled CSV and algorithm comparison. These are separate from mock artifacts and final reviewed models; see PROVISIONAL_MODELING_2026-12-02.md.

```text
models/
  README.md
  mock/
    README.md
    crop_models.json       # three temporary simulated crop placeholders
  trained/
    README.md              # reserved; no final trained models exist yet
selecrop/models/
  __init__.py
  mock.py                  # artifact loading, validation and prediction
research/pipeline/         # offline preparation, labels, training and evaluation
research/runs/             # immutable local generated research outputs
```

Model request/provider orchestration remains in `selecrop/services/`. The mock artifact content version is unchanged by its move. The deployment inventory includes the new root asset path and recursively includes the model adapter package. See [model guide](../models/README.md). The older organization tree below describes its dated baseline; research is now implemented as documented in DATA_MODELING.md.

## Current texture collection (2026-11-12)

`data/releases/Mati_Environment_OpenLandMap_Texture_2026-11-12/` is the new self-contained active/fresh-default package. Its new texture source lives in `07_Soil_Texture/OpenLandMap_0-30cm_2026-11-12/`. The incoming ZIP/extraction remain in `data/incoming/texture/`; the November 2 package remains unchanged. `scripts/prepare_texture_release.py` prepares a candidate but never imports/activates it. Database backup: `instance/backups/`; prior current audit files: `docs/history/environment-5ddea3ec11aacd9a/`. User-managed `data/old_rasters/` is untouched; optional earlier-kit tests skip when original expected paths are absent. See TEXTURE_UPDATE_2026-11-12.md for exact paths and operations.


```text
SELECROPv2/
├── app.py, start.ps1, requirements*.txt, render.yaml
├── selecrop/
│   ├── __init__.py, config.py, commands.py
│   ├── constants.py, errors.py, validation.py, gis.py
│   ├── routes/       # pages, environmental metadata/location, assessments, map services
│   ├── services/     # environment, criteria expressions, recommendations, overlays, filters, places, providers
│   ├── database/     # registry.py and SQLite schema/access
│   └── data_import/  # environmental/criteria import and manifest/overlap validation
├── templates/        # unchanged Jinja pages
├── static/           # unchanged CSS, JavaScript and icons
├── data/
│   ├── releases/     # complete supplied current package, unchanged
│   ├── crop_requirements/{draft,reviewed,references}/  # documented future workspace
│   └── ...           # earlier kit and criterion references retained at original paths
├── research/{dataset,training,evaluation,models}/     # planned work only
├── instance/         # unchanged live SQLite database, backup and display cache
├── scripts/          # environment audit and recursive deployment preflight
├── tests/{backend,frontend}/
├── docs/             # overview, flow, guide, contracts, decisions and evidence
├── review_trash/     # reversible local review artifacts and checksum inventory
└── tmp/              # disposable verification output
```

The supplied logo remains `selecrop_logo-removebg-preview.png` at the root, served at the existing `/brand/logo.png`. `static/icons.svg` and every UI asset URL remain unchanged. The original manuscript remains a local root reference. `.venv/`, `.git/`, `.github/`, `.python-version`, `.gitignore` and `AGENTS.md` retain their roles. No project-root rename was needed.

## Source migration map

| Earlier path/content | Current home |
| --- | --- |
| `selecrop/__init__.py`: inline defaults | `selecrop/config.py` |
| Inline CLI callbacks | `selecrop/commands.py` |
| Inline page routes | `selecrop/routes/pages.py` |
| Location/criteria/layer metadata routes | `selecrop/routes/environment.py` |
| Profile/assessment route | `selecrop/routes/recommendations.py` |
| Boundary/overlay/place/filter routes | `selecrop/routes/maps.py` |
| `selecrop/registry.py` | `selecrop/database/registry.py` |
| `selecrop/gis.py`: `Environment` coordination | `selecrop/services/environment_service.py` |
| Raw GIS helpers | Retained in `selecrop/gis.py` |
| `selecrop/assessment.py`: response coordinator | `selecrop/services/recommendation_service.py` |
| `assessment.py`: draft-expression checker | `selecrop/services/criteria_service.py` |
| `selecrop/displays.py` | `selecrop/services/overlay_service.py` |
| `selecrop/filters.py` | `selecrop/services/filter_service.py` |
| `selecrop/maps.py` | `selecrop/services/place_search_service.py` |
| `services.py`: error/coordinate validation | `selecrop/errors.py`, `selecrop/validation.py` |
| Shared crop identifiers | `selecrop/constants.py` |
| `services.py`: fictional fixtures | `selecrop/services/mock_provider.py` |
| `services.py`: production guard | `selecrop/services/production_provider.py` |
| `selecrop/import_assets.py` | `selecrop/data_import/environment_import.py` |
| `selecrop/overlap_assets.py` | `selecrop/data_import/manifest_validation.py` |
| `selecrop/criteria.py` | `selecrop/data_import/criteria_import.py` |
| `tests/test_*.py` | `tests/backend/test_*.py` |
| `tests/frontend.test.cjs` | `tests/frontend/frontend.test.cjs` |

`routes/__init__.py` registers the blueprints and supplies the shared collection response. The factory keeps the same `create_app(config=None)` entry point and exports `DEFAULT_ENVIRONMENT_MANIFEST`. Service class/method interfaces used by the app are retained. Import new package paths when writing Python tools; old flat Python module imports have moved. No schema or release migration is required.

`tests/backend/__init__.py` keeps recursive unittest discovery working with `python -m unittest discover -s tests -v`. Use `node --test tests/frontend/frontend.test.cjs`. Deployment inventory now includes nested Python files recursively. New files must be staged by the operator before the optional Git-index preflight can pass; organization does not stage/commit anything.

## Cleanup decisions

See [review guide](../review_trash/README.md) and [per-file inventory](../review_trash/INVENTORY.json). Temporary manuscript extraction/rendering and the loose original outer archive were moved, verified byte-for-byte, and kept recoverable. No source GIS, criteria evidence, database, database backup, package-listed support assets or existing project documentation was deleted. Existing data/audit records retain their original identities; historical references to the old outer archive location document its original receipt path.
