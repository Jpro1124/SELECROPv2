# Model training — implemented, actual crop training gated

`python -m research.pipeline train` consumes a hash-verified reviewed/labeled run. It fits Random Forest, RBF SVM and Gradient Boosting per crop using the same geographic assignment. Numeric scaling and categorical one-hot encoding fit training data only. Required missing data exclude a row for that crop; advisory factors are not model inputs. Both classes must occur in every partition for every crop, otherwise fitting stops without changing the split.

Candidate settings are fixed baselines, not a completed tuning study. RF and SVM use balanced class weights; Gradient Boosting uses balanced training sample weights. Selection uses validation balanced accuracy first and F1 as the tie-break. Test data never select a winner; no test-based refit occurs. See [DATA_MODELING](../../docs/DATA_MODELING.md). Only artificial fixtures have exercised the nine fits and serialization. No real crop model has been trained or activated.
