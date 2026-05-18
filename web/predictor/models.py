from __future__ import annotations

from django.conf import settings
from django.db import models


class Prediction(models.Model):
    WINE_RED = "red"
    WINE_WHITE = "white"
    WINE_TYPE_CHOICES = [(WINE_RED, "Red"), (WINE_WHITE, "White")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="predictions",
    )
    wine_type = models.CharField(max_length=10, choices=WINE_TYPE_CHOICES)
    inputs = models.JSONField()
    predicted_quality = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        who = self.user_id or "anonymous"
        return f"Prediction({self.pk}) {self.wine_type} {self.predicted_quality:.2f} by {who}"

