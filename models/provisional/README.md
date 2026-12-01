# Provisional real-data rule-agreement models

Current local bundle: `mati-current-v2/`. It contains the supplied unvalidated criteria, source/evaluation/spatial metadata and the selected Ube Random Forest pipeline. Cacao and Robusta have explicit not-evaluable records, not fabricated model files. No agricultural expert review or production approval is claimed.

See [dataset, comparison and runtime evidence](../../docs/PROVISIONAL_MODELING_2026-12-02.md). The CLI `activate-provisional-models` backs up SQLite and stores the selected local bundle hash/path. Generated version directories are ignored by Git; they are not published automatically. Existing mocks and the reserved final `models/trained/` folder remain separate.
