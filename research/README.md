# Offline data-modeling workspace

The reproducible pipeline is in `pipeline/`. See [workflow, evidence and review gates](../docs/DATA_MODELING.md). `python -m research.pipeline --help` lists prepare, label and train. Use the project virtual environment and `requirements-research.txt`.

The 2026-12-01 preparation produced 905 unlabelled points, geographic partitions, seven aligned/clipped research derivatives, a correlation heatmap and a factor dendrogram in `runs/mati-grid-2026-12-01-v2/`. Run files are local and ignored by Git; manifests contain artifact/source/code hashes. The earlier local run is retained as historical output. These are generated grid points, never guest selections or fictional mock fixtures.

The supplied crop requirements are an unvalidated research draft. Agricultural review, drainage roles/rules and the Heavy clay crosswalk remain unresolved. No actual research labels, crop-trained models, performance results or web model integration are claimed. Candidate training code and artificial engineering tests do not establish agricultural accuracy. The public app retains its six factors; research includes the manuscript's seventh drainage factor separately. Research modules are not imported by Flask. Files here cannot activate inference.
