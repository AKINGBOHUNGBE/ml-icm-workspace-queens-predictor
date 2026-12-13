# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "pandas==3.1.2", "numpy==2.5.5", "scikit-learn==1.10.0", "catboost==1.2.10",
#     "optuna==5.1.0", "shap==0.54.1", "matplotlib==3.11.2", "pyyaml==6.0.4",
# ]
# ///
"""Run one experiment from its config and save the results beside it.

Run from the workspace folder:
    uv run workflow/5-experiment/output/experiment/run.py workflow/5-experiment/output/runs/<run>/config.yaml

Add --rehearse to test the code on scrambled labels. It saves nothing and shows no real score.
"""

import argparse
import json
from pathlib import Path

import matplotlib
import numpy as np
import optuna
import pandas as pd
import yaml
from sklearn.metrics import brier_score_loss, roc_auc_score

import models

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUTPUT = Path(__file__).resolve().parent.parent
DEVELOP = OUTPUT.parents[1] / "4-build-data" / "output" / "data" / "develop.csv"
TEST_MONTHS = (3, 4, 5, 6)  # each round trains on every month before its test month
EXPECTED_ROWS = {3: (1224, 584), 4: (1808, 627), 5: (2435, 657), 6: (3092, 631)}


def load_develop():
    table = pd.read_csv(DEVELOP, dtype={"zip": str}, parse_dates=["sale_date"])
    table["month"] = table["sale_date"].dt.month
    if table["sale_date"].dt.year.ne(2025).any() or table["month"].max() > 6:
        raise ValueError("develop.csv holds sales from outside January-June 2025")
    return table


def make_rounds(table):
    rounds = [(month, table[table["month"] < month], table[table["month"] == month])
              for month in TEST_MONTHS]
    for month, train, test in rounds:
        if (len(train), len(test)) != EXPECTED_ROWS[month]:
            raise ValueError(f"Month {month}: got {len(train)} and {len(test)} rows, "
                             f"expected {EXPECTED_ROWS[month]}")
    return rounds


def score(config, rounds, settings, selection=None, chosen_before=None):
    """Train and test on each round. Everything learned comes from that round's training months.

    chosen_before remembers each round's features, so tuning doesn't pick the same ones every try.
    """
    chosen_before = {} if chosen_before is None else chosen_before
    scored = []
    for month, train, test in rounds:
        chosen = config["features"]
        if selection:
            if month not in chosen_before:
                chosen_before[month] = models.select_features(
                    train, chosen, config["seed"], **selection)
            chosen = chosen_before[month]
        model = models.build(config["model"], chosen, settings, config["seed"])
        model.fit(train, train["above_median"])
        predicted = model.predict(test)
        scored.append({
            "month": month, "model": model, "features": chosen, "test": test, "predicted": predicted,
            "brier": brier_score_loss(test["above_median"], predicted),
            "auc": roc_auc_score(test["above_median"], predicted),
        })
    return scored


def average_brier(scored):
    return float(np.mean([one["brier"] for one in scored]))


def try_versions(config, rounds):
    """Score every version the config asks for. Returns the best one and a table of all of them."""
    settings = config.get("settings") or {}
    tried = []

    if config.get("tuning"):
        chosen_before = {}

        def one_try(trial):
            picked = {name: models.suggest(trial, name, space)
                      for name, space in config["tuning"]["search"].items()}
            scored = score(config, rounds, {**settings, **picked}, config.get("selection"),
                           chosen_before)
            tried.append(({**settings, **picked}, config.get("selection"), scored))
            return average_brier(scored)

        optuna.logging.set_verbosity(optuna.logging.WARNING)
        study = optuna.create_study(sampler=optuna.samplers.TPESampler(seed=config["seed"]))
        study.optimize(one_try, n_trials=config["tuning"]["tries"])
    else:
        for selection in config.get("selections") or [config.get("selection")]:
            tried.append((settings, selection, score(config, rounds, settings, selection)))

    versions = pd.DataFrame([
        {"version": number, **used, **(selection or {}), "brier": average_brier(scored),
         **{f"month_{one['month']}": one["brier"] for one in scored}}
        for number, (used, selection, scored) in enumerate(tried, start=1)
    ])
    versions["best_so_far"] = versions["brier"].cummin()
    return tried[int(versions["brier"].idxmin())], versions


def permutation_importance(scored, seed, repeats=10):
    """How much worse Brier gets when one feature is scrambled in the test month."""
    random = np.random.default_rng(seed)
    rows = []
    for one in scored:
        for feature in one["features"]:
            for _ in range(repeats):
                mixed = one["test"].copy()
                mixed[feature] = random.permutation(mixed[feature].to_numpy())
                worse = brier_score_loss(mixed["above_median"], one["model"].predict(mixed))
                rows.append({"feature": feature, "brier_increase": worse - one["brier"]})
    return (pd.DataFrame(rows).groupby("feature")["brier_increase"].mean()
            .sort_values(ascending=False).round(5).reset_index())


