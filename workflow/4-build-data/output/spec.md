# Spec: training data pipeline

**Status:** approved by the human on 2026-12-13.

## Intent

Turn the raw sales and PLUTO files into one row per labelled 2025 sale, with its 10 features. One command rebuilds everything.

## Scope

1. **Load** the 2024 and 2025 Queens sales and PLUTO 24v2 from `workflow/2-understand-data/output/data/raw/`.
2. **Filter** to eligible sales: building class category 01–03, price of $10,000 or more, matched to a PLUTO lot with a valid ZIP.
3. **Label** each 2025 sale against its ZIP's median over the comparison window. Skip it if there are fewer than 20 comparison sales.
4. **Remove ZIP 11697** (Breezy Point), after counting, so the brief's numbers can be checked first.
5. **Build the features** by calling `features.py` for every row.
6. **Save** January–June and July–December as two separate files, so Stage 5 can't load the locked test by accident.
7. **Write the counts** to `checks.md`, and stop with an error if one doesn't match. Old tables are deleted at the start, so a failed run leaves none behind.

## What goes into `features.py`

**In:** one PLUTO lot, a sale date, and two lookup tables: each ZIP's typical sizes (from PLUTO) and the earlier eligible sales.

**Out:** the 10 features from `workflow/3-design/3d-features/output/features.md`.

- It also turns impossible `0`s into missing, because that rule is the same for every home.
- It never sees the home's own sale price or label.

**Not in it:** log, scaling, filling in missing values, and yes/no columns. Those are for logistic regression only, and some must be learned from the training months. They belong with the model in Stage 5.

## Exclusions

- No models, tuning or feature selection.
- No API and no serving pipeline.
- No address matching. Training joins on borough, block and lot. Address matching is Stage 7.
- No studying July–December beyond its row count and share of `1`s.
- No home facts from the sales files (`workflow/2-understand-data/output/data-notes.md`).

## Acceptance checks

| Check | Expected | From |
|---|---|---|
| Eligible 2025 sales matched to PLUTO | 7,908 | Brief |
| Labelled 2025 rows, with Breezy Point | 7,894 | Brief |
| January–June, with Breezy Point | 3,750 rows, 54.1% `1`s | Brief |
| July–December, with Breezy Point | 4,144 rows, 53.1% `1`s | Brief |
| Breezy Point rows removed | 51 | Stage 2 |
| Final January–June | 3,723 rows, 2,014 `1`s | Stage 2 |
| Final July–December | 4,120 rows, 2,187 `1`s | Stage 2 |

And four checks on behaviour:

- **Known label:** ZIP 11370, sold 2025-06-05 for $1,260,000. The median of the 76 sales before it is $996,944, so the label is `1`.
- **Known features:** 19-24 81 Street always gives its Stage 3 values, such as building size vs ZIP 0.63 and age 80.
- **No peeking:** adding a sale on or after the sale date doesn't change any feature.
- **Same code for training and serving:** `features.py` imports on its own, and gives one home the same features as its row in the table.

## Changes from Assignment 3

None so far. Leaving out Breezy Point was already decided in Assignment 3, and explains the 51-row difference from the brief.
