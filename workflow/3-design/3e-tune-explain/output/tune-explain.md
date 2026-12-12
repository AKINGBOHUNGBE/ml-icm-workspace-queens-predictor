# Tune and explain

### Tuning method

- **Decision:** Optuna for both models. Each try is scored by its average Brier over the four practice rounds (`workflow/3-design/3a-test-plan/output/test-plan.md`).
- **Options considered:**
  - Grid search: tries every combination, so it gets slow quickly with CatBoost's settings.
  - Random search: simple, but doesn't learn from earlier tries.
- **Why:**
  - It uses earlier scores to choose the next settings, so fewer tries are wasted.
  - One tool works for both models, so they're tuned the same way.
- **Starting points (our judgement, not from the data):**

| Model | Settings to search | Tries | Training runs (tries × 4 rounds) |
|---|---|---|---|
| Logistic regression | Penalty strength and type | 20 | 80 |
| CatBoost | Number of trees, depth, learning speed, penalty | 50 | 200 |

- **When to add tries:** plot the best score after each try. If it's still improving at the end, add more. This doesn't need a return to Stage 3.
- **No peeking:** tuning uses January–June 2025 only, never the locked July–December test.
- **Revisit if:** one training run is too slow on the laptop. Time one first.

### Explanation method

- **Decision:** SHAP to explain one home's prediction to the seller. Permutation to check which features the finished model needs overall, measured in Brier.
- **Options considered:**
  - Coefficients: easy to read, but only logistic regression has them.
  - Gain: only for CatBoost, and it can't explain one home. It stays as the feature selection tool (`workflow/3-design/3d-features/output/features.md`).
- **Why:**
  - A seller who sees 0.78 will ask why. SHAP shows how much each feature pushed their home's answer up or down.
  - Sellers can spot a wrong fact, such as the wrong building size, and trust the number less.
  - Both methods work on either model, so the plan holds whichever one wins.
- **Limits:**
  - SHAP explains what the model did, not what causes a high price.
  - Building size and assessed value overlap (0.80), so they may share the credit, and scrambling one may barely hurt the score.
- **Revisit if:** SHAP is too slow when serving, or the reasons don't make sense to a seller.

### Drift plan

- **Decision:** once the model is serving, watch three things every month, once there are at least 200 homes to check.

| Watch | Numbers | Look into it when |
|---|---|---|
| **Inputs:** assessed value vs ZIP, building size vs ZIP, building class, ZIP median price | PSI against the training data | above 0.1; serious above 0.25 |
| **Answers:** share of homes predicted "above" | Change from its share in testing | it moves more than 10 points |
| **Results:** new sales, once prices are known | Brier | it's no better than the home-type rule |

- **Options considered:** watch only the results. They're the real proof, but they come late, because we have to wait for sales.
- **Why:**
  - Inputs and answers give an early warning. Results show whether the model is really getting worse.
  - The first three inputs had the highest scores alone on Jan–Jun 2025 (`workflow/3-design/3d-features/output/features.md`). ZIP median price scored 0.50, but it moves with the market.
- **The input list is a starting point:** no model has been trained yet. Confirm it after Stage 5, using permutation. Lot size vs ZIP (0.66) is close behind building class (about 0.69, which is flattering).
- **Where the limits come from:** 0.1 and 0.25 are common rules of thumb for PSI. The 10 points and 200 homes are our judgement.
- **A warning means investigate, not retrain automatically.** Rising ZIP prices are normal, and the model may still be fine.
- **Revisit if:** permutation shows the model relies on other features, or we get fewer than 200 homes a month.
