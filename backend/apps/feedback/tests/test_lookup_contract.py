"""Lookup contract tests (T005): 200 shape, null response, exclusions, 400/404."""

from rest_framework.test import APIClient

from apps.feedback.models import FeedbackReport
from apps.transport.tests import factories as f
from apps.transport.tests.factories import ApiTestCase

URL = "/api/v1/feedback/lookup/"
LONG_MESSAGE = "x" * 300


class FeedbackLookupContractTests(ApiTestCase):
    @classmethod
    def setUpTestData(cls):
        _, cls.import_run = f.make_snapshot(label="factory-lookup")
        cls.route = f.make_route(cls.import_run, 921, "Lookup Direct")
        cls.stop = f.make_stop(cls.import_run, 922, "Lookup Stop", 9.99, 76.29)
        cls.report = FeedbackReport.objects.create(
            reference="FB-LOOKUP01",
            category="incorrect",
            message=LONG_MESSAGE,
            route=cls.route,
            stop=cls.stop,
            public_response="We checked; the evening trip is restored.",
            private_note="Internal: possible duplicate of FB-00000001.",
        )
        cls.quiet = FeedbackReport.objects.create(
            reference="FB-QUIET002",
            category="missing",
            message="Short note.",
        )

    def lookup(self, body, ip="10.9.9.9"):
        return APIClient().post(URL, body, format="json", REMOTE_ADDR=ip)

    def test_hit_returns_whitelisted_shape(self):
        response = self.lookup({"reference": "FB-LOOKUP01"})
        assert response.status_code == 200, response.content
        data = response.json()
        assert data == {
            "reference": "FB-LOOKUP01",
            "display_status": "Received",
            "category": "incorrect",
            "submitted_at": self.report.created_at.isoformat(),
            "excerpt": LONG_MESSAGE[:140],
            "public_response": "We checked; the evening trip is restored.",
        }
        assert "status" not in data, "raw triage status must not leak"

    def test_resolved_and_dismissed_map_to_closed(self):
        for reference, triage in (
            ("FB-RESOLV01", "resolved"),
            ("FB-DISMIS01", "dismissed"),
            ("FB-REVIEW01", "reviewed"),
        ):
            FeedbackReport.objects.create(
                reference=reference,
                category="other",
                message="Lifecycle probe.",
                status=triage,
            )
        assert self.lookup({"reference": "FB-RESOLV01"}).json()[
            "display_status"
        ] == "Closed"
        assert self.lookup({"reference": "FB-DISMIS01"}).json()[
            "display_status"
        ] == "Closed"
        assert self.lookup({"reference": "FB-REVIEW01"}).json()[
            "display_status"
        ] == "In review"

    def test_empty_response_is_null_not_blank(self):
        data = self.lookup({"reference": "FB-QUIET002"}).json()
        assert data["public_response"] is None
        assert data["excerpt"] == "Short note."

    def test_private_note_and_full_message_never_leave(self):
        data = self.lookup({"reference": "FB-LOOKUP01"}).json()
        assert "private_note" not in data
        assert "message" not in data
        assert "status" not in data
        assert "Internal: possible duplicate" not in response_content(data)

    def test_malformed_reference_is_400_with_example(self):
        response = self.lookup({"reference": "bogus"})
        assert response.status_code == 400
        assert "FB-XXXXXXXX" in response.json()["detail"]

    def test_unknown_reference_is_404(self):
        response = self.lookup({"reference": "FB-ZZZZZZZZ"})
        assert response.status_code == 404
        assert "detail" in response.json()


def response_content(data):
    return " ".join(str(value) for value in data.values() if value)
