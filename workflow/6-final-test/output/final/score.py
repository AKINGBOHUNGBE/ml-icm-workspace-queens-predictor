# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "pandas==3.1.2", "numpy==2.5.5", "scikit-learn==1.10.0", "catboost==1.2.10", "pyyaml==6.0.4",
# ]
# ///
"""Score the packaged model on the locked test, ONE time.

Run from the workspace folder:
    uv run workflow/6-final-test/output/final/score.py --prediction "what you expect"

Once a score is saved, this refuses to run again.
Add --rehearse to test the code on June, which the model has already seen. It saves nothing.
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import yaml
from catboost import CatBoostClassifier
from sklearn.metrics import brier_score_loss, roc_auc_score

OUTPUT = Path(__file__).resolve().parent.parent
WORKFLOW = OUTPUT.parents[1]
DATA = WORKFLOW / "4-build-data" / "output" / "data"
SCORE = OUTPUT / "final-score.json"
PREDICTIONS = OUTPUT / "final-predictions.csv"
sys.path.insert(0, str(WORKFLOW / "5-experiment" / "output" / "experiment"))

import models  # noqa: E402


def load(name):
    return pd.read_csv(DATA / name, dtype={"zip": str}, parse_dates=["sale_date"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prediction", default="")
    parser.add_argument("--rehearse", action="store_true")
    options = parser.parse_args()
    if not options.rehearse:
        if SCORE.exists():
            sys.exit("The locked test has already been scored. It can only be scored once.")
        if not options.prediction.strip():
            sys.exit("Write your prediction first, with --prediction.")

    package = OUTPUT / "package"
    info = yaml.safe_load((package / "model-info.yaml").read_text())
    model = CatBoostClassifier().load_model(str(package / info["model_file"]))
    develop = load("develop.csv")
    benchmark = models.HomeType().fit(develop, develop["above_median"])

    if options.rehearse:
        test = develop[develop["sale_date"].dt.month == 6]
    else:
        test = load("locked_test.csv")
        if len(test) != 4120 or test["sale_date"].min() < pd.Timestamp("2025-07-01"):
            sys.exit("locked_test.csv isn't the 4,120 July-December rows")

    answers = test["above_median"]
    predicted = {
        "model": model.predict_proba(test[info["features_in_order"]])[:, 1],
        "home_type_rule": benchmark.predict(test),
        "always_the_share": [develop["above_median"].mean()] * len(test),
    }
    result = {
        "prediction_before_scoring": options.prediction,
        "model_version": info["model_version"],
        "rows": len(test),
        "share_of_ones": round(float(answers.mean()), 4),
        "scores": {name: {"brier": round(brier_score_loss(answers, values), 5),
                          "auc": round(roc_auc_score(answers, values), 4)}
                   for name, values in predicted.items()},
        "by_month": {str(month): round(brier_score_loss(group["above_median"], group["predicted"]), 5)
                     for month, group in test.assign(predicted=predicted["model"])
                     .groupby(test["sale_date"].dt.month)},
    }
    if options.rehearse:
        print("REHEARSAL on June, already seen in training, so this score means nothing")
    else:
        with SCORE.open("x") as file:
            file.write(json.dumps(result, indent=2) + "\n")
        (test[["block", "lot", "sale_date", "above_median"]]
         .assign(predicted=predicted["model"], home_type_rule=predicted["home_type_rule"])
         .to_csv(PREDICTIONS, index=False))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
