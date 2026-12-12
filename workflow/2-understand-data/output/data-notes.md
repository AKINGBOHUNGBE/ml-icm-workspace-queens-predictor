# Data notes

**Status:** all Stage 2 items written. Column meanings are in `data-dictionary.md`.

## Counts from the real files

| Step | 2024 | 2025 | Total |
|---|---|---|---|
| All sales | 25,003 | 27,258 | 52,261 |
| Building class category `01`–`03` | 14,778 | 16,341 | 31,119 |
| Price of $10,000 or more | 7,651 | 7,918 | 15,569 |
| Matched to PLUTO with a valid ZIP | 7,651 | 7,908 | 15,559 |

- 14,621 of the dropped `01`–`03` sales are recorded at $0.
- The 10 unmatched sales are all from 2025. Most look like new builds.

## One row

### What one row represents

- **Decision:** one row = one **eligible sale**: one home on one sale date. Repeat sales of a lot stay as separate rows.
- **Options considered:** one lot, keeping only its latest sale.
- **Why:**
  - It matches the request: one home, one date.
  - Picking the "latest" sale would need knowledge of the future.
  - Keeping only the latest would favour resales, which are more often above median.
- **Known limit:** leaving out three Breezy Point co-op lots, 236 lots have two or more labelled 2025 sales (476 rows). The label changes between sales on 137 of them, but PLUTO looks the same for each sale.
- **Revisit if:** repeat sales turn out to distort the experiments.

### Breezy Point is left out

- **Decision:** drop every sale in ZIP 11697. At request time, say the area isn't supported instead of predicting.
- **Options considered:** keep it, following the assignment's eligibility rule to the letter.
- **Why:**
  - All 51 labelled 2025 sales there sit on three giant co-op lots, so every home on a lot gets the same features.
  - On the biggest lot, 2025 prices ran from $286,200 to $1,610,000.
  - PLUTO has one address per giant lot, so a seller's home address can't be matched.
- **Cost:** 51 of 7,894 labelled rows (0.6%), leaving 7,843. The share of `1`s stays at 53.6%, and no other ZIP's median changes.
- **Revisit if:** we find a source that describes the individual homes.

## Label

### How the label is made

- **Decision:** for each **eligible sale** in 2025, outside ZIP 11697:
  1. Take the eligible sales in the same PLUTO ZIP during the **comparison window**: from the same date a year earlier, up to and including the day before the sale.
  2. Fewer than 20 of them: skip the sale.
  3. Otherwise the label is `1` if the price is higher than their median, `0` if it's equal or lower.
- **Options considered:** the assignment sets the rule. It leaves the exact start of the 12 months open: the same date a year earlier, or one day later.
- **Why:**
  - The window never includes the sale itself or anything after it, so the label doesn't peek at the future.
  - The choice of start date changes only 8 labels, but training and serving must match.
- **2024 sales** only feed the medians. They are never rows, because we have no 2023 sales to compare them with.
- **Example:** ZIP 11370, sold 2025-06-05 for $1,260,000. The median of the 76 sales before it is $996,944, so the label is `1`.
- **Revisit if:** we add 2023 sales, or the assignment's rule changes.

### Label counts

| | Rows | `1` | `0` | Share of `1`s |
|---|---|---|---|---|
| Jan–Jun 2025 | 3,723 | 2,014 | 1,709 | 54.1% |
| Jul–Dec 2025 | 4,120 | 2,187 | 1,933 | 53.1% |
| **Total** | **7,843** | **4,201** | **3,642** | **53.6%** |

- 7,908 eligible 2025 sales − 51 in ZIP 11697 − 14 with fewer than 20 comparison sales = 7,843.
- The 14 skipped: 12 in ZIP 11040, 1 in 11021, 1 in 11104.
- 46 sales equal their median exactly, so they are `0`.
- Checked by calculating the labels two separate ways. The totals match.

## Sources, and whether we can reach them at request time

| Source | Version | At request time |
|---|---|---|
| PLUTO | 24v2, May 2024 | Yes. Look up the lot by address, from a saved copy. |
| 2024 and 2025 Queens sales | City data as of 2025-04-08 and 2026-05-04 | Only for the ZIP median, using sales before the proposed date. Never for facts about the home itself. |

- Address spelling differs: PLUTO has "81 STREET", the sales file has "81ST STREET". Serving must handle both.
- 35 of the 7,843 rows share their PLUTO address and ZIP with another lot, and 11 have no house number.

## Columns that would leak the answer

| Column (sales file) | Why it's out |
|---|---|
| `SALE PRICE` | It decides the label. It doesn't exist until the home sells. |
| `YEAR BUILT`, `GROSS SQUARE FEET`, `LAND SQUARE FEET`, unit counts | Recorded after the sale. Use PLUTO's versions, which are from before it. |
| `BUILDING CLASS AT PRESENT`, `TAX CLASS AT PRESENT` | "At present" means when the city made the file, after the sale. |
| `BUILDING CLASS AT TIME OF SALE`, `TAX CLASS AT TIME OF SALE` | Come from the sale record, which a request doesn't have. Use PLUTO `bldgclass`. |

- **Evidence:** on 42 rows the sales file says built in 2024 or later, while PLUTO has an older year or `0`. **All 42 are labelled `1`.** Using that column would hand the model the answer.
- A ZIP median is safe only if it uses the comparison window and nothing later.

## Values to decide on in Stage 3

- 33 rows have building area `0`. PLUTO calls all of them vacant land.
- 35 rows have year built `0`, which PLUTO defines as unknown.
- 40 rows have no number of floors, and 356 have an unknown basement type.
- 204 rows have a PLUTO class outside one- to three-family homes: 167 are homes with a shop, 33 are vacant land, 4 are other types.
- One row has a lot frontage of 6,348 ft. The next highest is 215 ft, so it looks like an error.
