"""Load the package once, then answer requests: lookup -> features.py -> model."""

import sys
from datetime import date

import pandas as pd
import yaml
from catboost import CatBoostClassifier

from serving import paths
from serving.lookup import Lookup

sys.path.insert(0, str(paths.PACKAGE))
import features  # noqa: E402  (the package's copy of the Stage 4 feature module)

BREEZY_POINT = 11697


class ServingError(Exception):
    def __init__(self, status, error, message, **extra):
        super().__init__(message)
        self.status, self.body = status, {"error": error, "message": message, **extra}


def missing_to_none(record):
    return {name: (None if pd.isna(value) else value) for name, value in record.items()}


class Predictor:
    def __init__(self, package=paths.PACKAGE, data=paths.DATA):
        self.info = yaml.safe_load((package / "model-info.yaml").read_text())
        self.model = CatBoostClassifier().load_model(str(package / self.info["model_file"]))
        lots = pd.read_csv(data / "lots.csv", dtype={"bbl": str})
        self.lots = [missing_to_none(lot) for lot in lots.to_dict("records")]
        self.by_bbl = {lot["bbl"]: lot for lot in self.lots}
        self.lookup = Lookup(self.lots)
        typical = pd.read_csv(data / "typical_sizes.csv").set_index("zipcode")
        self.typical = {int(zip_code): row.dropna().to_dict() for zip_code, row in typical.iterrows()}
        sales = pd.read_csv(data / "sales.csv", parse_dates=["sale_date"])
        self.sales = {int(zip_code): list(zip(group["sale_date"].dt.date, group["price"]))
                      for zip_code, group in sales.groupby("zipcode")}
        classes = pd.read_csv(data / "supported_classes.csv")["building_class"]
        self.supported_classes = set(classes)

    def find_lot(self, address):
        found = self.lookup.find(address)
        if not found:
            raise ServingError(404, "address_not_found",
                               "No Queens lot matches this address. Check the house number and street.")
        if len(found) > 1:
            raise ServingError(409, "ambiguous_address",
                               "This address matches several lots. Add the ZIP code.",
                               matches=[{"bbl": lot["bbl"], "zip": str(lot["zipcode"])} for lot in found])
        return found[0]

    def features_for(self, lot, sale_date):
        """The serving side of the parity test: one lot and a date in, features out."""
        zip_code = int(lot["zipcode"])
        return features.build_features(lot, sale_date, self.typical, {zip_code: self.sales.get(zip_code, [])})

    def predict(self, address, sale_date: date):
        if sale_date.year != 2025:
            raise ServingError(422, "date_not_supported", "We can only answer for sale dates in 2025.")
        found = self.lookup.find(address)
        if found and all(int(lot["zipcode"]) == BREEZY_POINT for lot in found):
            raise ServingError(422, "area_not_supported",
                               "Breezy Point homes share large lots, so we can't predict them.")
        lot = self.find_lot(address)
        zip_code = int(lot["zipcode"])
        if lot["bldgclass"] not in self.supported_classes or zip_code not in self.typical:
            raise ServingError(422, "not_a_family_home", "This lot isn't a one- to three-family home.")
        _, count = features.comparison_median(zip_code, sale_date, self.sales)
        if count < features.MIN_COMPARISON_SALES:
            raise ServingError(422, "too_few_sales", "Not enough recent sales in this ZIP to compare with.")

        built = self.features_for(lot, sale_date)
        row = pd.DataFrame([built])[self.info["features_in_order"]]
        probability = float(self.model.predict_proba(row)[0, 1])
        return {
            "probability_above_median": round(probability, 4),
            "class": int(probability >= self.info["decision_threshold"]),
            "zip_median_price": round(built["zip_median_price"]),
            "comparison_sales": count,
            "bbl": lot["bbl"],
            "matched_address": lot["address"],
            "zip": str(zip_code),
            "model_version": self.info["model_version"],
            "pluto_version": self.info["pluto_version"],
        }
