"""Anonymous passenger feedback reports for human curation."""

from django.core.validators import MaxLengthValidator
from django.db import models

CATEGORY_CHOICES = (
    ("incorrect", "incorrect"),
    ("missing", "missing"),
    ("outdated", "outdated"),
    ("other", "other"),
)

STATUS_CHOICES = (
    ("new", "new"),
    ("reviewed", "reviewed"),
    ("resolved", "resolved"),
    ("dismissed", "dismissed"),
)


class FeedbackReport(models.Model):
    """A passenger's report. Write-once from the public endpoint; status
    transitions happen in Django Admin only."""

    reference = models.CharField(max_length=11, unique=True)
    category = models.CharField(max_length=16, choices=CATEGORY_CHOICES)
    message = models.TextField()
    route = models.ForeignKey(
        "transport.Route", null=True, blank=True, on_delete=models.SET_NULL
    )
    stop = models.ForeignKey(
        "transport.Stop", null=True, blank=True, on_delete=models.SET_NULL
    )
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="new")
    license_version = models.CharField(max_length=32, default="gonaj-inbound-1.0")
    license_accepted_at = models.DateTimeField(null=True, blank=True)
    public_response = models.TextField(
        blank=True, default="", validators=[MaxLengthValidator(2000)]
    )
    private_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=["status", "created_at"])]
