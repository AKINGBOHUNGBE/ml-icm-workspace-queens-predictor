# ML rules

These never bend. The "why" for each is in `PHILOSOPHY.md` at the step shown.

| # | Rule | Why: PHILOSOPHY.md |
|---|---|---|
| 1 | Start from a user and the decision they make. No user, no model. | Step 1 |
| 2 | One main metric, chosen in stage 1. It decides winners and never changes. Report others beside it. Never accuracy as the main metric. | Step 3 |
| 3 | Judge probabilities, not just classes, unless the user only ever needs a class. | Step 3 |
| 4 | Decide what one row is before choosing features. | Step 4 |
| 5 | Every feature must be buildable from only what a request gives. If it isn't, drop it. | Step 5 |
| 6 | Nothing from after the prediction moment goes into a feature or the label (no leakage). | Steps 5–6 |
| 7 | Every number comes from the real data. An unexplained difference is a bug. | Step 7 |
| 8 | If the past predicts the future, no random split. | Step 8 |
| 9 | The locked test set is chosen in 3a and untouched until stage 6. It's scored once and reported even if it's bad. | Steps 8, 15 |
| 10 | Tuning and cross-validation use development data only. | Step 14 |
| 11 | Run the benchmark first. Report every model's gain over it. | Step 9 |
| 12 | One change per experiment. Write the expected result first. Each run reruns from its `config.yaml`, with results saved beside it. | Step 13 |
| 13 | When results are poor, check the data before adding model complexity. | Step 13 |
| 14 | One feature module, used by both training and serving. A parity test proves they match. | Steps 17–19 |
