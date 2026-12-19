"""Anonymous passenger feedback: validate first, then budget, then store."""
import logging
import re
import secrets
import string

from django.core.cache import cache
from django.db import IntegrityError
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.feedback.models import CATEGORY_CHOICES, FeedbackReport
from apps.core.metrics import incr
from apps.transport.api.throttling import (
    FEEDBACK_LOOKUP_MISS_THROTTLE_CLASSES,
    FEEDBACK_LOOKUP_THROTTLE_CLASSES,
    FEEDBACK_THROTTLE_CLASSES,
    check_budgets,
)
from apps.transport.models import Route, Stop

logger = logging.getLogger(__name__)

CATEGORIES = {key for key, _ in CATEGORY_CHOICES}
REFERENCE_ALPHABET = string.ascii_uppercase + string.digits
REFERENCE_ATTEMPTS = 5
MAX_MESSAGE_CHARS = 2000
NON_WRITABLE = (
    "reference",
    "status",
    "created_at",
    "updated_at",
    "license_accepted_at",
)
INBOUND_LICENSE_VERSION = "gonaj-inbound-1.0"


def _bad_request(detail, code=None):
    body = {"detail": detail}
    if code is not None:
        body["code"] = code
    return Response(body, status=status.HTTP_400_BAD_REQUEST)


def _make_reference():
    return "FB-" + "".join(secrets.choice(REFERENCE_ALPHABET) for _ in range(8))


