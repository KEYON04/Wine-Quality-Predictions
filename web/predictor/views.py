from __future__ import annotations

import io
from pathlib import Path

import joblib
import pandas as pd
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

from .forms import PredictionForm
from .models import Prediction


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
    saved_prediction = None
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

        saved_prediction = Prediction.objects.create(
            user=request.user if getattr(request, "user", None) and request.user.is_authenticated else None,
            wine_type=cd["wine_type"],
            inputs={
                "fixed_acidity": cd["fixed_acidity"],
                "volatile_acidity": cd["volatile_acidity"],
                "citric_acid": cd["citric_acid"],
                "residual_sugar": cd["residual_sugar"],
                "chlorides": cd["chlorides"],
                "free_sulfur_dioxide": cd["free_sulfur_dioxide"],
                "total_sulfur_dioxide": cd["total_sulfur_dioxide"],
                "density": cd["density"],
                "ph": cd["ph"],
                "sulphates": cd["sulphates"],
                "alcohol": cd["alcohol"],
            },
            predicted_quality=prediction,
        )

    return render(
        request,
        "predictor/predict.html",
        {
            "form": form,
            "prediction": prediction,
            "saved_prediction": saved_prediction,
            "model_path": str(model_path),
            "model_error": model_error,
        },
    )


@login_required
def prediction_pdf(request, pk: int):
    pred = get_object_or_404(Prediction, pk=pk)
    if not (request.user.is_staff or pred.user_id == request.user.id):
        raise Http404()

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(2 * cm, height - 2.2 * cm, "Wine Quality Prediction Report")

    # Logo (optional)
    logo_path = settings.BASE_DIR / "static" / "predictor" / "images" / "logo.png"
    if logo_path.exists():
        c.drawImage(str(logo_path), width - 4.2 * cm, height - 3.1 * cm, 2.2 * cm, 2.2 * cm, mask="auto")

    c.setFont("Helvetica", 10)
    c.drawString(2 * cm, height - 3.1 * cm, f"Prediction ID: {pred.pk}")
    c.drawString(2 * cm, height - 3.7 * cm, f"Date: {pred.created_at:%Y-%m-%d %H:%M}")
    c.drawString(2 * cm, height - 4.3 * cm, f"Wine type: {pred.get_wine_type_display()}")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(2 * cm, height - 5.4 * cm, "Predicted quality")
    c.setFont("Helvetica", 12)
    c.drawString(2 * cm, height - 6.0 * cm, f"{pred.predicted_quality:.2f} (0–10 scale)")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(2 * cm, height - 7.2 * cm, "Inputs")
    c.setFont("Helvetica", 10)

    y = height - 8.0 * cm
    for key, value in (pred.inputs or {}).items():
        c.drawString(2 * cm, y, f"{key.replace('_', ' ').title()}: {value}")
        y -= 0.55 * cm
        if y < 3.5 * cm:
            c.showPage()
            y = height - 2.5 * cm

    # Footer contact
    c.setFont("Helvetica", 9)
    c.drawString(
        2 * cm,
        1.8 * cm,
        "Support: Louis Keyon | 0991292459 | louiskeyon04@gmail.com",
    )

    c.showPage()
    c.save()
    buf.seek(0)

    filename = f"prediction_{pred.pk}.pdf"
    return FileResponse(buf, as_attachment=True, filename=filename)

