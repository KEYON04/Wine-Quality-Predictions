from __future__ import annotations

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data import load_dataset


st.set_page_config(page_title="Wine Quality Predictor", layout="wide")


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


@st.cache_resource
def load_model(model_path: str | Path):
    return joblib.load(model_path)


@st.cache_data
def load_data(data_dir: str | Path, wine_type: str):
    return load_dataset(data_dir, wine_type=wine_type)


def main():
    st.title("Wine Quality Predictor (ML + Dashboard)")

    with st.sidebar:
        st.header("Settings")
        data_dir = st.text_input("Data folder", value="data")
        model_path = st.text_input("Model path", value="artifacts/wine_quality_model.joblib")
        wine_type = st.selectbox("Wine type (for exploration)", ["both", "red", "white"], index=0)

        st.divider()
        st.header("Input features")
        selected_type = st.selectbox("Type (for prediction)", ["red", "white"], index=0)

    df = load_data(data_dir, wine_type)

    # Derive sensible slider ranges from data (robust to outliers via quantiles)
    q_low = df[FEATURES_NUMERIC].quantile(0.01)
    q_high = df[FEATURES_NUMERIC].quantile(0.99)
    q_mid = df[FEATURES_NUMERIC].quantile(0.5)

    with st.sidebar:
        inputs = {}
        for col in FEATURES_NUMERIC:
            lo = float(q_low[col])
            hi = float(q_high[col])
            mid = float(q_mid[col])
            if np.isfinite(lo) and np.isfinite(hi) and lo < hi:
                inputs[col] = st.slider(col, min_value=lo, max_value=hi, value=mid)
            else:
                inputs[col] = st.number_input(col, value=float(df[col].mean()))

    model = load_model(model_path)

    row = {**inputs, "type": selected_type}
    X = pd.DataFrame([row])
    pred = float(model.predict(X)[0])

    c1, c2, c3 = st.columns([1.2, 1, 1])
    with c1:
        st.subheader("Prediction")
        st.metric("Predicted quality (0–10 scale)", value=f"{pred:.2f}")
        st.caption("The original dataset labels are typically between 3 and 9.")

    with c2:
        st.subheader("Dataset snapshot")
        st.write(
            {
                "rows": int(df.shape[0]),
                "wine_type": wine_type,
                "quality_min": float(df["quality"].min()),
                "quality_max": float(df["quality"].max()),
                "quality_mean": float(df["quality"].mean()),
            }
        )

    with c3:
        st.subheader("Quality distribution")
        fig = px.histogram(df, x="quality", color="type" if wine_type == "both" else None, nbins=12)
        st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("How your input compares to typical values")
    comp = pd.DataFrame(
        {
            "feature": FEATURES_NUMERIC,
            "your_value": [row[f] for f in FEATURES_NUMERIC],
            "p25": [float(df[f].quantile(0.25)) for f in FEATURES_NUMERIC],
            "p50": [float(df[f].quantile(0.50)) for f in FEATURES_NUMERIC],
            "p75": [float(df[f].quantile(0.75)) for f in FEATURES_NUMERIC],
        }
    )
    st.dataframe(comp, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()

