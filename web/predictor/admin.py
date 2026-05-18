from __future__ import annotations

from django.contrib import admin
from django.db.models import Count

from .models import Prediction


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ("created_at", "wine_type", "predicted_quality", "user")
    list_filter = ("wine_type", "created_at")
    search_fields = ("user__email", "user__username")
    date_hierarchy = "created_at"
    readonly_fields = ("created_at",)

    change_list_template = "admin/predictor/prediction/change_list.html"

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        qs = self.get_queryset(request)
        extra_context["total_predictions"] = qs.count()
        extra_context["counts_by_wine"] = list(
            qs.values("wine_type").annotate(c=Count("id")).order_by("wine_type")
        )
        return super().changelist_view(request, extra_context=extra_context)

