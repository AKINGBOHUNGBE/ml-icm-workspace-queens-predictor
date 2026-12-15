# Spec: serving the model

**Status:** approved by the human on 2026-12-15.

## Intent

A FastAPI app that takes a Queens address and a sale date, and returns the chance the home sells above its ZIP's median. It runs in Docker, from cleanly imported data.

## Scope

1. **Import (ETL):** load PLUTO and the sales into clean CSV files, with a fixed schema and data rules. Records that break a rule go to `rejects.csv` with a reason. Running it twice gives the same file.
2. **Lookup:** clean up the address, then find **one lot**, **no lot** or **several lots**.
3. **Features:** build them with the package's `features.py`, the same file as Stage 4. No second version.
4. **Predict:** with `model.cbm` and `model-info.yaml` from Stage 6.
5. **Endpoint:** add `POST /predict` to the Assignment 2 app, keeping its `/` and `/add` routes.
6. **Docker:** one `Dockerfile`. The tests also run inside the container.

## Storage

- **Decision (the human's):** three CSV files. SQLite is a possible upgrade later.
  - `lots.csv`: PLUTO Queens lots, one row per BBL.
  - `sales.csv`: eligible sales (BBL, ZIP, date, price).
  - `typical_sizes.csv`: each ZIP's typical home.
- **Why:** the brief says a CSV is enough for this much data, and anyone can open it.
- **Schema:** column names and types are fixed in the import code. The import checks that each BBL appears only once, because CSV can't enforce that on its own.
- **Copied into the image,** with the model, so `docker run` works on any machine with nothing to mount.
- **The app reads the files once, when it starts,** then answers each request from memory.

## Data rules

| Field | Rule |
|---|---|
| BBL | 10 digits, starting with 4 (Queens) |
| ZIP | five digits, from 11000 to 11699 |
| Lot area, building area, units, floors, assessed value | a number, 0 or more |
| Year built | 0 (unknown), or from 1600 to 2025 |
| Building class | not blank |
| Attached code (`proxcode`) | 0, 1, 2 or 3 |
| Sale date | a real date in 2024 or 2025 |
| Sale price | a number, 0 or more |

- **Changed on 2026-12-15, with the human's OK:** year built started at 1800. That rejected two real homes from the 1700s that training used, which changed one ZIP's typical lot size and the example's prediction. The parity check caught it.
- **These rules are new in this stage.** Training (Stage 4) only filtered what was in scope. A test checks that the rules remove nothing training used.
- **Bad record demo:** `bad_records.csv` holds a few broken lots and sales. The import reads it too, and they must end up in `rejects.csv`.
- **When the data changes:** a new PLUTO release or new sales files go in the raw folder, and the import rebuilds the CSV files from scratch. Nothing is added on top of the old data.

## Addresses we support

- House number and street, with or without ", QUEENS, NY" and the ZIP. For example, `19-24 81 STREET, QUEENS, NY 11370`.
- Case and extra spaces don't matter. `81ST` matches `81`, and `ST`, `AVE`, `RD`, `PL`, `BLVD`, `DR`, `LN`, `CT` match their full words.
- **Not supported:** apartment numbers, place names without a house number, and other boroughs.

## Acceptance examples

**Good request**

```json
POST /predict
{"address": "19-24 81 STREET, QUEENS, NY 11370", "sale_date": "2025-06-15"}
```

`200 OK`

```json
{
  "probability_above_median": 0.1603,
  "class": 0,
  "zip_median_price": 998000,
  "comparison_sales": 76,
  "bbl": "4009490022",
  "matched_address": "19-24 81 STREET",
  "zip": "11370",
  "model_version": "1.0.0",
  "pluto_version": "24v2"
}
```

**Problem requests**

| Request | Status | Reply |
|---|---|---|
| Address that matches no lot | `404` | `{"error": "address_not_found", "message": "No Queens lot matches this address. Check the house number and street."}` |
| Address that matches several lots | `409` | `{"error": "ambiguous_address", "message": "This address matches several lots. Add the ZIP code.", "matches": [{"bbl": ..., "zip": ...}]}` |
| Date that doesn't exist, such as `2025-02-30` | `422` | FastAPI's standard check, naming the `sale_date` field |
| Date outside 2025 | `422` | `{"error": "date_not_supported", "message": "We can only answer for sale dates in 2025."}` |
| Breezy Point (ZIP 11697) | `422` | `{"error": "area_not_supported", "message": "Breezy Point homes share large lots, so we can't predict them."}` |
| Not a one- to three-family home | `422` | `{"error": "not_a_family_home", "message": "This lot isn't a one- to three-family home."}` |
| Fewer than 20 comparison sales | `422` | `{"error": "too_few_sales", "message": "Not enough recent sales in this ZIP to compare with."}` |

- The ambiguous example will be a real address picked from PLUTO during the build, shown to the human first.
- "One- to three-family" means a building class the model saw in training.

## Tests

1. **Feature parity, first:** the example home's features from the serving path equal `example.json`. The same check runs for a sample of rows from the Stage 4 table.
2. **Endpoint:** the good request returns the response above, and each problem request returns its error. No request crashes the app.
3. **Data rules:** each bad record lands in `rejects.csv` with its reason, and running the import twice leaves the same row counts.
4. **Full data, added with the human's OK:** the app's sales and every ZIP's typical home match training's exactly.
5. **Extras, kept by the human on 2026-12-15:** other spellings of an address work, adding the ZIP settles an ambiguous address, missing or garbled fields get a 422, the Assignment 2 routes still work, the same lot can't appear twice in clean data, and a home built in 1729 isn't rejected.

## Exclusions

- No retraining or changes to the model.
- No cloud deployment, user accounts or web page.
- No second copy of the feature code.

## Changes from Assignment 3

- The response adds the comparison count, BBL, matched address, model version and PLUTO version, so every answer can be traced.
