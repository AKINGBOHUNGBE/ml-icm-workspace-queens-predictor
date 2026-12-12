# Design check

**Question:** do the test plan, models, prep, features, tuning and metric fit together?

**Result:** yes, after fixing four gaps.

### What fits

- **Metric and models:** Brier needs probabilities, and both models give them.
- **Metric and class balance:** we don't rebalance, so the probabilities aren't pushed up or down.
- **Test plan and tuning:** Optuna scores each try on the four practice rounds. The locked test (Jul–Dec 2025) stays untouched until stage 6.
- **Models and prep:** logistic regression gets encoding, log, scaling and filled-in blanks. CatBoost needs none of them.
- **Features and request:** every feature comes from the matched PLUTO lot, the sale date and earlier sales.
- **Explaining:** SHAP and permutation work on both models.

### Gaps fixed

| # | Gap | Fix | Where |
|---|---|---|---|
| 1 | Attached or detached had no encoding | Yes/no columns for logistic regression, category for CatBoost | `workflow/3-design/3c-data-prep/output/data-prep.md` → Encoding |
| 2 | No rule for dates our sales files don't cover | Accept 2025 dates only, with a clear message for others | `workflow/3-design/3d-features/output/features.md` → Sale dates we accept |
| 3 | The log was tested on raw sizes, not the features we chose | Log four features: the three compared with the ZIP, and floor area per home | `workflow/3-design/3c-data-prep/output/data-prep.md` → Scaling and skew |
| 4 | The list of 10 common building classes counts sales up to June | Keep the list and note the small peek | `workflow/3-design/3c-data-prep/output/data-prep.md` → Encoding |

### Left for later stages

- **Stage 4:** the pipeline must reproduce the stage 2 counts.
- **Stage 5:** choose the final features and settings, then confirm which inputs to watch for drift.
- **Stage 7:** match addresses written in different ways, such as "81 STREET" and "81ST STREET".
