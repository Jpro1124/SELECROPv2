# Candidate models — export implemented, activation unavailable

App model artifacts are organized separately in top-level [models/](../../models/README.md): temporary placeholders in `models/mock/` and reserved final artifacts in `models/trained/`. Model adapters live in `selecrop/models/`. Candidate research outputs still remain inside their sealed runs; their placement is not an activation step.

After reviewed training, each run saves nine candidate joblib pipelines and three selected pipeline copies, including fitted preprocessing. `evaluation.json` records feature order, settings, metrics and selected hashes; `criteria.json`, `sources.json` and the run manifest preserve target/source context. Only load trusted locally produced joblib files.

No actual crop model artifacts have been produced. The public app does not load research runs. Web integration remains pending reviewed requirements, evaluated artifacts, a reviewed spatial design, schema compatibility checks and an explicitly validated release. A filename, `reviewed` text field or directory placement is not deployment approval. Real recommendations remain unavailable.
