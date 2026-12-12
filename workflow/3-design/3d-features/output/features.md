# Features

**Status:** all 3d choices written.

### Candidate features

- **Decision:** these 10. They are candidates, and selection may drop some.
- **From a request:** match the address to one PLUTO lot, then read or calculate each feature from that lot and the sale date.

| # | Feature | Source | How it's built from an address and a date | Why | Alone (ROC AUC) |
|---|---|---|---|---|---|
| 1 | Building size vs ZIP | `bldgarea`, `zipcode` | `bldgarea` ÷ the ZIP's typical `bldgarea` | More space than the area's norm usually costs more | 0.75 |
| 2 | Lot size vs ZIP | `lotarea`, `zipcode` | `lotarea` ÷ the ZIP's typical `lotarea` | Land has value, and room to extend | 0.66 |
| 3 | Assessed value vs ZIP | `assesstot`, `zipcode` | `assesstot` ÷ the ZIP's typical `assesstot` | The city's own estimate of worth | 0.77 |
| 4 | Building class | `bldgclass` | Read from the lot | Home types sell very differently | 0.69* |
| 5 | Building age | `yearbuilt`, sale date | Sale year − `yearbuilt` | Newer homes do slightly better | 0.55 |
| 6 | Floors | `numfloors` | Read from the lot | Same area, different layout | 0.57 |
| 7 | Floor area per home | `bldgarea`, `unitsres` | `bldgarea` ÷ `unitsres` | Space for each household | 0.55 |
| 8 | Attached or detached | `proxcode` | Read from the lot | 58% of detached homes are above median, 43% of attached | 0.55 |
| 9 | ZIP median price | Sales files, sale date | Median of eligible sales in the comparison window | Clues may mean different things in cheap and expensive ZIPs | 0.50 |
| 10 | ZIP (CatBoost only) | `zipcode` | Read from the lot | Patterns special to one ZIP | – |

- **Typical** = the median over PLUTO lots in that ZIP with class `A`, `B` or `C0`, ignoring `0`s. No sale prices are involved.
- **Alone** = Jan–Jun 2025 only. 0.50 is useless. Direction is ignored, so 0.45 is shown as 0.55.
- *Measured on the same sales it came from, so it's a bit flattering.
- **Options considered:**
  - Raw building area (0.72), lot area (0.64) and assessed value (0.67): weaker than the versions compared with the ZIP, and they mostly repeat them.
  - Sale month, garage, latitude and longitude: all about 0.50.
- **Caution:** assessed value is someone else's valuation, and it can be out of date.
- **Revisit if:** one can't be rebuilt at request time in stage 4.

### Sale dates we accept

- **Decision:** 2025 dates only. Any other date gets a clear message: "We can only answer for sale dates in 2025."
- **Added in the Stage 3 consistency check:** the ZIP median price needs the 12 months of sales before the date, and our files only cover 2024 and 2025.
- **Options considered:**
  - Use the latest 12 months we have: works for any date, but the median gets old, and we couldn't show how well it works.
  - Download newer sales: covers more dates, but there will always be a date past the end of the data.
- **Why:**
  - Every 2025 date has its full 12 months of earlier sales, like the sales the model learns from.
  - A date in 2026 is missing part of its "recent" sales.
  - A clear message is better than a quietly wrong answer.
- **Limit:** this shows the method works, but a seller couldn't use it for a future sale until newer sales are added.
- **Revisit if:** the instructor wants later dates.

### Excluded because they leak

- `SALE PRICE`, and the sales file's own year built, areas, unit counts, building classes and tax classes. Reasons are in `workflow/2-understand-data/output/data-notes.md`.

### Selection method

- **Decision:** two steps, in this order.
  1. **Useful?** Rank features by CatBoost gain. Use L1 in logistic regression as a second opinion.
  2. **Repeated?** Check the correlation between features. If a pair is over the limit, keep the one with more gain.
- **Options considered:**
  - Correlation with the answer: judges each feature alone, so it would drop ZIP and ZIP median price before they could help in combination.
  - Gain only: could keep two features that say the same thing.
- **Why:**
  - Usefulness goes first, so we know which of a pair to keep.
  - Overlap makes logistic regression's weights hard to explain. CatBoost just shares the credit.
- **Overlap found (Jan–Jun 2025):**
  - One high pair: building size vs ZIP and assessed value vs ZIP, correlation 0.80.
  - Highest VIF is 3.4. People usually worry above 5 or 10.
- **Experiment settings for stage 5:**
  - Overlap limit: 0.9 or 0.7.
  - Number of features: 10, 7 or 4. With similar Brier scores, the smaller set wins.
- **No peeking:** selection uses the practice rounds only, never July–December.
- **Revisit if:** gain and L1 strongly disagree.

### PCA

- **Decision:** don't use it.
- **Options considered:** blend the features into a few mixed ones.
- **Why:**
  - The seller loses the explanation. "Mix number 2" means nothing to them.
  - There are only 10 features, with one high pair, so there's little to compress.
  - PCA keeps what varies most, not what best predicts the answer.
  - Standard PCA needs numbers, so building class and ZIP don't fit naturally.
- **Worth it only if:** it lowers the Brier score by at least 0.005 on average and wins at least 3 of the 4 practice rounds. The 0.005 is our judgement, not a standard rule.
- **Revisit if:** the feature list grows a lot.

### Why three features are compared with the ZIP

- **Decision:** building size, lot size and assessed value are divided by the ZIP's typical value.
- **Options considered:** use the raw numbers.
- **Why:**
  - The label asks whether a home beats its own ZIP's median, so the features should also be relative to the ZIP.
  - The same size can be large in one ZIP and ordinary in another.
  - All three scored better this way on Jan–Jun: 0.72 → 0.75, 0.64 → 0.66, 0.67 → 0.77.
  - It gives logistic regression the useful part of ZIP, which it can't work out by itself.
- **Revisit if:** the raw versions do better in stage 5.