def _journey_header(journey):
    parts = []
    origin = (journey.get("from_name") or "").strip()
    destination = (journey.get("to_name") or "").strip()
    if origin or destination:
        parts.append(f"Journey: {origin} \u2192 {destination}".strip())
    question = (journey.get("question") or "").strip()
    if question:
        parts.append(f"Asked: {question}")
    return " | ".join(parts)


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def feedback(request):
    body = request.data
    if not isinstance(body, dict):
        return _bad_request(
            "That request does not look right. "
            "Please check the values and try again."
        )
    for key in NON_WRITABLE:
        if key in body:
            return _bad_request(
                "That request includes fields that cannot be set. "
                "Please remove them and try again."
            )
    category = body.get("category")
    if category not in CATEGORIES:
        return _bad_request(
            "Please choose a category: incorrect, missing, outdated, or other."
        )
    message = body.get("message")
    if not isinstance(message, str) or not message.strip():
        return _bad_request(
            "Please write a message describing the issue."
        )
    text = message.strip()
    if len(text) > MAX_MESSAGE_CHARS:
        return _bad_request(
            "Please keep the message to 2000 characters or fewer."
        )
    if body.get("license_accepted") is not True:
        return _bad_request(
            "Please tick the reuse agreement before sending. "
            "Reports cannot be stored without it.",
            code="license-required",
        )
    route = None
    if body.get("route_id") is not None:
        try:
            route = Route.objects.get(pk=int(body.get("route_id")))
        except (TypeError, ValueError, Route.DoesNotExist):
            return _bad_request(
                "The route or stop this refers to no longer exists. "
                "Please check and try again.",
                code="invalid-reference",
            )
    stop = None
    if body.get("stop_id") is not None:
        try:
            stop = Stop.objects.get(pk=int(body.get("stop_id")))
        except (TypeError, ValueError, Stop.DoesNotExist):
            return _bad_request(
                "The route or stop this refers to no longer exists. "
                "Please check and try again.",
                code="invalid-reference",
            )
    journey = body.get("journey") or {}
    if not isinstance(journey, dict):
        return _bad_request(
            "That request does not look right. "
            "Please check the values and try again."
        )
    for key in ("from_name", "to_name", "question"):
        if key in journey and not isinstance(journey[key], str):
            return _bad_request(
                "That request does not look right. "
                "Please check the values and try again."
            )
    header = _journey_header(journey)
    stored = f"{header}\n\n{text}" if header else text

    check_budgets(request, FEEDBACK_THROTTLE_CLASSES)

    reference = None
    for _ in range(REFERENCE_ATTEMPTS):
        candidate = _make_reference()
        try:
            report = FeedbackReport.objects.create(
                reference=candidate,
                category=category,
                message=stored,
                route=route,
                stop=stop,
                license_version=INBOUND_LICENSE_VERSION,
                license_accepted_at=timezone.now(),
            )
            reference = report.reference
            break
        except IntegrityError:
            continue
    if reference is None:
        logger.error("feedback reference exhaustion")
        return Response(
            {"detail": "We could not save that report. Please try again."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    if category == "incorrect":
        incr("feedback_incorrect")
    elif category == "missing":
        incr("feedback_missing")
    elif category == "outdated":
        incr("feedback_outdated")
    else:
        incr("feedback_other")
    receipt = (
        f"Thanks \u2014 your report {reference} is received. "
        "It is not verified yet. Reporting is anonymous with no tracking. "
        "Please save your reference for your records; you can view its "
        "status anytime with the View issue/feedback status button."
    )
    return Response(
        {"reference": reference, "receipt": receipt},
        status=status.HTTP_201_CREATED,
    )


REFERENCE_RE = re.compile(r"^FB-[A-Z0-9]{8}$")
EXCERPT_CHARS = 140
# Passenger-facing status, mapped server-side. The raw triage states
# (new/reviewed/resolved/dismissed) are an internal queue vocabulary
# and MUST NOT appear in any public response: observable triage
# transitions would let clients probe moderation behaviour and adapt
# adversarial submissions around what gets dismissed.
DISPLAY_STATUS = {
    "new": "Received",
    "reviewed": "In review",
    "resolved": "Closed",
    "dismissed": "Closed",
}
# Aggregate lookup counters live in the same DB cache as the throttle
# counters (no new tables, no per-lookup rows, no IP linkage). The
# default cache timeout would expire them in minutes, so aggregates
# carry an explicit 30-day window.
AGGREGATE_TIMEOUT_SECONDS = 60 * 60 * 24 * 30


def _bump_counter(name):
    """Increment an aggregate-only counter; best-effort, never loud."""
    key = f"feedback_lookup_{name}"
    if not cache.add(key, 1, timeout=AGGREGATE_TIMEOUT_SECONDS):
        try:
            cache.incr(key)
        except ValueError:
            pass


def _not_found():
    return Response(
        {
            "detail": "We could not find a report with that reference. "
            "Please check the characters and try again."
        },
        status=status.HTTP_404_NOT_FOUND,
    )


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def lookup(request):
    """Public status lookup: validate → budget → single-report response.

    The reference travels in the JSON body only (never the URL), so it
    stays out of access logs. Responses are built from an explicit
    whitelist — the full message and the curator's private note can
    never serialise.
    """
    body = request.data
    if not isinstance(body, dict):
        return _bad_request(
            "That request does not look right. "
            "Please check the values and try again."
        )
    reference = body.get("reference")
    if not isinstance(reference, str) or not reference.strip():
        return _bad_request(
            "Please enter your feedback reference, "
            "for example FB-AB12CD34."
        )
    normalised = reference.strip().upper()
    if not REFERENCE_RE.match(normalised):
        return _bad_request(
            "Please check the reference format: FB-XXXXXXXX — "
            "8 letters or digits, for example FB-AB12CD34."
        )

    check_budgets(request, FEEDBACK_LOOKUP_THROTTLE_CLASSES)
    _bump_counter("total")

    try:
        report = FeedbackReport.objects.get(reference=normalised)
    except FeedbackReport.DoesNotExist:
        check_budgets(request, FEEDBACK_LOOKUP_MISS_THROTTLE_CLASSES)
        _bump_counter("miss")
        return _not_found()

    _bump_counter("hit")
    return Response(
        {
            "reference": report.reference,
            "display_status": DISPLAY_STATUS.get(report.status, "Received"),
            "category": report.category,
            "submitted_at": report.created_at.isoformat(),
            "excerpt": report.message[:EXCERPT_CHARS],
            "public_response": report.public_response or None,
        }
    )
