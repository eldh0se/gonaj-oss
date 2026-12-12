"""Lookup throttle/abuse tests (T016): budgets, miss budget, aggregates-only."""

from unittest import mock

from django.core.cache import cache, caches
from django.test import override_settings
from rest_framework.test import APIClient

from apps.feedback.models import FeedbackReport
from apps.transport.tests.factories import ApiTestCase

URL = "/api/v1/feedback/lookup/"
IP = "10.9.6.6"

TIGHT_LOOKUP_RATES = {
    "EXCEPTION_HANDLER": "apps.transport.api.errors.plain_exception_handler",
    "DEFAULT_THROTTLE_RATES": {
        "feedback_lookup_min": "2/min",
        "feedback_lookup_day": "1000/day",
        "feedback_lookup_miss_min": "1000/min",
    },
}

TIGHT_MISS_RATES = {
    "EXCEPTION_HANDLER": "apps.transport.api.errors.plain_exception_handler",
    "DEFAULT_THROTTLE_RATES": {
        "feedback_lookup_min": "1000/min",
        "feedback_lookup_day": "1000/day",
        "feedback_lookup_miss_min": "1/min",
    },
}


@override_settings(REST_FRAMEWORK=TIGHT_LOOKUP_RATES)
class FeedbackLookupThrottleTest(ApiTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    @classmethod
    def setUpTestData(cls):
        cls.report = FeedbackReport.objects.create(
            reference="FB-THROT001",
            category="other",
            message="Budget probe.",
        )

    def lookup(self, reference):
        return APIClient().post(
            URL, {"reference": reference}, format="json", REMOTE_ADDR=IP
        )

    def test_over_budget_returns_429_with_retry_after(self):
        assert self.lookup("FB-THROT001").status_code == 200
        assert self.lookup("FB-THROT001").status_code == 200
        denied = self.lookup("FB-THROT001")
        assert denied.status_code == 429
        assert denied.json() == {
            "detail": "Too many requests. "
            "Please wait a moment and try again.",
        }
        assert "Retry-After" in denied

    def test_rejected_requests_never_consume_budget(self):
        assert self.lookup("bogus").status_code == 400
        assert self.lookup("FB-THROT001").status_code == 200
        assert self.lookup("FB-THROT001").status_code == 200
        assert self.lookup("FB-THROT001").status_code == 429


@override_settings(REST_FRAMEWORK=TIGHT_MISS_RATES)
class FeedbackLookupMissBudgetTest(ApiTestCase):
    def setUp(self):
        super().setUp()
        cache.clear()

    def lookup(self, reference):
        return APIClient().post(
            URL, {"reference": reference}, format="json", REMOTE_ADDR=IP
        )

    def test_sustained_misses_slowed_while_hits_unaffected(self):
        FeedbackReport.objects.create(
            reference="FB-HITMISS1",
            category="other",
            message="Still here.",
        )
        assert self.lookup("FB-ZZZZZZZ1").status_code == 404
        assert self.lookup("FB-ZZZZZZZ2").status_code == 429
        hit = self.lookup("FB-HITMISS1")
        assert hit.status_code == 200

    def test_aggregates_only_no_reference_or_ip_stored(self):
        backend = caches["default"]
        seen = []
        real_add, real_incr = backend.add, backend.incr

        def spy_add(key, *args, **kwargs):
            seen.append(key)
            return real_add(key, *args, **kwargs)

        def spy_incr(key, *args, **kwargs):
            seen.append(key)
            return real_incr(key, *args, **kwargs)

        with (
            mock.patch.object(backend, "add", spy_add),
            mock.patch.object(backend, "incr", spy_incr),
        ):
            FeedbackReport.objects.create(
                reference="FB-AGGCHECK",
                category="other",
                message="Aggregate probe.",
            )
            assert self.lookup("FB-AGGCHECK").status_code == 200
            assert self.lookup("FB-NOOOOOOO").status_code == 404

        assert seen, "expected aggregate counter writes"
        for key in seen:
            assert "FB-" not in key, f"reference leaked into cache key {key}"
            assert IP not in key, f"client IP leaked into cache key {key}"
        names = set(seen)
        assert names <= {
            "feedback_lookup_total",
            "feedback_lookup_hit",
            "feedback_lookup_miss",
        }, f"unexpected counter keys: {names}"
        for name in (
            "feedback_lookup_total",
            "feedback_lookup_hit",
            "feedback_lookup_miss",
        ):
            assert name in names, f"missing aggregate counter {name}"
        assert cache.get("feedback_lookup_total") == 2
        assert cache.get("feedback_lookup_hit") == 1
        assert cache.get("feedback_lookup_miss") == 1
