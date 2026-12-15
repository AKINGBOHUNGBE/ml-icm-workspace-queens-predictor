"""Save training's own data (from Stage 4's code) as small reference files for the tests.

Run once from the workspace folder, with the raw files present:
    uv run --with-requirements workflow/7-serve/output/app/requirements.txt \
        workflow/7-serve/output/app/tests/make_reference.py
"""

import sys
from pathlib import Path

import pandas as pd

APP = Path(__file__).resolve().parent.parent
FIXTURES = APP / "tests" / "fixtures"
sys.path.insert(0, str(APP))
from serving import paths  # noqa: E402

sys.path.insert(0, str(paths.WORKFLOW / "4-build-data" / "output" / "pipeline"))
import build  # noqa: E402
import features  # noqa: E402


def main():
    lots = build.load_pluto()
    eligible = build.find_eligible(build.load_sales(), lots)
    eligible["bbl"] = ("4" + eligible["block"].astype(int).map("{:05d}".format)
                       + eligible["lot"].astype(int).map("{:04d}".format))
    sales = (eligible.rename(columns={"SALE PRICE": "price"})
             .assign(sale_date=eligible["SALE DATE"].dt.strftime("%Y-%m-%d"))
             [["bbl", "zipcode", "sale_date", "price"]]
             .sort_values(["zipcode", "sale_date", "bbl", "price"], ignore_index=True))
    sales.to_csv(FIXTURES / "training_sales.csv", index=False)

    typical = features.typical_sizes(lots.to_dict("records"))
    (pd.DataFrame.from_dict(typical, orient="index").rename_axis("zipcode").sort_index()
     .reset_index().to_csv(FIXTURES / "training_typical_sizes.csv", index=False))

    rows = pd.read_csv(paths.TRAINING_TABLE, dtype={"zip": str}).sample(40, random_state=7)
    rows["bbl"] = "4" + rows["block"].map("{:05d}".format) + rows["lot"].map("{:04d}".format)
    rows.drop(columns="above_median").to_csv(FIXTURES / "parity_sample.csv", index=False)
    print(len(sales), "sales,", len(typical), "ZIPs,", len(rows), "sample rows")


if __name__ == "__main__":
    main()
