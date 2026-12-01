# Temporary mock crop models

You can now also **train demo classifiers** with `python -m scripts.train_mock_models --output models/mock/generated/NEW_VERSION`. See [training commands and app configuration](../../docs/TRAIN_MOCK_MODELS.md). The trained synthetic bundle is an optional mock implementation; the original JSON placeholder below remains the default. These two types have different `trained` metadata but both are simulated and agriculturally unvalidated.

`crop_models.json` is the placeholder artifact loaded by `selecrop/models/mock.py`. It contains three deterministic fixture models: Cacao, Robusta coffee and Ube. The shared version includes a SHA256 content suffix, so editing the file invalidates a pinned mock profile.

These models are **simulated and not trained**. Fictional equality checks demonstrate multiple matches, no matches and missing-data handling. There are no adopted crop thresholds, learned parameters, accuracy metrics or confidence scores. Inputs come only from the isolated `MockProvider` fixtures, never real GIS extraction or the 905-point research dataset.

To use: Assess a Location → Filter search → Data mode → **Temporary mock model · Simulated**, then choose a scenario and select a point inside Mati. Choose Recommend Crops to load a mock profile and generate the three simulated predictions. Map overlays and city membership remain real. Default real-profile mode awaits final trained models; production remains blocked.

Each model returns `available: true`, `simulated: true`, `trained: false`, its version and a prediction using the existing public states. Missing required values produce `insufficient_data` and a null prediction. Missing/malformed artifacts produce a separate `mock_model_unavailable` service error. Public requests never write models, research samples or guest coordinates.

Final trained pipelines belong to the reviewed workflow in `docs/DATA_MODELING.md`. These JSON models cannot activate that workflow.
