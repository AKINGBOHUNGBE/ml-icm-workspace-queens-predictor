# Spec: experiments

**Status:** approved by the human on 2026-12-13.

## Intent

Find the best model for predicting **above median**, using small experiments that each answer one question.

## Comparisons

| # | Run | Changes | Compared with | Versions |
|---|---|---|---|---|
| 0 | Home-type rule (benchmark) | – | Always answering the overall share of `1`s | 1 |
| 1 | Logistic regression, standard settings, 9 features (no ZIP) | The model | Run 0 | 1 |
| 2 | CatBoost, standard settings, 10 features | The model | Run 1 | 1 |
| 3 | CatBoost without ZIP | One feature | Run 2 | 1 |
| 4 | Both models with fewer features | The selection limits: keep 7 or 4, overlap limit 0.9 or 0.7 | Runs 1 and 3 | 4 each |
| 5 | Both models tuned with Optuna | The settings | The same model before tuning | 20 and 50 |

- **Changed on 2026-12-13, with the human's OK:** run 4 was planned for the best model only. The two were within 0.005, so we run it on both.
- Run 5 tunes each model on its best features from runs 1–4.
- Run 2 also adds ZIP, because only CatBoost uses it. Run 3 removes it, so runs 1 and 3 compare the two models on the same features.

## Scope

1. One command runs one config: `run.py <run folder>/config.yaml`.
2. Each `config.yaml` holds the model, features, settings, random seed and the human's prediction, written **before** the run.
3. Each run is scored on the four monthly rounds from `workflow/3-design/3a-test-plan/output/test-plan.md`.
4. Each run saves Brier (average, and for each round), ROC AUC, a calibration plot and feature importance in its `results/` folder.
5. `results.md` gets one row per run, with its gain over the benchmark.

## Keeping it fair

- **Learned from training months only, in every round:** the benchmark's shares, scaling, fill-in values and the ranking of features.
- **The test month is never used to decide when CatBoost stops training.**
- **Same seed and same rounds** for every run.

## How the winner is chosen

- **Lowest average Brier wins.**
- **But simpler wins a near tie:** a more complex choice must improve Brier by at least 0.005 on average and win at least 3 of the 4 rounds. This is the same bar we set for PCA. The 0.005 is our judgement.
- The human makes the final choice.

## Exclusions

- No opening `locked_test.csv`.
- No new features, no PCA and no class weights.
- No final score, model package or API.

## Acceptance checks

| Check | Expected |
|---|---|
| Rows tested in the four rounds | 584, 627, 657, 631 |
| Rows trained on in the four rounds | 1,224, 1,808, 2,435, 3,092 |
| Running a config twice | The same scores |
| The code that loads data | Only reads `develop.csv` |
| Every run | Has a prediction in its config from before it ran |

## Packages

- Already on this laptop: pandas, scikit-learn, PyYAML, matplotlib.
- Need downloading from PyPI, with the human's OK: CatBoost, Optuna and SHAP.
