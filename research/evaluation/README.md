# Model evaluation — reporting implemented, study metrics pending

The training stage writes accuracy, balanced accuracy, positive-class precision, recall, F1 and 2×2 confusion matrices per candidate on validation/test partitions. The positive class is `meets_all`; matrix order is `[fails_one_or_more, meets_all]`, true labels in rows and predictions in columns. Winner selection uses validation balanced accuracy then F1, before test scoring. Class counts and excluded insufficient rows are retained per crop.

Targets reproduce reviewed criteria, not observed crop yield or field success. The sample plan has no exclusion buffer and shares some coarse source cells across partitions; review its manifest before interpreting generalization. The exploratory plots use numeric factors only; category codes are not continuous measurements. No actual study performance metrics exist. Artificial fixture scores are temporary test output and are not agricultural evidence.
