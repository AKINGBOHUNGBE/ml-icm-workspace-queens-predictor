# Final test

**Scored once, on 2026-12-13.** 4,120 homes sold in July–December 2025. The code refuses a second score.

## Score

| Brier (lower is better) | Practice rounds | Final test |
|---|---|---|
| **CatBoost, 7 features** | 0.1836 | **0.1773** |
| Home-type rule | 0.2311 | 0.2329 |
| Always answering the overall share | 0.2478 | 0.2492 |

- ROC AUC: 0.809.
- By month: 0.171, 0.175, 0.180, 0.168, 0.192, 0.179 (July to December).
- **The human's prediction:** "A bit worse". It came out a bit better.

## Why it beat the practice score

- **Most likely:** more to learn from. The final model trained on 3,723 homes, the practice rounds on 1,224 to 3,092.
- **Also possible:** luck, or homes that were easier to predict. We can't tell these apart.
- We didn't change the model after seeing the score.

## Do the two halves look alike?

Share of `1`s: 54.1% in January–June, 53.1% in July–December.

| Feature | PSI | Meaning |
|---|---|---|
| ZIP median price | 0.259 | Over 0.25, so it needs explaining |
| The other six | 0.004 to 0.009 | About the same |

- **Explanation:** local prices rose. The typical ZIP median went from $879,000 to $920,000.
- **Little harm:** the model barely uses this feature, and the score didn't get worse.
- **For serving:** expect this drift warning again as prices move. The homes themselves hardly changed.

## What drives the predictions

| Feature | Brier gets worse by, when scrambled | Average push (SHAP) |
|---|---|---|
| Assessed value vs ZIP | 0.0377 | 0.52 |
| Building size vs ZIP | 0.0124 | 0.33 |
| Lot size vs ZIP | 0.0105 | 0.27 |
| Building class | 0.0062 | 0.27 |
| Building age | 0.0037 | 0.11 |
| ZIP median price | 0.0028 | 0.08 |
| Floor area per home | −0.0003 | 0.05 |

- **It makes sense for Queens:** a bigger, more valuable home for its ZIP is pushed up. Older homes are pushed down a little.
- **Building class:** attached one-family (`A5`) is pushed down most. Three-family (`C0`) is pushed up most.
- **Floor area per home adds nothing here.** We keep it, because dropping it now would mean changing the model after the test.
- **Caution:** assessed value and building size overlap (0.80), so they share credit. SHAP shows what the model did, not what causes a price.

### One home: 19-24 81 Street, 15 June 2025

- **16% chance of selling above the median** ($998,000).
- **Pushed down by:** its small building for the ZIP (−0.66), being attached one-family (−0.63) and its assessed value (−0.28).
- Pushes are on the model's internal scale, not percentage points.

## Were the percentages honest?

- **Yes, mostly.** Homes given about 85% sold above the median 86% of the time. Homes given about 25% did 26% of the time.
- **Weakest spot:** homes given about 55% did so 50% of the time.
- Chart: `workflow/6-final-test/output/explain/calibration.png`

## Package for Assignment 5

In `workflow/6-final-test/output/package/`:

- `model.cbm`: the trained model.
- `model-info.yaml`: version, training dates, PLUTO version, features in order and the 0.5 threshold.
- `features.py`: an exact copy of the Stage 4 feature module.
- `example.json`: one home's raw inputs, features and prediction.

`final/check_package.py` loads only these files and gets the same features and prediction.
