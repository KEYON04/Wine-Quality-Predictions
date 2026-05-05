from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from django.conf import settings
from django.shortcuts import render

from .forms import PredictionForm


def _load_model(model_path: Path):
    return joblib.load(model_path)


def predict(request):
    model_path = settings.PROJECT_ROOT / "artifacts" / "wine_quality_model.joblib"
    model = None
    model_error = None

    try:
        model = _load_model(model_path)
    except Exception as e:  # noqa: BLE001
        model_error = str(e)

    initial = {
        "wine_type": "red",
        "fixed_acidity": 7.4,
        "volatile_acidity": 0.7,
        "citric_acid": 0.0,
        "residual_sugar": 1.9,
        "chlorides": 0.076,
        "free_sulfur_dioxide": 11.0,
        "total_sulfur_dioxide": 34.0,
        "density": 0.9978,
        "ph": 3.51,
        "sulphates": 0.56,
        "alcohol": 9.4,
    }

    prediction = None
    form = PredictionForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid() and model is not None:
        cd = form.cleaned_data
        row = {
            "fixed acidity": cd["fixed_acidity"],
            "volatile acidity": cd["volatile_acidity"],
            "citric acid": cd["citric_acid"],
            "residual sugar": cd["residual_sugar"],
            "chlorides": cd["chlorides"],
            "free sulfur dioxide": cd["free_sulfur_dioxide"],
            "total sulfur dioxide": cd["total_sulfur_dioxide"],
            "density": cd["density"],
            "pH": cd["ph"],
            "sulphates": cd["sulphates"],
            "alcohol": cd["alcohol"],
            "type": cd["wine_type"],
        }
        X = pd.DataFrame([row])
        prediction = float(model.predict(X)[0])

    return render(
        request,
        "predictor/predict.html",
        {
            "form": form,
            "prediction": prediction,
            "model_path": str(model_path),
            "model_error": model_error,
        },
    )

