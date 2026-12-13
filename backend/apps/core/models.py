"""Daily aggregate telemetry counters (lightweight, no personal data).

One row per calendar day (Asia/Kolkata). All fields are integer
counters; no query text, names, locations, identifiers, cookies,
transcripts, or audio are stored here by design.
"""
from django.db import models


class MetricDay(models.Model):
    date = models.DateField(primary_key=True)
    searches = models.PositiveIntegerField(default=0)
    search_found = models.PositiveIntegerField(default=0)
    search_no_result = models.PositiveIntegerField(default=0)
    route_views = models.PositiveIntegerField(default=0)
    stop_views = models.PositiveIntegerField(default=0)
    journey_asked = models.PositiveIntegerField(default=0)
    journey_found = models.PositiveIntegerField(default=0)
    journey_no_result = models.PositiveIntegerField(default=0)
    error_search = models.PositiveIntegerField(default=0)
    error_journey = models.PositiveIntegerField(default=0)
    error_feedback = models.PositiveIntegerField(default=0)
    feedback_incorrect = models.PositiveIntegerField(default=0)
    feedback_missing = models.PositiveIntegerField(default=0)
    feedback_outdated = models.PositiveIntegerField(default=0)
    feedback_other = models.PositiveIntegerField(default=0)
    blocked = models.PositiveIntegerField(default=0)
    transcribe_asked = models.PositiveIntegerField(default=0)
    transcribe_failed = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["date"]

    def __str__(self):
        return f"metrics {self.date}"
