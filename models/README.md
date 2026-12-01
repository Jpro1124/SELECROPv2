# Model artifacts

The current real-data provisional analysis is in [`provisional/`](provisional/README.md): real Mati samples, unvalidated user rules, spatial holdouts and available fitted rule-agreement models. This is distinct from synthetic mock training and from future reviewed/validated final models.

For actual fitting and export of temporary demo pipelines, follow [Train mock models](../docs/TRAIN_MOCK_MODELS.md). Generated synthetic-only estimators live under `models/mock/generated/`; final scientific pipelines remain separate.

| Folder | Contents | Used by the app |
| --- | --- | --- |
| `mock/` | Versioned fictional placeholder definitions in `crop_models.json` | Explicit simulated mock mode only |
| `trained/` | Reserved for future selected and validated crop pipelines; currently documentation only | No trained inference is active |

Model loading and prediction code lives in `selecrop/models/`. Request orchestration stays in `selecrop/services/`. Dataset preparation, training and evaluation code stays in `research/pipeline/`; generated candidate files remain in their immutable `research/runs/` folders with provenance. Do not move those files out of a sealed research run merely to activate a model.

Directory placement does not register or activate a model. Final artifacts need reviewed criteria, validated source/feature definitions and evaluation evidence before a separate explicit integration. See [research workflow](../docs/DATA_MODELING.md).
