from __future__ import annotations

from django.urls import path

from . import views

urlpatterns = [
    path("", views.predict, name="predict"),
    path("predictions/<int:pk>/pdf/", views.prediction_pdf, name="prediction_pdf"),
]

