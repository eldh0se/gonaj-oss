"""Telemetry aggregate tests: schema, increments, exclusions, privacy."""
from django.db import models
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.core import metrics
from apps.core.models import MetricDay


@override_settings(
    CACHES={
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache"
        }
    }
)
class MetricDayTests(TestCase):
    def test_schema_is_counts_only(self):
        field_names = {f.name for f in MetricDay._meta.get_fields()}
        assert "date" in field_names
        for f in MetricDay._meta.get_fields():
            if f.name == "id":
                continue
            if f.name == "date":
                assert isinstance(f, models.DateField)
            else:
                assert isinstance(
                    f, (models.IntegerField, models.PositiveIntegerField)
                ), f.name
        # No text-like PII-capable fields.
        for f in MetricDay._meta.get_fields():
            assert not isinstance(
                f,
                (
                    models.CharField,
                    models.TextField,
                    models.GenericIPAddressField,
                ),
            ), f.name

    def test_incr_creates_single_row_per_day(self):
        metrics.incr("searches")
        metrics.incr("searches")
        metrics.incr("route_views")
        row = MetricDay.objects.get(date=timezone.localdate())
        assert row.searches == 2
        assert row.route_views == 1
        assert MetricDay.objects.count() == 1

    def test_incr_rejects_unknown_field(self):
        with self.assertRaises(ValueError):
            metrics.incr("query_text")

    def test_search_found_vs_no_result(self):
        from apps.transport.tests.factories import (
            make_route,
            make_snapshot,
            make_stop,
            link_stop,
        )

        _snapshot, run = make_snapshot(label="metrics-search")
        stop = make_stop(run, 1001, "Alpha Stop", 10.0, 76.0)
        route = make_route(run, 2001, "Alpha Route")
        link_stop(run, route, stop, position=1)
        response = self.client.get("/api/v1/stops/", {"search": "Alpha"})
        assert response.status_code == 200
        row = MetricDay.objects.get(date=timezone.localdate())
        assert row.searches == 1
        assert row.search_found == 1
        assert row.search_no_result == 0
        response = self.client.get("/api/v1/stops/", {"search": "ZzzNope"})
        assert response.status_code == 200
        row.refresh_from_db()
        assert row.searches == 2
        assert row.search_no_result == 1

    def test_bbox_loads_do_not_count_as_searches(self):
        from apps.transport.tests.factories import (
            make_snapshot,
            make_stop,
        )

        _snapshot, run = make_snapshot(label="metrics-bbox")
        make_stop(run, 1002, "Beta Stop", 10.0, 76.0)
        response = self.client.get(
            "/api/v1/stops/", {"bbox": "75.9,9.9,76.1,10.1"}
        )
        assert response.status_code == 200
        row = MetricDay.objects.filter(date=timezone.localdate()).first()
        assert (row.searches if row else 0) == 0

    def test_detail_views_and_feedback(self):
        from apps.transport.tests.factories import (
            make_master,
            make_route,
            make_snapshot,
            make_stop,
            link_master,
            link_stop,
        )

        _snapshot, run = make_snapshot(label="metrics-detail")
        stop = make_stop(run, 1003, "Gamma Stop", 10.0, 76.0)
        route = make_route(run, 2003, "Gamma Route")
        master = make_master(run, 3003, "Gamma Master")
        link_master(run, master, route, position=1)
        link_stop(run, route, stop, position=1)
        assert (
            self.client.get(f"/api/v1/routes/{route.id}/").status_code
            == 200
        )
        assert (
            self.client.get(f"/api/v1/stops/{stop.id}/").status_code == 200
        )
        response = self.client.post(
            "/api/v1/feedback/",
            {
                "category": "missing",
                "message": "add board here",
                "license_accepted": True,
            },
            content_type="application/json",
        )
        assert response.status_code == 201
        row = MetricDay.objects.get(date=timezone.localdate())
        assert row.route_views == 1
        assert row.stop_views == 1
        assert row.feedback_missing == 1

    def test_journey_and_connectivity(self):
        from apps.transport.tests.factories import (
            make_master,
            make_route,
            make_snapshot,
            make_stop,
            link_master,
            link_stop,
        )

        _snapshot, run = make_snapshot(label="metrics-journey")
        origin = make_stop(run, 1004, "Origin Stop", 10.0, 76.0)
        dest = make_stop(run, 1005, "Dest Stop", 10.1, 76.1)
        route = make_route(run, 2004, "Direct Route")
        master = make_master(run, 3004, "Direct Master")
        link_master(run, master, route, position=1)
        link_stop(run, route, origin, position=1)
        link_stop(run, route, dest, position=2)
        response = self.client.get(
            "/api/v1/connectivity/",
            {"from": origin.id, "to": dest.id},
        )
        assert response.status_code == 200
        row = MetricDay.objects.get(date=timezone.localdate())
        assert row.journey_asked == 1
        assert row.journey_found == 1
        assert row.searches >= 1

    def test_no_query_text_stored(self):
        self.client.get("/api/v1/stops/", {"search": "SecretQueryXYZ"})
        for row in MetricDay.objects.all().values():
            blob = " ".join(str(v) for v in row.values())
            assert "SecretQueryXYZ" not in blob
