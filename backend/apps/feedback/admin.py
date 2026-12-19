"""Curator triage surface for anonymous passenger feedback (017 US3).

Listing only: all fields readonly except `status`, which moves
new → reviewed|dismissed (re-triage allowed both ways). The status
page adds two curator note fields: a public response shown to the
passenger on lookup, and a private note that never leaves Admin.
"""

from django import forms
from django.contrib import admin

from .models import FeedbackReport


class FeedbackReportForm(forms.ModelForm):
    class Meta:
        model = FeedbackReport
        fields = "__all__"
        labels = {
            "public_response": "Public response — shown to the passenger",
            "private_note": "Private note — never shown publicly",
        }
        help_texts = {
            "public_response": (
                "Plain text, max 2000 characters. Appears on the "
                "passenger's status lookup verbatim."
            ),
            "private_note": (
                "Internal working note. Never appears on any public "
                "surface, log, or aggregate."
            ),
        }


@admin.register(FeedbackReport)
class FeedbackReportAdmin(admin.ModelAdmin):
    form = FeedbackReportForm
    fields = (
        "reference",
        "category",
        "message",
        "route",
        "stop",
        "status",
        "license_version",
        "license_accepted_at",
        "public_response",
        "private_note",
        "created_at",
        "updated_at",
    )
    list_display = (
        "reference",
        "category",
        "route",
        "stop",
        "status",
        "license_version",
        "created_at",
    )
    list_filter = ("status", "category")
    search_fields = ("reference", "message")
    readonly_fields = (
        "reference",
        "category",
        "message",
        "route",
        "stop",
        "license_version",
        "license_accepted_at",
        "created_at",
        "updated_at",
    )
