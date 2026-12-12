"""US3: curator triage happens in Django Admin (spec US3, contracts C1)."""

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient

from apps.feedback.models import FeedbackReport


class FeedbackAdminTest(TestCase):
    def test_admin_lists_report_and_status_transitions_persist(self):
        # Fails until FeedbackReportAdmin is registered (T014).
        model_admin = admin.site._registry.get(FeedbackReport)
        assert model_admin is not None, "FeedbackReport not registered in Admin"

        report = FeedbackReport.objects.create(
            reference="FB-ADMIN001",
            category="incorrect",
            message="Wrong terminus.",
        )
        assert report.status == "new"

        list_display = list(model_admin.list_display)
        for field in (
            "reference",
            "category",
            "route",
            "stop",
            "status",
            "created_at",
        ):
            assert field in list_display, f"{field} missing from list_display"

        for status in ("reviewed", "dismissed", "resolved", "dismissed"):
            report.status = status
            report.save()
            assert FeedbackReport.objects.get(pk=report.pk).status == status

        readonly = set(getattr(model_admin, "readonly_fields", ()))
        for field in ("reference", "category", "message", "created_at"):
            assert field in readonly, f"{field} should be readonly"
        assert "status" not in readonly, "status must stay editable"

    def test_note_fields_editable_and_passenger_fields_readonly(self):
        # Fails until FeedbackReportAdmin exposes both note fields (T015).
        model_admin = admin.site._registry.get(FeedbackReport)
        readonly = set(getattr(model_admin, "readonly_fields", ()))
        for field in ("public_response", "private_note"):
            assert field not in readonly, f"{field} must be editable"
        for field in ("reference", "category", "message", "created_at"):
            assert field in readonly, f"{field} should be readonly"

    def test_over_long_public_response_rejected(self):
        # Fails until MaxLengthValidator(2000) guards public_response.
        report = FeedbackReport(
            reference="FB-TOOLONG1",
            category="other",
            message="Fine.",
            public_response="z" * 2001,
        )
        try:
            report.full_clean()
        except ValidationError as exc:
            assert "public_response" in exc.message_dict
        else:
            raise AssertionError("2001-char public_response must not validate")

    def test_response_lifecycle_visible_on_lookup_without_leaking_note(self):
        # End-to-end: Admin save → lookup shows/updates/clears; the
        # private note never appears in the public response (T015).
        report = FeedbackReport.objects.create(
            reference="FB-LIFECY01",
            category="incorrect",
            message="Signal timing off at the junction, needs review.",
            private_note="Internal: check with depot before replying.",
        )
        client = APIClient()
        data = client.post(
            "/api/v1/feedback/lookup/",
            {"reference": "FB-LIFECY01"},
            format="json",
        ).json()
        assert data["public_response"] is None
        assert "depot" not in str(data)

        report.public_response = "Fixed in the new schedule."
        report.full_clean()
        report.save()
        data = client.post(
            "/api/v1/feedback/lookup/",
            {"reference": "FB-LIFECY01"},
            format="json",
        ).json()
        assert data["public_response"] == "Fixed in the new schedule."
        assert "depot" not in str(data)

        report.public_response = ""
        report.save()
        data = client.post(
            "/api/v1/feedback/lookup/",
            {"reference": "FB-LIFECY01"},
            format="json",
        ).json()
        assert data["public_response"] is None
