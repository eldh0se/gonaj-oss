# Contracts: Feedback Status Tracking

**Feature**: 20261212-140533-feedback-status-tracking | **Date**: 2026-12-12

## C1 — POST /api/v1/feedback/lookup/ (FR-001…FR-005, FR-009, FR-010)

POST-only, unauthenticated (`AllowAny`, no session). Request shape validation runs before the DB lookup and before any budget check.

Request (JSON object):

```json
{ "reference": "FB-XXXXXXXX (case-insensitive, surrounding whitespace allowed)" }
```

Success → `200` (known reference):

```json
{
  "reference": "FB-AB12CD34",
  "display_status": "Received | In review | Closed",
  "category": "incorrect | missing | outdated | other",
  "submitted_at": "ISO-8601 creation timestamp",
  "excerpt": "first 140 leading chars of the stored message (whole message when shorter than 140 chars)",
  "public_response": "curator message as plain text, or null when empty"
}
```

`display_status` is mapped server-side from the triage state (`new`→Received, `reviewed`→In review, `resolved`→Closed, `dismissed`→Closed). The response MUST NOT contain the raw triage `status`, the full `message`, or the `private_note` under any circumstance. Rationale: internal queue vocabulary must never become a public interface — clients that can observe triage transitions (`reviewed` vs `dismissed`) can probe moderation behaviour and adapt adversarial submissions around what gets dismissed. Passenger wording therefore lives in the backend mapping, not in client-side relabelling.

Failures (plain-language `detail`, existing error envelope):
- Non-object body, missing/non-string `reference`, or wrong shape → `400` with the `FB-XXXXXXXX` format example.
- Well-formed but unknown `reference` → `404` with not-found wording (check-the-characters guidance).
- Lookup budget exceeded (`feedback_lookup_min/day`) or miss budget exceeded (`feedback_lookup_miss_min`) → `429` with `Retry-After` (existing handler wording).
- Network/server failure → `0`/5xx handled client-side with preserved input and retry.

Ordering guarantee: validation → DB lookup by unique `reference` → consume `feedback_lookup_min/day` → on miss additionally consume `feedback_lookup_miss_min`. Rejected (400) requests never consume budget.

## C2 — Status page `/feedback/status` (FR-001, FR-002, FR-009, FR-011, UI-level)

- Route `/feedback/status` in the existing `<Routes>` block; shares the app `SiteHeader` (brand title, About nav, `Report issue/feedback` + `View issue/feedback status` buttons — identical on map and status pages); reachable with no prior in-session submission; opening it never touches map state. The single report dialog lives at `App` level so the header's Report action works identically from every route.
- Mobile (≤48rem): the header keeps `Report issue/feedback` visible and collapses `About` + `View issue/feedback status` into a top-right burger menu (tap toggles, selection and Escape close it, `aria-expanded` reflects state).
- Reference entered via form only (typed each visit); the reference MUST never appear in the URL and MUST never be prefilled from the URL.
- Normalise (trim + uppercase) client-side for display; server re-normalises authoritatively.
- States: idle form → loading → result (labelled fields — Reference, Status showing the backend-computed `display_status`, Category, Submitted date, Your message excerpt, Curator response or no-message-yet) | format error | not-found | throttled/network/server error with preserved input and retry. Submit disabled while a lookup is in flight. The page renders `display_status` verbatim; no client-side status relabelling.
- Design: `.gonaj-journey` form patterns, existing buttons/theme tokens, `role=status`/`role=alert` messaging, focus into the input on open, Enter submits, full-width sheet on mobile; no new colors, type, radius, or motion.

## C3 — Receipt copy update (FR-011)

- The 017 receipt text ("there is no lookup") is replaced with wording that names the saved reference and links it to `/feedback/status`. The submit contract (`201 {reference, receipt}`) is unchanged; only the human-readable `receipt` string changes.

## C4 — Admin surface (FR-006, FR-008, internal only)

- `FeedbackReportAdmin` gains editable `public_response` (max 2000 characters, enforced by model validation) and `private_note` fields (clearly labelled: public response = "shown to the passenger", private note = "never shown publicly"); every passenger-submitted field stays readonly; `status` transitions unchanged. No new admin REST, no public listing.