def plot_calibration(predictions, name, path):
    groups = pd.cut(predictions["predicted"], np.linspace(0, 1, 11), include_lowest=True)
    points = predictions.groupby(groups, observed=True).agg(
        predicted=("predicted", "mean"), happened=("above_median", "mean"),
        homes=("above_median", "size"))
    figure, axis = plt.subplots(figsize=(5.5, 5.5))
    axis.plot([0, 1], [0, 1], linestyle="--", color="grey", label="Perfect")
    axis.plot(points["predicted"], points["happened"], marker="o", label=name)
    for _, point in points.iterrows():
        axis.annotate(f"{int(point['homes'])}", (point["predicted"], point["happened"]),
                      textcoords="offset points", xytext=(6, -12), fontsize=8)
    axis.set(xlim=(0, 1), ylim=(0, 1), xlabel="Predicted chance of selling above median",
             ylabel="Share that really did", title="Calibration (numbers = homes in each group)")
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def save(config, folder, rounds, best, versions):
    settings, selection, scored = best
    results = folder / "results"
    results.mkdir(exist_ok=True)
    constant = [brier_score_loss(test["above_median"], [train["above_median"].mean()] * len(test))
                for _, train, test in rounds]
    metrics = {
        "run": folder.name,
        "brier": round(average_brier(scored), 5),
        "brier_spread": round(float(np.std([one["brier"] for one in scored])), 5),
        "auc": round(float(np.mean([one["auc"] for one in scored])), 4),
        "always_the_share_brier": round(float(np.mean(constant)), 5),
        "versions_tried": len(versions),
        "settings": settings,
        "selection": selection,
        "rounds": [{"test_month": one["month"], "brier": round(one["brier"], 5),
                    "auc": round(one["auc"], 4), "features": one["features"]} for one in scored],
    }
    (results / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    versions.round(5).to_csv(results / "versions.csv", index=False)

    predictions = pd.concat([
        one["test"][["block", "lot", "sale_date", "above_median"]].assign(predicted=one["predicted"])
        for one in scored])
    predictions["predicted"] = predictions["predicted"].round(5)
    predictions.to_csv(results / "predictions.csv", index=False)
    plot_calibration(predictions, folder.name, results / "calibration.png")
    permutation_importance(scored, config["seed"]).to_csv(results / "importance.csv", index=False)
    if config["model"] != "home_type":
        last_train = rounds[-1][1]
        models.usefulness(last_train, config["features"], config["seed"]).round(4).to_csv(
            results / "gain_and_l1.csv", index=False)
    return metrics


def write_results_table():
    """One row per finished run, compared with the benchmark."""
    found = {path.parent.parent.name: json.loads(path.read_text())
             for path in sorted((OUTPUT / "runs").glob("*/results/metrics.json"))}
    benchmark = found.get("0-home-type")
    lines = ["# Results", "", "Written by `experiment/run.py`. Lower Brier is better. "
             "Spread is how much it varies across the four rounds.", "",
             "| Run | Brier | Spread | Gain over benchmark | Rounds won vs benchmark | ROC AUC | Versions | What it showed |",
             "|---|---|---|---|---|---|---|---|"]
    for name, one in found.items():
        gain = won = "–"
        if benchmark and name != "0-home-type":
            gain = f"{benchmark['brier'] - one['brier']:+.4f}"
            won = f"{sum(a['brier'] < b['brier'] for a, b in zip(one['rounds'], benchmark['rounds']))} of 4"
        finding = OUTPUT / "runs" / name / "finding.md"
        showed = finding.read_text().strip() if finding.exists() else "_not written yet_"
        lines.append(f"| `{name}` | {one['brier']:.4f} | {one['brier_spread']:.4f} | {gain} | {won} | "
                     f"{one['auc']:.3f} | {one['versions_tried']} | {showed} |")
    (OUTPUT / "results.md").write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config", type=Path)
    parser.add_argument("--rehearse", action="store_true")
    options = parser.parse_args()
    config = yaml.safe_load(options.config.read_text())
    table = load_develop()

    if options.rehearse:
        table["above_median"] = np.random.default_rng(0).permutation(table["above_median"])
        (_, _, scored), versions = try_versions(config, make_rounds(table))
        permutation_importance(scored, config["seed"], repeats=1)
        print(f"REHEARSAL on scrambled labels: {len(versions)} version(s), "
              f"Brier {average_brier(scored):.4f}, AUC {np.mean([o['auc'] for o in scored]):.3f}")
        return

    if not str(config.get("prediction") or "").strip():
        raise SystemExit("Write your prediction in the config before running it.")
    rounds = make_rounds(table)
    best, versions = try_versions(config, rounds)
    metrics = save(config, options.config.resolve().parent, rounds, best, versions)
    write_results_table()
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
