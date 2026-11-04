# Draft dataset-reference criteria import

Run flask --app app import-draft-criteria FILE --activate locally. These are draft references for future dataset generation, not operational recommendation rules. No dataset generation, training, web mutation or approval is implied. Omit --activate to retain a candidate version. Imported versions are immutable; use a new ID for changes.

Required JSON: {"version":"your-draft-version","status":"draft","rules":[...]}. Each entry has crop (cacao/robusta/ube), factor (rainfall/temperature/elevation/slope/ph/texture/drainage), rule and nonempty citation. No duplicate crop/factor pair. Omit unfinished reference expressions. Real recommendations remain model configuration pending regardless of the supplied criteria. Never derive numerical requirements from an interface example.

Continuous rule forms use exact registered units, explicit numbers and explicit inclusivity:

- {"unit":"<registered unit>","operator":"between","minimum":<number>,"maximum":<number>,"include_minimum":true,"include_maximum":false}
- {"unit":"<registered unit>","operator":"at_least","value":<number>,"inclusive":true}
- {"unit":"<registered unit>","operator":"at_most","value":<number>,"inclusive":false}

Categorical form: {"unit":"<registered unit>","operator":"allowed_categories","value_kind":"code","values":[<supplied legend codes>]}. Use registered CSV codes. Primary slope is percent; degree thresholds must not be imported as percent rules. Wrong units, malformed bounds and unknown categories are rejected.

This document supplies no crop requirements. Tests create equality rules only in a temporary engineering database; they are never imported into the application database or presented as agricultural criteria.

All references remain awaiting agricultural review. The --activate flag selects the default reference version only; it does not activate crop recommendations or a trained model. Expressions are validated on import but are not compared with guest profiles for recommendation. No training records, labels, model architecture, metrics, or inference outputs have been invented.
