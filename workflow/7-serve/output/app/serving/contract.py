"""The data rules. A record that breaks one goes to the rejects file, never to clean data."""

import pandas as pd

LOT_SCHEMA = {
    "bbl": "string", "address": "string", "zipcode": "Int64", "bldgclass": "string",
    "bldgarea": "Float64", "lotarea": "Float64", "assesstot": "Float64", "yearbuilt": "Float64",
    "numfloors": "Float64", "unitsres": "Float64", "proxcode": "Float64",
}
SALE_SCHEMA = {"bbl": "string", "zipcode": "Int64", "sale_date": "string", "price": "Float64"}
NOT_NEGATIVE = ["bldgarea", "lotarea", "assesstot", "numfloors", "unitsres"]
SALE_YEARS = (2024, 2025)


def as_number(column):
    return pd.to_numeric(column, errors="coerce")


def bad_bbl(bbl):
    text = bbl.astype("string").str.strip()
    return ~text.str.fullmatch(r"4\d{9}").fillna(False)


def check_lots(lots):
    """Returns (clean lots in the fixed schema, rejected lots with a reason)."""
    reasons = pd.Series("", index=lots.index)

    def flag(broken, reason):
        reasons[broken & (reasons == "")] = reason

    zip_code = as_number(lots["zipcode"])
    flag(bad_bbl(lots["bbl"]), "BBL must be 10 digits starting with 4 (Queens)")
    flag(~zip_code.between(11000, 11699), "ZIP must be a five-digit Queens ZIP")
    flag(lots["bldgclass"].isna() | (lots["bldgclass"].astype("string").str.strip() == ""),
         "building class is blank")
    for name in NOT_NEGATIVE:
        value = as_number(lots[name])
        flag((value < 0) | (lots[name].notna() & value.isna()), f"{name} must be a number, 0 or more")
    year = as_number(lots["yearbuilt"])
    flag(~(year.isna() | (year == 0) | year.between(1600, 2025)) | (lots["yearbuilt"].notna() & year.isna()),
         "year built must be 0 (unknown) or from 1600 to 2025")
    proximity = as_number(lots["proxcode"])
    flag(~(proximity.isna() | proximity.isin([0, 1, 2, 3])), "proxcode must be 0, 1, 2 or 3")

    kept = lots[reasons == ""]
    repeated = kept["bbl"].duplicated(keep=False)
    reasons[kept.index[repeated]] = "the same BBL appears more than once"
    return finish(lots, reasons, LOT_SCHEMA)


def check_sales(sales):
    """Sales arrive with borough, block, lot, price and date. Returns (clean, rejected)."""
    reasons = pd.Series("", index=sales.index)

    def flag(broken, reason):
        reasons[broken & (reasons == "")] = reason

    parts = {name: as_number(sales[name]) for name in ("BOROUGH", "BLOCK", "LOT")}
    whole = pd.concat(parts, axis=1)
    usable = whole.notna().all(axis=1) & (whole % 1 == 0).all(axis=1)
    bbl = pd.Series(pd.NA, index=sales.index, dtype="string")
    bbl[usable] = (whole[usable].astype("int64").astype(str)
                   .agg(lambda row: f"{row['BOROUGH']}{int(row['BLOCK']):05d}{int(row['LOT']):04d}", axis=1))
    flag(bad_bbl(bbl.fillna("")), "BBL must be 10 digits starting with 4 (Queens)")
    day = pd.to_datetime(sales["SALE DATE"], errors="coerce")
    flag(day.isna(), "sale date isn't a real date")
    flag(day.notna() & ~day.dt.year.isin(SALE_YEARS), "sale date must be in 2024 or 2025")
    price = as_number(sales["SALE PRICE"])
    flag(price.isna() | (price < 0), "sale price must be a number, 0 or more")

    table = pd.DataFrame({"bbl": bbl, "category": sales["BUILDING CLASS CATEGORY"],
                          "sale_date": day.dt.strftime("%Y-%m-%d"), "price": price})
    clean = table[reasons == ""]
    rejected = sales[reasons != ""].assign(reason=reasons[reasons != ""])
    return clean, rejected


def finish(table, reasons, schema):
    clean = table.loc[reasons == "", list(schema)].copy()
    for name, kind in schema.items():
        if kind in ("Int64", "Float64"):
            clean[name] = as_number(clean[name]).astype(kind)
        else:
            clean[name] = clean[name].astype("string").str.strip()
    rejected = table[reasons != ""].assign(reason=reasons[reasons != ""])
    return clean, rejected
