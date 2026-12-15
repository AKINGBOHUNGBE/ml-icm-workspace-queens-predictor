"""Serving must build exactly the features training built. The most important tests here."""

import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from serving import paths

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLE = pd.read_csv(FIXTURES / "parity_sample.csv", dtype={"bbl": str, "zip": str})


def test_saved_example_gets_the_same_features_and_prediction(predictor):
    example = json.loads((paths.PACKAGE / "example.json").read_text())
    request = example["request"]
    lot = predictor.find_lot(request["address"])
    assert lot["bbl"] == "4009490022"
    assert predictor.features_for(lot, date.fromisoformat(request["sale_date"])) == example["features"]
    answer = predictor.predict(request["address"], date.fromisoformat(request["sale_date"]))
    assert answer["probability_above_median"] == round(example["response"]["probability_above_median"], 4)


@pytest.mark.parametrize("row", SAMPLE.to_dict("records"), ids=lambda row: f"{row['bbl']}-{row['sale_date']}")
def test_training_rows_get_the_same_features(predictor, row):
    lot = predictor.by_bbl[row["bbl"]]
    built = predictor.features_for(lot, date.fromisoformat(row["sale_date"]))
    for name, value in built.items():
        expected = row[name]
        if pd.isna(expected):
            assert value is None, name
        else:
            if isinstance(value, (int, float)):
                assert value == pytest.approx(float(expected), rel=1e-12), name
            else:
                assert str(value) == str(expected), name


def test_the_rules_keep_every_sale_training_used():
    served = pd.read_csv(paths.DATA / "sales.csv", dtype={"bbl": str})
    trained = pd.read_csv(FIXTURES / "training_sales.csv", dtype={"bbl": str})
    pd.testing.assert_frame_equal(served, trained)


def test_every_zip_has_the_same_typical_home_as_training():
    served = pd.read_csv(paths.DATA / "typical_sizes.csv")
    trained = pd.read_csv(FIXTURES / "training_typical_sizes.csv")
    pd.testing.assert_frame_equal(served, trained)
