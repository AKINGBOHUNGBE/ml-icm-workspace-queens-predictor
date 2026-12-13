"""The models, and the feature selection from Stage 3d."""

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

CATEGORIES = ["building_class", "attachment", "zip"]
LOGGED = ["building_size_vs_zip", "lot_size_vs_zip", "assessed_value_vs_zip", "floor_area_per_home"]
COMMON_CLASSES = ["A0", "A1", "A2", "A5", "A9", "B1", "B2", "B3", "C0", "S2"]
ATTACHMENTS = ["detached", "semi-attached", "attached"]  # "not available" gets a no in all three


class HomeType:
    """The benchmark: the share of homes above median for each home type."""

    def fit(self, rows, labels):
        self.shares = labels.groupby(self.types(rows)).mean()
        return self

    def predict(self, rows):
        predicted = self.types(rows).map(self.shares)
        if predicted.isna().any():
            raise ValueError("A home type in the test month never appeared in training")
        return predicted.to_numpy()

    @staticmethod
    def types(rows):
        def home_type(building_class):
            if building_class[0] in "AB":
                return building_class[0]
            return "C0" if building_class == "C0" else "other"
        return rows["building_class"].map(home_type)


def group_rare_classes(column):
    return column.where(column.isin(COMMON_CLASSES), "other")


class Logistic:
    """Fill blanks, log, scale and one-hot encode, then logistic regression."""

    def __init__(self, features, settings, seed):
        if "zip" in features:
            raise ValueError("Logistic regression doesn't use ZIP (Stage 3c)")
        logged = [name for name in features if name in LOGGED]
        plain = [name for name in features if name not in LOGGED + CATEGORIES]
        steps = [
            ("logged", make_pipeline(SimpleImputer(strategy="median"),
                                     FunctionTransformer(np.log), StandardScaler()), logged),
            ("plain", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), plain),
        ]
        if "building_class" in features:
            steps.append(("class", make_pipeline(
                FunctionTransformer(group_rare_classes),
                OneHotEncoder(categories=[COMMON_CLASSES + ["other"]], sparse_output=False),
            ), ["building_class"]))
        if "attachment" in features:
            steps.append(("attachment", OneHotEncoder(
                categories=[ATTACHMENTS], handle_unknown="ignore", sparse_output=False),
                ["attachment"]))
        self.features = features
        self.pipeline = make_pipeline(
            ColumnTransformer(steps),
            LogisticRegression(solver="saga", max_iter=10_000, random_state=seed, **settings))

    def fit(self, rows, labels):
        self.pipeline.fit(rows[self.features], labels)
        return self

    def predict(self, rows):
        return self.pipeline.predict_proba(rows[self.features])[:, 1]

    def weights(self):
        """Total size of each feature's weights, adding up its yes/no columns."""
        total = dict.fromkeys(self.features, 0.0)
        column = 0
        sizes = {"building_class": len(COMMON_CLASSES) + 1, "attachment": len(ATTACHMENTS)}
        weights = np.abs(self.pipeline[-1].coef_[0])
        for _, _, names in self.pipeline[0].transformers:
            for name in names:
                width = sizes.get(name, 1)
                total[name] = float(weights[column:column + width].sum())
                column += width
        if column != len(weights):
            raise ValueError("Weights don't line up with the features")
        return total


class CatBoost:
    def __init__(self, features, settings, seed):
        self.features = features
        self.model = CatBoostClassifier(
            cat_features=[name for name in features if name in CATEGORIES], random_seed=seed,
            thread_count=8, verbose=False, allow_writing_files=False, **settings)

    def fit(self, rows, labels):
        self.model.fit(rows[self.features], labels)
        return self

    def predict(self, rows):
        return self.model.predict_proba(rows[self.features])[:, 1]


def build(model, features, settings, seed):
    if model == "home_type":
        return HomeType()
    return {"logistic": Logistic, "catboost": CatBoost}[model](list(features), settings, seed)


def usefulness(train, features, seed):
    """CatBoost's importance for each feature, with L1 as a second opinion."""
    labels = train["above_median"]
    gain = CatBoost(list(features), {}, seed).fit(train, labels).model.get_feature_importance()
    without_zip = [name for name in features if name != "zip"]
    l1 = Logistic(without_zip, {"alpha": 20, "l1_ratio": 1}, seed).fit(train, labels).weights()
    table = pd.DataFrame({"feature": features, "catboost_gain": gain})
    table["l1_weight"] = table["feature"].map(l1)
    return table.sort_values("catboost_gain", ascending=False, ignore_index=True)


def select_features(train, features, seed, keep, overlap_limit):
    """Take features in order of gain, skipping any that overlap too much with one already kept."""
    overlap = train[[name for name in features if name not in CATEGORIES]].corr("spearman").abs()
    kept = []
    for name in usefulness(train, features, seed)["feature"]:
        repeated = name in overlap and any(
            overlap.loc[name, other] > overlap_limit for other in kept if other in overlap)
        if not repeated:
            kept.append(name)
        if len(kept) == keep:
            break
    return kept


def suggest(trial, name, space):
    if "choices" in space:
        return trial.suggest_categorical(name, space["choices"])
    pick = trial.suggest_int if isinstance(space["low"], int) and not space.get("log") else trial.suggest_float
    return pick(name, space["low"], space["high"], log=bool(space.get("log")))
