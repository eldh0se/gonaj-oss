"""Internal operations view for daily telemetry aggregates."""
import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import MetricDay

COLUMNS = [
    "date",
    "searches",
    "search_found",
    "search_no_result",
    "route_views",
    "stop_views",
    "journey_asked",
    "journey_found",
    "journey_no_result",
    "error_search",
    "error_journey",
    "error_feedback",
    "feedback_incorrect",
    "feedback_missing",
    "feedback_outdated",
    "feedback_other",
    "blocked",
    "transcribe_asked",
    "transcribe_failed",
]


def download_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=metrics.csv"
    writer = csv.writer(response)
    writer.writerow(COLUMNS)
    for row in queryset.order_by("date"):
        writer.writerow([getattr(row, col) for col in COLUMNS])
    return response


download_csv.short_description = "Download CSV of daily rows"


@admin.register(MetricDay)
class MetricDayAdmin(admin.ModelAdmin):
    list_display = COLUMNS
    date_hierarchy = "date"
    actions = [download_csv]
    readonly_fields = COLUMNS

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
