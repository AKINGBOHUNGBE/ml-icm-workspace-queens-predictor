# /// script
# requires-python = "==3.12.*"
# dependencies = ["pandas==3.1.2", "openpyxl==3.1.5", "numpy==2.5.4"]
# ///
"""Rebuild the labelled table from the raw files, then check it.

Run from the workspace folder:
    uv run workflow/4-build-data/output/pipeline/build.py

Writes data/develop.csv (January-June) and data/locked_test.csv (July-December),
and puts the check results in checks.md. Old tables are deleted first, so if a check
fails there is no table at all.
"""

import json
import subprocess
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

import features

OUTPUT = Path(__file__).resolve().parent.parent
RAW = OUTPUT.parents[1] / "2-understand-data" / "output" / "data" / "raw"
SALES_FILES = [RAW / f"sales_{year}" / f"{year}_queens.xlsx" for year in (2024, 2025)]
PLUTO_FILE = RAW / "pluto_24v2" / "nyc_pluto_24v2_csv.zip"

DEVELOP = OUTPUT / "data" / "develop.csv"
LOCKED_TEST = OUTPUT / "data" / "locked_test.csv"

LOT_KEYS = ["borocode", "block", "lot"]
LOT_FACTS = ["zipcode", "bldgclass", "bldgarea", "lotarea", "assesstot",
             "yearbuilt", "numfloors", "unitsres", "proxcode"]
BREEZY_POINT = 11697


def load_sales():
    """Only the columns we may use. The other home facts are recorded after the sale."""
    tables = []
    for path in SALES_FILES:
        table = pd.read_excel(path, header=6)
        table.columns = [" ".join(str(name).split()) for name in table.columns]
        tables.append(table[["BOROUGH", "BLOCK", "LOT", "BUILDING CLASS CATEGORY",
                             "SALE PRICE", "SALE DATE"]])
    return pd.concat(tables, ignore_index=True)


def load_pluto():
    with zipfile.ZipFile(PLUTO_FILE) as archive, archive.open("pluto_24v2.csv") as file:
        lots = pd.read_csv(file, usecols=["borough"] + LOT_KEYS + LOT_FACTS, low_memory=False)
    return lots[(lots["borough"] == "QN") & lots["zipcode"].between(10000, 99999)]


def find_eligible(sales, lots):
    """Class 01-03, $10,000 or more, matched to a PLUTO lot with a valid ZIP."""
    category = sales["BUILDING CLASS CATEGORY"].str[:2]
    keep = sales[category.isin(["01", "02", "03"]) & (sales["SALE PRICE"] >= 10_000)]
    eligible = keep.merge(lots, left_on=["BOROUGH", "BLOCK", "LOT"], right_on=LOT_KEYS,
                          how="inner", validate="many_to_one")
    eligible["zipcode"] = eligible["zipcode"].astype(int)
    eligible["sale_date"] = eligible["SALE DATE"].dt.date
    return eligible


def add_labels(eligible, sales):
    """1 if a 2025 sale beats its ZIP's median. Skipped if there are too few comparisons."""
    rows = eligible[eligible["SALE DATE"].dt.year == 2025].copy()
    found = [features.comparison_median(zip_code, day, sales)
             for zip_code, day in zip(rows["zipcode"], rows["sale_date"])]
    rows["median"] = [middle for middle, _ in found]
    rows["comparison_sales"] = [count for _, count in found]
    rows = rows[rows["comparison_sales"] >= features.MIN_COMPARISON_SALES].copy()
    rows["above_median"] = (rows["SALE PRICE"] > rows["median"]).astype(int)
    return rows


def add_features(rows, typical, sales):
    built = pd.DataFrame(
        [features.build_features(lot, lot["sale_date"], typical, sales)
         for lot in rows.to_dict("records")],
        columns=features.FEATURES,
    )
    ids = rows[["block", "lot", "sale_date", "comparison_sales", "above_median"]]
    table = pd.concat([ids.reset_index(drop=True), built], axis=1)
    return table.sort_values(["sale_date", "block", "lot"], kind="stable", ignore_index=True)


def in_first_half(table):
    return table["sale_date"].map(lambda day: day.month <= 6)


def count_checks(eligible, labelled, table):
    half = in_first_half(labelled)
    final_half = in_first_half(table)
    share = lambda rows: f"{rows['above_median'].mean():.1%}"
    ones = lambda rows: int(rows["above_median"].sum())
    return [
        ("Eligible 2025 sales matched to PLUTO", "Brief", 7908,
         int((eligible["SALE DATE"].dt.year == 2025).sum())),
        ("Labelled 2025 rows, with Breezy Point", "Brief", 7894, len(labelled)),
        ("January–June rows, with Breezy Point", "Brief", 3750, int(half.sum())),
        ("January–June share of `1`s, with Breezy Point", "Brief", "54.1%", share(labelled[half])),
        ("July–December rows, with Breezy Point", "Brief", 4144, int((~half).sum())),
        ("July–December share of `1`s, with Breezy Point", "Brief", "53.1%", share(labelled[~half])),
        ("Breezy Point rows removed", "Stage 2", 51, len(labelled) - len(table)),
        ("Final January–June rows", "Stage 2", 3723, int(final_half.sum())),
        ("Final January–June `1`s", "Stage 2", 2014, ones(table[final_half])),
        ("Final July–December rows", "Stage 2", 4120, int((~final_half).sum())),
        ("Final July–December `1`s", "Stage 2", 2187, ones(table[~final_half])),
    ]


