from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import load_dataset


FEATURES_NUMERIC = [
    "fixed acidity",
    "volatile acidity",
    "citric acid",
    "residual sugar",
    "chlorides",
    "free sulfur dioxide",
    "total sulfur dioxide",
    "density",
    "pH",
    "sulphates",
    "alcohol",
]
FEATURES_CATEGORICAL = ["type"]
TARGET = "quality"


@dataclass(frozen=True)
class Artifacts:
    model_path: Path
    metrics_path: Path
    feature_schema_path: Path


def build_pipeline() -> Pipeline:
    pre = ColumnTransformer(
        transformers=[
            ("num", Pipeline([("scaler", StandardScaler())]), FEATURES_NUMERIC),
            ("cat", OneHotEncoder(handle_unknown="ignore"), FEATURES_CATEGORICAL),
        ],
        remainder="drop",
    )

    model = HistGradientBoostingRegressor(random_state=42)
    return Pipeline([("preprocess", pre), ("model", model)])


def evaluate(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "r2": float(r2_score(y_true, y_pred)),
        "y_true_min": float(np.min(y_true)),
        "y_true_max": float(np.max(y_true)),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data", help="Where datasets are stored/downloaded")
    ap.add_argument("--wine-type", default="both", choices=["red", "white", "both"])
    ap.add_argument("--out-dir", default="artifacts", help="Where to save model + metadata")
    ap.add_argument("--test-size", type=float, default=0.2)
    args = ap.parse_args()

    df = load_dataset(args.data_dir, wine_type=args.wine_type)

    # Basic cleanup: ensure required columns exist
    needed = set(FEATURES_NUMERIC + FEATURES_CATEGORICAL + [TARGET])
    missing = sorted(list(needed - set(df.columns)))
    if missing:
        raise RuntimeError(f"Dataset missing columns: {missing}")

    X = df[FEATURES_NUMERIC + FEATURES_CATEGORICAL].copy()
    y = df[TARGET].astype(float).to_numpy()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=args.test_size, random_state=42, stratify=df["type"] if args.wine_type == "both" else None
    )

    pipe = build_pipeline()
    pipe.fit(X_train, y_train)

    pred = pipe.predict(X_test)
    metrics = evaluate(y_test, pred)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    artifacts = Artifacts(
        model_path=out_dir / "wine_quality_model.joblib",
        metrics_path=out_dir / "metrics.json",
        feature_schema_path=out_dir / "feature_schema.json",
    )

    joblib.dump(pipe, artifacts.model_path)

    pd.Series(metrics).to_json(artifacts.metrics_path, indent=2)
    pd.Series({"numeric_features": FEATURES_NUMERIC, "categorical_features": FEATURES_CATEGORICAL}).to_json(
        artifacts.feature_schema_path, indent=2
    )

    print("Saved model to:", artifacts.model_path)
    print("Saved metrics to:", artifacts.metrics_path)
    print("MAE:", metrics["mae"])
    print("R2:", metrics["r2"])


if __name__ == "__main__":
    main()

