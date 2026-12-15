"""Bad records never reach clean data, and rerunning the import adds nothing."""

import zipfile

import pandas as pd

import etl
from serving import contract, paths

GOOD_LOT = {"bbl": "4009490022", "address": "19-24 81 STREET", "zipcode": "11370", "bldgclass": "A5",
            "bldgarea": "1224", "lotarea": "1800", "assesstot": "53640", "yearbuilt": "1945",
            "numfloors": "2", "unitsres": "1", "proxcode": "3"}


def test_each_bad_lot_is_rejected_with_its_reason():
    lots = pd.DataFrame([GOOD_LOT,
                         {**GOOD_LOT, "bbl": "400949002"},
                         {**GOOD_LOT, "bbl": "4009490023", "zipcode": "1137"},
                         {**GOOD_LOT, "bbl": "4009490024", "lotarea": "-2000"},
                         {**GOOD_LOT, "bbl": "4009490025", "yearbuilt": "3025"},
                         {**GOOD_LOT, "bbl": "4009490026", "proxcode": "7"},
                         {**GOOD_LOT, "bbl": "4009490027", "yearbuilt": "1729"}])
    clean, rejected = contract.check_lots(lots)
    assert set(clean["bbl"]) == {"4009490022", "4009490027"}  # a 1729 home is real, so it stays
    assert list(rejected["reason"]) == [
        "BBL must be 10 digits starting with 4 (Queens)",
        "ZIP must be a five-digit Queens ZIP",
        "lotarea must be a number, 0 or more",
        "year built must be 0 (unknown) or from 1600 to 2025",
        "proxcode must be 0, 1, 2 or 3",
    ]


def test_a_repeated_bbl_never_reaches_clean_data():
    clean, rejected = contract.check_lots(pd.DataFrame([GOOD_LOT, GOOD_LOT]))
    assert clean.empty and set(rejected["reason"]) == {"the same BBL appears more than once"}


def test_bad_sales_are_rejected_with_their_reason():
    sales = pd.read_csv(paths.BAD_RECORDS / "sales.csv", dtype=str)
    clean, rejected = contract.check_sales(sales)
    assert clean.empty
    assert set(rejected["reason"]) == {"sale date isn't a real date", "sale price must be a number, 0 or more",
                                      "BBL must be 10 digits starting with 4 (Queens)"}


def test_the_demo_bad_records_end_up_in_rejects_not_clean_data():
    rejects = pd.read_csv(paths.DATA / "rejects.csv", dtype=str)
    demo = rejects[rejects["source"].str.startswith("bad_records")]
    assert len(demo) == 7 and demo["reason"].str.len().gt(0).all()
    lots = pd.read_csv(paths.DATA / "lots.csv", dtype={"bbl": str})
    assert not lots["bbl"].str.startswith("49999").any()
    assert lots["bbl"].is_unique


def make_raw(folder):
    """A tiny copy of the raw files: three lots and four sales."""
    (folder / "pluto_24v2").mkdir(parents=True)
    pluto = pd.DataFrame([{**GOOD_LOT, "borough": "QN"},
                          {**GOOD_LOT, "borough": "QN", "bbl": "4009490023", "lotarea": "-5"},
                          {**GOOD_LOT, "borough": "BK", "bbl": "3009490022"}])
    with zipfile.ZipFile(folder / "pluto_24v2" / "nyc_pluto_24v2_csv.zip", "w") as archive:
        archive.writestr("pluto_24v2.csv", pluto.to_csv(index=False))
    for year in (2024, 2025):
        (folder / f"sales_{year}").mkdir()
        sales = pd.DataFrame({"BOROUGH": [4, 4], "BLOCK": [949, 949], "LOT": [22, 22],
                              "BUILDING CLASS CATEGORY": ["01 ONE FAMILY DWELLINGS"] * 2,
                              "SALE PRICE": [900_000, 5], "SALE DATE": pd.to_datetime([f"{year}-03-01", f"{year}-04-01"])})
        sales.to_excel(folder / f"sales_{year}" / f"{year}_queens.xlsx", startrow=6, index=False)
    training = folder / "develop.csv"
    pd.DataFrame({"building_class": ["A5"]}).to_csv(training, index=False)
    return training


def test_running_the_import_twice_adds_nothing(tmp_path):
    training = make_raw(tmp_path / "raw")
    out = tmp_path / "data"
    first = etl.run_import(tmp_path / "raw", out, training_table=training)
    files = {path.name: path.read_bytes() for path in out.glob("*.csv")}
    second = etl.run_import(tmp_path / "raw", out, training_table=training)
    assert first == second
    assert {path.name: path.read_bytes() for path in out.glob("*.csv")} == files
    lots = pd.read_csv(out / "lots.csv", dtype={"bbl": str})
    assert list(lots["bbl"]) == ["4009490022"]
    assert len(pd.read_csv(out / "sales.csv")) == 2  # the $5 sales are filtered out, not duplicated
