# Data prep

**Status:** all 3c choices written.

### Encoding

- **Decision:**

| | Logistic regression | CatBoost |
|---|---|---|
| ZIP | Left out | Kept as a category |
| `bldgclass` | One yes/no column for each of the 10 common classes, plus "other" | Kept as a category |
| `proxcode` (attached or detached) | One yes/no column each for detached, semi-attached and attached | Kept as a category |

  - Common classes (50 or more sales in Jan–Jun): `A1`, `A5`, `B3`, `B2`, `A2`, `B1`, `C0`, `A0`, `S2`, `A9`.
  - **Known peek:** this list counts sales up to June, so the early practice rounds see slightly ahead. We keep it because it only counts sales, never uses the answers, and doesn't touch the locked test.
- **Options considered:**
  - One column per ZIP: 58 columns, many with few sales.
  - Target encoding (replace ZIP with its share of `1`s): the shares are mostly noise, and it can leak the answer.
  - Building class, target encoding: one column, but built from the answers, so it needs careful steps to avoid leaking.
  - Building class, ordinal or label encoding: invents an order that isn't real.
  - Building class, grouped into 4 home types: hides real gaps, such as 24% for `A5` against 51% for `A1`.
- **Why:**
  - The label compares each home with its own ZIP's median, so about half are above it in every ZIP. ZIP alone says almost nothing.
  - Jan–Jun evidence: shares run from 43% to 66% across the 49 ZIPs with 30+ sales, which is no more than chance (chi-square 41.9 on 57 degrees of freedom, all 58 ZIPs).
  - CatBoost can still use ZIP in combinations, such as lot size within a ZIP.
  - Building class does matter: 24% of `A5` against 79% of `C0` are above median.
- **`proxcode`, added in the Stage 3 consistency check:** 3d chose this feature after 3c closed, so it had no encoding.
  - Codes: 1 = detached, 2 = semi-attached, 3 = attached, 0 = not available. A `0` gets a no in all three columns.
  - Using the numbers 1, 2, 3 would tell logistic regression that each step has the same effect. We have no reason to believe that.
  - It still counts as one feature.
- **Cost:** logistic regression gets no direct location. 3d can add it another way.
- **Revisit if:** 3d's location features don't help.

### Scaling and skew

- **Decision:** logistic regression only. Take the log of skewed size and value features, then use `StandardScaler` on every number. CatBoost gets neither.
- **Options considered:**
  - `StandardScaler` alone: changes the ruler, not the shape. Skew stays.
  - `RobustScaler` alone: same problem. Lot area's skew stays at 2.86 and the biggest lot still sits 10.1 steps out.
  - Log, then `RobustScaler`: likely to give nearly the same result, but less common.
- **Why:**
  - Scaling stops the penalty on weights treating features unfairly because of their units.
  - The log stops a few giant lots pulling the weights around.
  - CatBoost only asks "is it bigger than X?", so neither changes its answers.
- **Jan–Jun skew, before and after the log:** lot area 2.86 → 0.38, building area 1.46 → 0.35, assessed value 1.74 → 0.16. The last two ignore zeros.
- **Which features get the log, added in the Stage 3 consistency check:** the line above tested raw sizes, but 3d switched to sizes compared with the ZIP. So we checked the seven number features from 3d (Jan–Jun 2025, blanks skipped):

| Feature | Skew now | After log | Log? |
|---|---|---|---|
| Lot size vs ZIP | 2.82 | 0.11 | Yes |
| Floor area per home | 2.78 | 0.42 | Yes |
| Assessed value vs ZIP | 1.85 | −0.18 | Yes |
| Building size vs ZIP | 1.48 | 0.22 | Yes |
| ZIP median price | 0.55 | 0.17 | No, already mild |
| Floors | −0.21 | −1.13 | No, the log makes it worse |
| Building age | −1.33 | −3.74 | No, the log makes it worse |

  - Building age stays a bit lopsided. Most homes are old and a few are very new, and the log stretches small values out.
  - All seven still go through `StandardScaler`.
- **Normality:** neither model needs bell-shaped features. The log is for skew, not for normality.
- **No peeking:** the average and spread come from each round's training months only.
- **Depends on outliers:** a log can't take `0`. 17 Jan–Jun rows have a building area of `0`.
- **Revisit if:** extreme values still cause trouble after errors are handled.

### Class balance

- **Decision:** do nothing, for both models.
- **Real share (Jan–Jun 2025):** 54.1% `1`, 45.9% `0`. Close to even.
- **Options considered:**
  - SMOTE: invents homes that don't exist.
  - Undersampling: throws away about 300 real sales out of 3,723.
  - Class weights: keeps the data, but pushes the probabilities up or down.
- **Why:**
  - There's no imbalance to fix.
  - All three change the mix the model learns from, so a "70%" may stop meaning 70%. That's what Brier checks.
- **Revisit if:** one class falls to around 10% or less.

### Outliers

- **Decision:** treat impossible values as missing. Keep real extremes.

| Value (Jan–Jun 2025) | Homes | Do |
|---|---|---|
| Building area, year built and units all `0` (PLUTO shows an empty lot) | 17 | Missing |
| Other impossible `0`s, such as lot frontage, lot depth or assessed value | a handful | Missing |
| Lot frontage of 6,348 ft on a 3,360 sq ft lot | 1 | Missing |
| Very large lots, up to 22,620 sq ft | a few | Keep |
| Comparison sales under $100,000 or over $3 million | 127 of 11,310 | Keep |

- **Options considered:** drop the rows, or cap extreme values at a limit.
- **Why:**
  - A building can't have 0 sq ft or be built in year 0. PLUTO uses `0` for unknown.
  - Large lots are real homes, and the log already handles their size for logistic regression.
  - The median barely notices odd prices: removing those 127 moved medians by 0.26% on average and changed 12 of 3,723 labels.
  - Keeping them also follows the assignment's rule.
- **Revisit if:** stage 4 finds other impossible values.

### Missing values

- **Decision:** never drop the row.
  - CatBoost: leave it blank.
  - Logistic regression: fill in the median of the training months. Save that value with the model, so serving uses the same one.
- **Options considered:**
  - Delete the rows: a real seller could ask about a home like that.
  - Fill in the average: a few giant homes pull it up.
  - Also add a yes/no column, "PLUTO shows no building": **the human chose to skip it.** It would be `1` for only 17 of 3,723 homes.
- **Why:**
  - Logistic regression can't take a blank, and CatBoost can.
  - The median is a better "typical" home than the average.
  - Skipping the column keeps the model simpler.
- **Known limit:** logistic regression will see those 17 homes as ordinary ones. All 17 sold above median, so it will probably guess too low for them.
- **Revisit if:** logistic regression does badly on homes PLUTO shows as empty lots.