def example_home(lots, typical, sales):
    """19-24 81 Street, the example request from Stage 1."""
    lot = lots[(lots["block"] == 949) & (lots["lot"] == 22)].iloc[0].to_dict()
    got = features.build_features(lot, date(2025, 6, 15), typical, sales)
    return (f"{got['building_size_vs_zip']:.2f}, {got['lot_size_vs_zip']:.2f}, "
            f"{got['assessed_value_vs_zip']:.2f}, {got['building_class']}, "
            f"{got['building_age']} years, {got['floors']:g} floors, "
            f"{got['floor_area_per_home']:,.0f} sq ft, {got['attachment']}")


def behaviour_checks(lots, labelled, table, typical, sales):
    day = date(2025, 6, 5)
    known = labelled[(labelled["zipcode"] == 11370) & (labelled["sale_date"] == day)
                     & (labelled["SALE PRICE"] == 1_260_000)]
    home = known.iloc[0]
    label = (f"${home['median']:,.0f} from {home['comparison_sales']} sales, "
             f"label {home['above_median']}")

    # A sale on or after the date must change nothing. One from the day before must count.
    lot = home.to_dict()
    before = features.build_features(lot, day, typical, sales)

    def with_extra_sale(extra_day):
        extra = {**sales, 11370: sales[11370] + [(extra_day, 99_000_000)]}
        return (features.build_features(lot, day, typical, extra),
                features.comparison_median(11370, day, extra)[1])

    count = home["comparison_sales"]
    no_peeking = (
        all(with_extra_sale(day + timedelta(days=n)) == (before, count) for n in (0, 1, 30))
        and with_extra_sale(day - timedelta(days=1))[1] == count + 1
    )

    # Run features.py by itself, with no other packages, and compare with the table.
    sent = json.dumps({
        "lot": {name: None if pd.isna(lot[name]) else str(lot[name]) for name in LOT_FACTS},
        "typical": typical[11370],
        "sales": [(sold.isoformat(), float(price)) for sold, price in sales[11370]],
    })
    code = (
        "import sys, json; from datetime import date; sys.path.insert(0, sys.argv[1])\n"
        "import features\n"
        "got = json.load(sys.stdin)\n"
        "sales = {11370: [(date.fromisoformat(d), p) for d, p in got['sales']]}\n"
        "print(json.dumps(features.build_features("
        "got['lot'], date(2025, 6, 5), {11370: got['typical']}, sales)))"
    )
    alone = subprocess.run([sys.executable, "-I", "-S", "-c", code, str(Path(__file__).parent)],
                           input=sent, capture_output=True, text=True, check=True)
    row = table[(table["block"] == home["block"]) & (table["lot"] == home["lot"])
                & (table["sale_date"] == day)].iloc[0]
    in_table = {name: None if pd.isna(row[name]) else row[name] for name in features.FEATURES}

    return [
        ("Known label: ZIP 11370, 2025-06-05, $1,260,000", "Stage 2",
         "$996,944 from 76 sales, label 1", label if len(known) == 1 else f"{len(known)} matches"),
        ("Known features: 19-24 81 Street", "Stage 3",
         "0.63, 0.83, 0.89, A5, 80 years, 2 floors, 1,224 sq ft, attached",
         example_home(lots, typical, sales)),
        ("No peeking: later sales change no feature", "Spec", "yes", "yes" if no_peeking else "no"),
        ("`features.py` alone matches the table", "Spec", "yes",
         "yes" if json.loads(alone.stdout) == in_table else "no"),
    ]


def write_checks(checks):
    lines = ["# Checks", "",
             "Written by `pipeline/build.py` each time it runs. Don't edit by hand.", "",
             "| Check | From | Expected | Got | Result |", "|---|---|---|---|---|"]
    show = lambda value: f"{value:,}" if isinstance(value, int) else value
    for name, source, expected, got in checks:
        lines.append(f"| {name} | {source} | {show(expected)} | {show(got)} | "
                     f"{'✅' if expected == got else '❌'} |")
    lines += ["", "**Why the final table has 51 fewer rows than the brief:** we leave out ZIP 11697 "
              "(Breezy Point) on purpose. Its sales sit on three giant co-op lots, so every home on "
              "a lot would get the same features. The reasons are in "
              "`workflow/2-understand-data/output/data-notes.md`.", ""]
    (OUTPUT / "checks.md").write_text("\n".join(lines))


def main():
    DEVELOP.unlink(missing_ok=True)
    LOCKED_TEST.unlink(missing_ok=True)

    missing = [str(path) for path in [*SALES_FILES, PLUTO_FILE] if not path.exists()]
    if missing:
        sys.exit("Missing raw files:\n  " + "\n  ".join(missing))

    lots = load_pluto()
    eligible = find_eligible(load_sales(), lots)
    sales = {zip_code: list(zip(group["sale_date"], group["SALE PRICE"]))
             for zip_code, group in eligible.groupby("zipcode")}
    labelled = add_labels(eligible, sales)
    typical = features.typical_sizes(lots.to_dict("records"))
    kept = labelled[labelled["zipcode"] != BREEZY_POINT]
    table = add_features(kept, typical, sales)

    checks = (count_checks(eligible, labelled, table)
              + behaviour_checks(lots, labelled, table, typical, sales))
    write_checks(checks)
    failed = [check for check in checks if check[2] != check[3]]
    for name, _, expected, got in checks:
        print("PASS" if expected == got else "FAIL", "|", name, "| expected", expected, "| got", got)
    if failed:
        sys.exit(f"{len(failed)} check(s) failed. No table was saved.")

    DEVELOP.parent.mkdir(exist_ok=True)
    first_half = in_first_half(table)
    table[first_half].to_csv(DEVELOP, index=False)
    table[~first_half].to_csv(LOCKED_TEST, index=False)
    print("Saved data/develop.csv and data/locked_test.csv")


if __name__ == "__main__":
    main()
