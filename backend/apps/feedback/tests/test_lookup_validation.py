"""Lookup validation tests (T006): normalisation, shapes, excerpt boundary."""

from rest_framework.test import APIClient

from apps.feedback.models import FeedbackReport
from apps.transport.tests.factories import ApiTestCase

URL = "/api/v1/feedback/lookup/"


class FeedbackLookupValidationTests(ApiTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.report = FeedbackReport.objects.create(
            reference="FB-NORMX123",
            category="outdated",
            message="y" * 200,
        )

    def lookup(self, body, ip="10.9.8.7"):
        return APIClient().post(URL, body, format="json", REMOTE_ADDR=ip)

    def test_lowercase_and_whitespace_normalise(self):
        response = self.lookup({"reference": "  fb-normx123  "})
        assert response.status_code == 200, response.content
        assert response.json()["reference"] == "FB-NORMX123"

    def test_empty_reference_is_400(self):
        assert self.lookup({"reference": "   "}).status_code == 400

    def test_non_string_reference_is_400(self):
        assert self.lookup({"reference": 123}).status_code == 400

    def test_non_object_body_is_400(self):
        response = APIClient().post(URL, ["FB-NORMX123"], format="json")
        assert response.status_code == 400

    def test_excerpt_caps_at_140_chars(self):
        data = self.lookup({"reference": "FB-NORMX123"}).json()
        assert data["excerpt"] == "y" * 140

    def test_short_message_displays_in_full_as_excerpt(self):
        FeedbackReport.objects.create(
            reference="FB-SHORT999",
            category="other",
            message="Tiny.",
        )
        data = self.lookup({"reference": "FB-SHORT999"}).json()
        assert data["excerpt"] == "Tiny."
