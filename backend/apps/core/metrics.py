"""Atomic daily-counter helper for lightweight telemetry.

Backend-only, synchronous, no new infrastructure. Uses ``F()``
expressions so concurrent requests never lose counts. Never raises:
failures are logged and ignored so telemetry can never break a
public request.
"""
import logging

from django.utils import timezone

logger = logging.getLogger(__name__)

ALLOWED_FIELDS = frozenset(
    {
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
    }
)

# Full column order (matches MetricDay model, minus the PK first).
ALL_COUNTERS = [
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


def today():
    return timezone.localdate()


def incr_many(amounts):
    """Increment several counters for today in one UPSERT; never raises."""
    clean = {}
    for field, amount in dict(amounts).items():
        if field not in ALLOWED_FIELDS:
            raise ValueError(f"unknown metric field: {field}")
        if amount < 1:
            raise ValueError("amount must be >= 1")
        clean[field] = amount
    if not clean:
        return None
    try:
        from django.db import connection

        from .models import MetricDay

        table = MetricDay._meta.db_table
        day = today().isoformat()
        fields = sorted(clean)
        columns = ", ".join(["date"] + ALL_COUNTERS)
        placeholders = ", ".join(["%s"] * (1 + len(ALL_COUNTERS)))
        updates = ", ".join(
            f"{f} = {table}.{f} + EXCLUDED.{f}" for f in fields
        )
        params = [day] + [clean.get(f, 0) for f in ALL_COUNTERS]
        with connection.cursor() as cursor:
            cursor.execute(
                f"INSERT INTO {table} ({columns}) VALUES ({placeholders}) "
                f"ON CONFLICT (date) DO UPDATE SET {updates}",
                params,
            )
    except Exception:
        logger.warning(
            "metrics increment failed fields=%s",
            sorted(clean),
            exc_info=True,
        )
    return None


def incr(field, amount=1):
    """Increment one counter for today; best-effort, never raises."""
    return incr_many({field: amount})
