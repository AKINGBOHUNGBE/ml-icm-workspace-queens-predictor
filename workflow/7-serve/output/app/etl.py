"""Import: raw PLUTO and sales files -> clean CSV files the app reads.

Run from the workspace folder:
    uv run --with-requirements workflow/7-serve/output/app/requirements.txt \
        workflow/7-serve/output/app/etl.py

Every run rebuilds the files from scratch, so running it twice adds nothing.
The broken records in bad_records/ are always fed in too, to show they end up in rejects.csv.
"""

import json
import sys
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from serving import contract, paths  # noqa: E402

sys.path.insert(0, str(paths.PACKAGE))
import features  # noqa: E402

PLUTO_COLUMNS = ["borough", "bbl", "address"] + list(contract.LOT_SCHEMA)[2:]
SALE_COLUMNS = ["BOROUGH", "BLOCK", "LOT", "BUILDING CLASS CATEGORY", "SALE PRICE", "SALE DATE"]


def extract(raw):
    with zipfile.ZipFile(raw / "pluto_24v2" / "nyc_pluto_24v2_csv.zip") as archive:
        with archive.open("pluto_24v2.csv") as file:
            lots = pd.read_csv(file, usecols=PLUTO_COLUMNS, dtype={"bbl": "string"}, low_memory=False)
    lots = lots[lots["borough"] == "QN"].drop(columns="borough")
    lots["bbl"] = lots["bbl"].str.replace(r"\.0+$", "", regex=True)
    sales = []
    for year in (2024, 2025):
        table = pd.read_excel(raw / f"sales_{year}" / f"{year}_queens.xlsx", header=6)
        table.columns = [" ".join(str(name).split()) for name in table.columns]
        sales.append(table[SALE_COLUMNS])
    return lots.assign(source="PLUTO 24v2"), pd.concat(sales, ignore_index=True).assign(source="sales files")


def extract_bad_records():
    lots = pd.read_csv(paths.BAD_RECORDS / "lots.csv", dtype=str).assign(source="bad_records/lots.csv")
    sales = pd.read_csv(paths.BAD_RECORDS / "sales.csv", dtype=str).assign(source="bad_records/sales.csv")
    return lots, sales


def eligible(sales, lots):
    """Class 01-03, $10,000 or more, matched to a clean lot. The same rule as Stage 4."""
    keep = sales[sales["category"].astype("string").str[:2].isin(["01", "02", "03"])
                 & (sales["price"] >= 10_000)]
    joined = keep.merge(lots[["bbl", "zipcode"]], on="bbl", how="inner")
    return joined[list(contract.SALE_SCHEMA)].sort_values(["zipcode", "sale_date", "bbl", "price"],
                                                         ignore_index=True)


def supported_classes(training_table):
    """The building classes the model saw in training."""
    table = pd.read_csv(training_table, usecols=["building_class"])
    return sorted(table["building_class"].unique())


def run_import(raw, out, with_bad_records=True, training_table=paths.TRAINING_TABLE):
    lots, sales = extract(raw)
    if with_bad_records:
        bad_lots, bad_sales = extract_bad_records()
        lots, sales = pd.concat([lots, bad_lots], ignore_index=True), pd.concat([sales, bad_sales], ignore_index=True)

    clean_lots, rejected_lots = contract.check_lots(lots)
    clean_sales, rejected_sales = contract.check_sales(sales)
    sales_kept = eligible(clean_sales, clean_lots)
    typical = features.typical_sizes(clean_lots.to_dict("records"))

    rejects = pd.concat([
        rejected_lots.assign(kind="lot", record=rejected_lots["bbl"].astype(str)),
        rejected_sales.assign(kind="sale", record=rejected_sales[["BOROUGH", "BLOCK", "LOT"]]
                              .map(str).agg("-".join, axis=1)),
    ])
    out.mkdir(parents=True, exist_ok=True)
    written = {
        "lots.csv": clean_lots.sort_values("bbl", ignore_index=True),
        "sales.csv": sales_kept,
        "typical_sizes.csv": pd.DataFrame.from_dict(typical, orient="index").rename_axis("zipcode")
        .sort_index().reset_index(),
        "supported_classes.csv": pd.DataFrame({"building_class": supported_classes(training_table)}),
        "rejects.csv": rejects[["source", "kind", "record", "reason"]].reset_index(drop=True),
    }
    for name, table in written.items():
        part = out / f".{name}.part"
        table.to_csv(part, index=False)
        part.replace(out / name)  # swap in only once the whole file is written

    report = {
        "lots_read": len(lots), "lots_clean": len(clean_lots), "lots_rejected": len(rejected_lots),
        "sales_read": len(sales), "sales_rejected": len(rejected_sales),
        "eligible_sales": len(sales_kept),
        "eligible_sales_2025": int(sales_kept["sale_date"].str.startswith("2025").sum()),
        "zips_with_typical_sizes": len(typical),
    }
    (out / "import-report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(run_import(paths.RAW, paths.DATA), indent=2))
    rejected = pd.read_csv(paths.DATA / "rejects.csv")
    print("\nRejected bad records:")
    print(rejected[rejected["source"].str.startswith("bad_records")].to_string(index=False))
