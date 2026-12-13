"""The one recipe for turning a home and a sale date into its 10 features.

Training and the app both import this file, so they always build the same features.
It uses only plain Python, so it works anywhere.

Two lookup tables go in with each home:
  typical  {zip: {"bldgarea": ..., "lotarea": ..., "assesstot": ...}}  from typical_sizes()
  sales    {zip: [(sale date, price), ...]}                            earlier eligible sales
"""

import math
from datetime import date
from statistics import median

MIN_COMPARISON_SALES = 20
COMPARED_WITH_ZIP = ("bldgarea", "lotarea", "assesstot")
ATTACHMENT = {0: "not available", 1: "detached", 2: "semi-attached", 3: "attached"}

FEATURES = [
    "building_size_vs_zip",
    "lot_size_vs_zip",
    "assessed_value_vs_zip",
    "building_class",
    "building_age",
    "floors",
    "floor_area_per_home",
    "attachment",
    "zip_median_price",
    "zip",
]


def known(value):
    """PLUTO uses 0 for unknown, so 0 and blanks both become None (missing)."""
    if value is None or math.isnan(float(value)) or float(value) <= 0:
        return None
    return float(value)


def divide(top, bottom):
    return None if top is None or bottom is None else top / bottom


def typical_sizes(lots):
    """Each ZIP's median size and value, over its one- to three-family homes in PLUTO."""
    values = {}
    for lot in lots:
        building_class = str(lot["bldgclass"])
        if building_class[:1] not in ("A", "B") and building_class != "C0":
            continue
        for column in COMPARED_WITH_ZIP:
            value = known(lot[column])
            if value is not None:
                by_column = values.setdefault(int(lot["zipcode"]), {})
                by_column.setdefault(column, []).append(value)
    return {
        zip_code: {column: median(found) for column, found in by_column.items()}
        for zip_code, by_column in values.items()
    }


def year_before(day):
    try:
        return day.replace(year=day.year - 1)
    except ValueError:  # 29 February
        return day.replace(year=day.year - 1, day=28)


def comparison_median(zip_code, sale_date, sales):
    """Median price and number of sales from a year before the date, up to the day before it."""
    start = year_before(sale_date)
    prices = [price for day, price in sales.get(zip_code, []) if start <= day < sale_date]
    return (median(prices) if prices else None), len(prices)


def build_features(lot, sale_date, typical, sales):
    """One PLUTO lot and one date in, the 10 features out. None means missing."""
    if type(sale_date) is not date:
        raise TypeError("sale_date must be a plain date")
    zip_code = int(lot["zipcode"])
    if zip_code not in typical:
        raise ValueError(f"No typical home sizes for ZIP {zip_code}")
    zip_median, count = comparison_median(zip_code, sale_date, sales)
    if count < MIN_COMPARISON_SALES:
        raise ValueError(
            f"Only {count} comparison sales in ZIP {zip_code} before {sale_date}; "
            f"{MIN_COMPARISON_SALES} are needed"
        )

    vs_zip = {
        column: divide(known(lot[column]), typical[zip_code].get(column))
        for column in COMPARED_WITH_ZIP
    }
    year_built = known(lot["yearbuilt"])
    return {
        "building_size_vs_zip": vs_zip["bldgarea"],
        "lot_size_vs_zip": vs_zip["lotarea"],
        "assessed_value_vs_zip": vs_zip["assesstot"],
        "building_class": str(lot["bldgclass"]),
        "building_age": None if year_built is None else sale_date.year - int(year_built),
        "floors": known(lot["numfloors"]),
        "floor_area_per_home": divide(known(lot["bldgarea"]), known(lot["unitsres"])),
        "attachment": ATTACHMENT[int(known(lot["proxcode"]) or 0)],
        "zip_median_price": float(zip_median),
        "zip": str(zip_code),
    }
