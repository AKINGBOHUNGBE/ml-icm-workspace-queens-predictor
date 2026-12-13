# /// script
# requires-python = "==3.12.*"
# dependencies = ["catboost==1.2.10", "pandas==3.1.2", "numpy==2.5.5", "pyyaml==6.0.4"]
# ///
"""Load the package the way the app will, using nothing else, and rebuild the saved example.

Run from the workspace folder:
    uv run workflow/6-final-test/output/final/check_package.py
"""

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import yaml
from catboost import CatBoostClassifier

PACKAGE = Path(__file__).resolve().parent.parent / "package"
sys.path.insert(0, str(PACKAGE))
import features  # noqa: E402

info = yaml.safe_load((PACKAGE / "model-info.yaml").read_text())
example = json.loads((PACKAGE / "example.json").read_text())
model = CatBoostClassifier().load_model(str(PACKAGE / info["model_file"]))

zip_code = int(example["lot"]["zipcode"])
sales = [(date.fromisoformat(day), price) for day, price in example["comparison_sales"]]
built = features.build_features(
    example["lot"], date.fromisoformat(example["request"]["sale_date"]),
    {zip_code: example["typical_sizes_in_zip"]}, {zip_code: sales})
row = pd.DataFrame([built])[info["features_in_order"]]
probability = float(model.predict_proba(row)[0, 1])

same_features = built == example["features"]
same_answer = abs(probability - example["response"]["probability_above_median"]) < 1e-9
print("Same features:", same_features, "| Same prediction:", same_answer)
sys.exit(0 if same_features and same_answer else 1)
