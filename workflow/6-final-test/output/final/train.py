# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "pandas==3.1.2", "numpy==2.5.5", "scikit-learn==1.10.0", "catboost==1.2.10",
#     "openpyxl==3.1.5", "pyyaml==6.0.4",
# ]
# ///
"""Train the Stage 5 winner on all of January-June and build the package for serving.

Run from the workspace folder:
    uv run workflow/6-final-test/output/final/train.py

It never opens the locked test.
"""

import json
import shutil
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import yaml

OUTPUT = Path(__file__).resolve().parent.parent
WORKFLOW = OUTPUT.parents[1]
PIPELINE = WORKFLOW / "4-build-data" / "output" / "pipeline"
EXPERIMENT = WORKFLOW / "5-experiment" / "output"
WINNER = EXPERIMENT / "runs" / "5b-catboost-tuned"
PACKAGE = OUTPUT / "package"
sys.path[:0] = [str(PIPELINE), str(EXPERIMENT / "experiment")]

import build  # noqa: E402
import features  # noqa: E402
import models  # noqa: E402

EXAMPLE_ADDRESS = "19-24 81 STREET, QUEENS, NY 11370"
EXAMPLE_LOT = {"block": 949, "lot": 22}
EXAMPLE_DATE = date(2025, 6, 15)


def example_inputs():
    """The Stage 1 example request, with everything features.py needs to rebuild it."""
    lots = build.load_pluto()
    eligible = build.find_eligible(build.load_sales(), lots)
    found = lots[(lots["block"] == EXAMPLE_LOT["block"]) & (lots["lot"] == EXAMPLE_LOT["lot"])]
    lot = json.loads(found.iloc[0][build.LOT_KEYS + build.LOT_FACTS].to_json())
    zip_code = int(lot["zipcode"])
    nearby = eligible[eligible["zipcode"] == zip_code].sort_values(["sale_date", "SALE PRICE"])
    sales = [(day, float(price)) for day, price in zip(nearby["sale_date"], nearby["SALE PRICE"])
             if features.year_before(EXAMPLE_DATE) <= day < EXAMPLE_DATE]
    typical = features.typical_sizes(lots[lots["zipcode"] == zip_code].to_dict("records"))
    return lot, zip_code, typical[zip_code], sales


def main():
    config = yaml.safe_load((WINNER / "config.yaml").read_text())
    settings = json.loads((WINNER / "results" / "metrics.json").read_text())["settings"]
    develop = pd.read_csv(build.DEVELOP, dtype={"zip": str}, parse_dates=["sale_date"])
    if len(develop) != 3723 or develop["sale_date"].max() > pd.Timestamp("2025-06-30"):
        raise ValueError("develop.csv isn't the 3,723 January-June rows")

    chosen = models.select_features(develop, config["features"], config["seed"], **config["selection"])
    model = models.build("catboost", chosen, settings, config["seed"])
    model.fit(develop, develop["above_median"])

    PACKAGE.mkdir(exist_ok=True)
    model.model.save_model(str(PACKAGE / "model.cbm"))
    shutil.copy(PIPELINE / "features.py", PACKAGE / "features.py")
    info = {
        "model_version": "1.0.0",
        "model": "CatBoost classifier",
        "model_file": "model.cbm",
        "predicts": "chance that a home sells above the median of its ZIP's last 12 months of sales",
        "trained_on": {"from": "2025-01-01", "to": "2025-06-30", "rows": len(develop)},
        "pluto_version": "24v2",
        "features_in_order": chosen,
        "category_features": [name for name in chosen if name in models.CATEGORIES],
        "decision_threshold": 0.5,
        "minimum_comparison_sales": features.MIN_COMPARISON_SALES,
        "unsupported_zips": [build.BREEZY_POINT],
        "settings": settings,
        "seed": config["seed"],
        "libraries": {"python": "3.12", "catboost": "1.2.10", "pandas": "3.1.2"},
    }
    (PACKAGE / "model-info.yaml").write_text(yaml.safe_dump(info, sort_keys=False))

    lot, zip_code, typical, sales = example_inputs()
    built = features.build_features(lot, EXAMPLE_DATE, {zip_code: typical}, {zip_code: sales})
    probability = float(model.predict(pd.DataFrame([built]))[0])
    example = {
        "request": {"address": EXAMPLE_ADDRESS, "sale_date": EXAMPLE_DATE.isoformat()},
        "lot": lot,
        "typical_sizes_in_zip": typical,
        "comparison_sales": [[day.isoformat(), price] for day, price in sales],
        "features": built,
        "response": {
            "probability_above_median": probability,
            "class": int(probability >= info["decision_threshold"]),
            "zip_median_price": built["zip_median_price"],
        },
    }
    (PACKAGE / "example.json").write_text(json.dumps(example, indent=2) + "\n")
    print("Features kept:", ", ".join(chosen))
    print("Example:", json.dumps({**example["request"], **example["response"]}))


if __name__ == "__main__":
    main()
