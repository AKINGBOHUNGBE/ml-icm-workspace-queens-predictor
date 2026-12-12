# Frame

**Goal:** given a Queens address and a proposed sale date, predict whether the home will sell **above median**.

### User and decision

- **Decision:** the user is a home seller deciding whether to price above or below the typical local sale.
- **Options considered:**
  - Buyer: would expect us to use the asking price, which the model can't.
  - Listing agent: ranks many homes, which points to ROC AUC instead.
- **Why:**
  - They know their address and can choose a sale date, which is all the model takes.
  - They have a real pricing choice to make.
- **Revisit if:** the user becomes someone comparing many homes.

### Task

- **Given by the assignment:** binary classification. `1` = above median, `0` = equal or below.

### What we return

- **Decision:** the probability, the class and the ZIP median in dollars.
- **Options considered:**
  - Class only: hides how sure we are. 0.51 and 0.90 look the same.
  - Probability only: the seller has to interpret it themselves.
- **Why:**
  - The probability guides how boldly to price.
  - The class gives the quick answer.
  - "Above the median" means little without the dollar figure.
- **Limit:** the probability says how sure we are, not how far above the median.
- **Revisit if:** sellers need an actual price. That would be regression, a different task.

### Main metric

- **Decision:** Brier score on the predicted probabilities. Lower is better.
- **Reported beside it:** ROC AUC, and a calibration plot as a visual check. Neither picks the winner.
- **Options considered:**
  - ROC AUC as main: good ranking can still come with misleading percentages.
  - Precision or recall: suit cases where one mistake clearly costs more. Our seller is hurt both ways.
  - F1: balances those two, but still treats 0.51 and 0.90 the same.
- **Why:**
  - The seller acts on how sure we are, so the percentages must be trustworthy.
  - It needs no threshold.
- **Revisit if:** the user or their decision changes.

### Example input and output

**Input (request):** what the seller types in.

```json
{
  "address": "19-24 81 STREET, QUEENS, NY 11370",
  "sale_date": "2025-06-15"
}
```

- A real one-family home in PLUTO 24v2 (block 949, lot 22). The address matches exactly one Queens lot.
- The date is an example we chose.

**Output (response):** what we send back. The numbers are made up, because there is no model yet.

```json
{
  "probability_above_median": 0.78,
  "class": 1,
  "zip_median_price": 750000
}
```

- `probability_above_median`: how sure we are that the home sells above median, from 0 to 1.
- `class`: `1` = above median, `0` = equal or below.
- `zip_median_price`: the median price, in dollars, that the home is compared against.
