# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "pandas==3.1.2", "numpy==2.5.5", "scikit-learn==1.10.0", "catboost==1.2.10",
#     "matplotlib==3.11.2", "pyyaml==6.0.4",
# ]
# ///
"""Explain the final score: split checks, what drives predictions, and calibration.

Run from the workspace folder, after score.py:
    uv run workflow/6-final-test/output/final/explain.py

It changes nothing about the model and doesn't replace the saved score.
"""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import yaml
from catboost import CatBoostClassifier, Pool
from sklearn.metrics import brier_score_loss

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUTPUT = Path(__file__).resolve().parent.parent
DATA = OUTPUT.parents[1] / "4-build-data" / "output" / "data"
PACKAGE = OUTPUT / "package"
EXPLAIN = OUTPUT / "explain"


def load(name):
    return pd.read_csv(DATA / name, dtype={"zip": str}, parse_dates=["sale_date"])


def psi(before, after):
    """0 = the same mix. Numbers go into ten groups set by January-June. Blanks get their own."""
    if pd.api.types.is_numeric_dtype(before):
        edges = np.unique(before.quantile(np.linspace(0, 1, 11)))
        edges[0], edges[-1] = -np.inf, np.inf
        before, after = pd.cut(before, edges), pd.cut(after, edges)
    before = before.astype(object).where(before.notna(), "missing").astype(str)
    after = after.astype(object).where(after.notna(), "missing").astype(str)
    groups = sorted(set(before) | set(after))
    share = lambda column: (column.value_counts(normalize=True)
                            .reindex(groups, fill_value=0).clip(lower=0.0001))
    old, new = share(before), share(after)
    return float(((new - old) * np.log(new / old)).sum())


def main():
    info = yaml.safe_load((PACKAGE / "model-info.yaml").read_text())
    names = info["features_in_order"]
    model = CatBoostClassifier().load_model(str(PACKAGE / info["model_file"]))
    develop, test = load("develop.csv"), load("locked_test.csv")
    saved = pd.read_csv(OUTPUT / "final-predictions.csv")
    EXPLAIN.mkdir(exist_ok=True)

    splits = pd.DataFrame({
        "feature": names,
        "psi": [psi(develop[name], test[name]) for name in names],
        "typical_jan_jun": [develop[name].median() if develop[name].dtype != object and name != "building_class"
                            else develop[name].mode()[0] for name in names],
        "typical_jul_dec": [test[name].median() if test[name].dtype != object and name != "building_class"
                            else test[name].mode()[0] for name in names],
    }).sort_values("psi", ascending=False)
    splits["psi"] = splits["psi"].round(4)
    splits.to_csv(EXPLAIN / "splits.csv", index=False)

    def shap_values(rows):
        pool = Pool(rows[names], cat_features=info["category_features"])
        return model.get_feature_importance(pool, type="ShapValues")

    values = shap_values(test)
    raw = model.predict(test[names], prediction_type="RawFormulaVal")
    assert np.allclose(values.sum(axis=1), raw), "SHAP values must add up to the prediction"

    random = np.random.default_rng(info["seed"])
    base = brier_score_loss(test["above_median"], model.predict_proba(test[names])[:, 1])
    rows = []
    for position, name in enumerate(names):
        worse = []
        for _ in range(10):
            mixed = test[names].copy()
            mixed[name] = random.permutation(mixed[name].to_numpy())
            worse.append(brier_score_loss(test["above_median"], model.predict_proba(mixed)[:, 1]) - base)
        row = {"feature": name, "brier_increase_when_scrambled": np.mean(worse),
               "average_shap_size": np.abs(values[:, position]).mean()}
        if name != "building_class":
            low, high = test[name].quantile([0.25, 0.75])
            row["push_when_low"] = values[(test[name] <= low).to_numpy(), position].mean()
            row["push_when_high"] = values[(test[name] >= high).to_numpy(), position].mean()
        rows.append(row)
    drivers = pd.DataFrame(rows).sort_values("average_shap_size", ascending=False).round(4)
    drivers.to_csv(EXPLAIN / "drivers.csv", index=False)

    by_class = (pd.DataFrame({"building_class": test["building_class"],
                              "push": values[:, names.index("building_class")]})
                .groupby("building_class")["push"].agg(["size", "mean"]).round(3)
                .query("size >= 50").sort_values("mean"))
    by_class.to_csv(EXPLAIN / "building-class.csv")

    example = json.loads((PACKAGE / "example.json").read_text())
    pushes = shap_values(pd.DataFrame([example["features"]]))[0]
    one_home = pd.DataFrame({"feature": ["starting point"] + names,
                             "value": [""] + [example["features"][name] for name in names],
                             "push": np.r_[pushes[-1], pushes[:-1]].round(3)})
    one_home.to_csv(EXPLAIN / "example-home.csv", index=False)

    groups = pd.cut(saved["predicted"], np.linspace(0, 1, 11), include_lowest=True)
    points = saved.groupby(groups, observed=True).agg(
        homes=("predicted", "size"), predicted=("predicted", "mean"), happened=("above_median", "mean"))
    points.round(3).to_csv(EXPLAIN / "calibration.csv", index_label="group")
    figure, axis = plt.subplots(figsize=(5.5, 5.5))
    axis.plot([0, 1], [0, 1], linestyle="--", color="grey", label="Perfect")
    axis.plot(points["predicted"], points["happened"], marker="o", label="Final model")
    for _, point in points.iterrows():
        axis.annotate(f"{int(point['homes'])}", (point["predicted"], point["happened"]),
                      textcoords="offset points", xytext=(7, -13), fontsize=8)
    axis.set(xlim=(0, 1), ylim=(0, 1), xlabel="Predicted chance of selling above median",
             ylabel="Share that really did", title="July–December (numbers = homes in each group)")
    axis.legend()
    figure.tight_layout()
    figure.savefig(EXPLAIN / "calibration.png", dpi=150)

    for title, table in (("SPLITS", splits), ("DRIVERS", drivers), ("CLASS", by_class),
                         ("EXAMPLE HOME", one_home), ("CALIBRATION", points.round(3))):
        print(f"\n{title}\n{table.to_string()}")


if __name__ == "__main__":
    main()
