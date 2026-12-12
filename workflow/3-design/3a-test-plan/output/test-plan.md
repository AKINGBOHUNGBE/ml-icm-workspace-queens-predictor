# Test plan

**Status:** all 3a choices written.

### Locked test set

- **Decision:** July–December 2025, 4,120 rows. **Untouched until stage 6**, then scored once.
- **Options considered:** a random split across 2025.
- **Why:**
  - The assignment sets these dates.
  - Sellers ask about future sales, so the test must come after the training data.
  - A random split would train on November and test on March, so it would learn from the future.
- **Already seen:** stage 2 counted the rows and the share of `1`s in these months. No model has been scored on them.
- **Revisit if:** the assignment's dates change.

### Cross-validation

- **Decision:** four rounds on January–June 2025, expanding by month (K = 4). Average the four scores.

| Round | Train on | Rows | Test on | Rows |
|---|---|---|---|---|
| 1 | Jan–Feb | 1,224 | Mar | 584 |
| 2 | Jan–Mar | 1,808 | Apr | 627 |
| 3 | Jan–Apr | 2,435 | May | 657 |
| 4 | Jan–May | 3,092 | Jun | 631 |

- **Options considered:**
  - `TimeSeriesSplit`: cuts by row count, so sales from one day could land on both sides.
  - Shuffled K-fold: trains on the future.
  - Starting from January alone (K = 5): round 1 would learn from one month.
- **Why:**
  - Each round only trains on the past, like the real request.
  - Whole months are easy to explain.
- **Known limit:** January and February are never tested, and round 1 is the shakiest.
- **Revisit if:** round 1's score is far from the others.

### Stratifying

- **Decision:** don't stratify.
- **Options considered:** force equal shares of `1`s in each round.
- **Why:**
  - It would mean moving rows across time.
  - The monthly share of `1`s already stays between 51% and 56%.
- **Revisit if:** a month's share of `1`s moves far outside that range.

### Benchmark

- **Decision:** the home-type rule. Take the home's type from PLUTO `bldgclass` and answer with the share of `1`s for that type in the training months.
  - Types: one-family (`A`), two-family (`B`), three-family (`C0`), other (everything else).
- **Options considered:** give every home the overall share of `1`s (about 54%). Kept only as a reference: Brier about 0.248, ROC AUC 0.5.
- **Why:**
  - It's what a sensible person would guess.
  - Beating it shows the model learned something beyond home type.
  - It gives a probability, so Brier scores it like any model.
- **Jan–Jun shares:** one-family 43% (2,163 sales), two-family 66% (1,173), three-family 79% (284), other 82% (103).
- **No peeking:** in each round, the shares come from that round's training months only.
- **Revisit if:** PLUTO's home type turns out to be unreliable.

### Do the two halves look alike?

- **Decision:** compare Jan–Jun with Jul–Dec three ways:
  1. Share of `1`s. Done: 54.1% against 53.1%.
  2. PSI on the main features, once they're chosen in 3d. Under 0.1 = about the same, 0.1–0.25 = take a look, over 0.25 = explain it.
  3. Histograms of any feature with a PSI over 0.1.
- **Options considered:** compare averages only. Simpler, but misses a shift that leaves the average the same.
- **Why:**
  - It tells us whether a worse final score comes from different homes or a bad model.
  - The same PSI method can spot drift once the app is live.
- **Rule:** these checks only explain the final score. They never change the model, because that would tune it to the locked test set.
- **Revisit if:** a PSI over 0.25 can't be explained.
