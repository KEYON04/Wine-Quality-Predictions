from __future__ import annotations

from django import forms


class PredictionForm(forms.Form):
    wine_type = forms.ChoiceField(choices=[("red", "Red"), ("white", "White")], initial="red")

    fixed_acidity = forms.FloatField(min_value=0, label="Fixed acidity")
    volatile_acidity = forms.FloatField(min_value=0, label="Volatile acidity")
    citric_acid = forms.FloatField(min_value=0, label="Citric acid")
    residual_sugar = forms.FloatField(min_value=0, label="Residual sugar")
    chlorides = forms.FloatField(min_value=0, label="Chlorides")
    free_sulfur_dioxide = forms.FloatField(min_value=0, label="Free sulfur dioxide")
    total_sulfur_dioxide = forms.FloatField(min_value=0, label="Total sulfur dioxide")
    density = forms.FloatField(min_value=0, label="Density")
    ph = forms.FloatField(min_value=0, label="pH")
    sulphates = forms.FloatField(min_value=0, label="Sulphates")
    alcohol = forms.FloatField(min_value=0, label="Alcohol")

