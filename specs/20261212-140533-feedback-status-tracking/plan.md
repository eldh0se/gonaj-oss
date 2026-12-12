# Implementation Plan: Feedback Status Tracking

**Branch**: `20261212-140533-feedback-status-tracking` | **Date**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/20261212-140533-feedback-status-tracking/spec.md` — public reference-based status lookup (no login) plus curator public-response / private-note fields, with clarify-session hardening (excerpt echo, form-only reference, aggregates-only logging, miss budget).

## Summary

A new public page at `/feedback/status` lets any passenger submit a `FB-XXXXXXXX` reference through a form (never in the URL) and see the report's passenger-worded status, category, submission date, a short recognition excerpt, and the curator's public response (or a no-message-yet state) — no login, no listing, single report per lookup. Backend adds `POST /api/v1/feedback/lookup/` (body-carried reference, validation-before-budget, dedicated lookup + miss throttle scopes, aggregates-only counters) and extends `FeedbackReport` with `public_response` + `private_note` (Admin-editable, private note never leaves the server). The 017 receipt copy is updated from "no lookup" to link the new page.

## Technical Context

**Language/Version**: Python 3.13 + Django 5.2 / DRF (backend); JavaScript (JSX) + React 18.3.1 (frontend, constitution v1.4.0 JSX precedent)

**Primary Dependencies**: Django + DRF, PostgreSQL + PostGIS (prod) / SQLite (dev shim); React 18, react-router-dom 6, vitest 2 + Testing Library + jsdom (frontend)

**Storage**: PostgreSQL: extend `feedback_feedbackreport` with `public_response` + `private_note` (both `TextField(blank=True, default="")`); no new tables. Lookup/miss throttle counters and aggregate hit/miss counters reuse the existing `transport_throttle_cache` DB table.

**Testing**: Backend: Django tests under `backend/apps/feedback/tests/` (`test_lookup_contract.py`, `test_lookup_validation.py`, `test_lookup_throttle.py`, extend `test_admin.py`); run per repo gate. Frontend: vitest (`cd frontend && npm test`); new `StatusPage` suite + `api/feedback.js` lookup-function tests + App routing/nav test.

**Target Platform**: Responsive web frontend + Django API; no native app

**Project Type**: Web application — extend backend app `backend/apps/feedback/` + new frontend page (`frontend/src/components/StatusPage.jsx`, extend `frontend/src/api/feedback.js`)

**Performance Goals**: Single-row SELECT by unique `reference` per lookup; no new fetch on page open (lookup only on submit); excerpt computed in Python (no extra query); aggregate counters are single cache increments.

**Constraints**:
- Unauthenticated, AllowAny, POST-only lookup at `/api/v1/feedback/lookup/` with the reference in the JSON body (never a query/path parameter, so references stay out of access logs); shape validation runs BEFORE any budget check so rejects never consume budget (015/017 precedent).
- New throttle scopes `feedback_lookup_min` / `feedback_lookup_day` (env-overridable, defaults `30/min` / `200/day`) plus a miss-only scope `feedback_lookup_miss_min` (default `10/min`) consumed only on unknown-reference outcomes; reuse `_HashedThrottle` + `check_budgets` pattern + plain 429 wording with `Retry-After`.
- Public response contract frozen per spec: 200 + `{reference, display_status, category, submitted_at, excerpt, public_response}` on hit (`public_response: null` when empty); 400 malformed (with format example); 404 unknown (not-found wording); 429 throttled. The raw triage `status`, the private note, and the full message MUST NOT appear in any response.
- Excerpt is the first 140 leading characters of the submitted message, computed at lookup time (not stored); the passenger `display_status` is mapped server-side (`new`→Received, `reviewed`→In review, `resolved`→Closed, `dismissed`→Closed) — raw triage states never leave the server, so clients cannot probe queue transitions.
- Aggregates only: hit/miss/total counters in the throttle cache; no per-lookup records, no IP-to-reference linkage (Constitution III).
- Review via Django Admin only (`FeedbackReportAdmin`: both new fields editable, everything passenger-submitted stays readonly, status transitions unchanged). No public listing, no admin REST.
- Frontend: new `/feedback/status` route; reference form-only (no URL param, no prefill from URL); header status button beside the report button; receipt copy updated to link the page; `.gonaj-journey` form patterns, `role=status`/`role=alert` messaging, existing theme tokens, focus management, mobile sheet behaviour per 017 frontend precedent.

**Scale/Scope**: 3 stories; backend ~4 files touched (models/views/urls/admin + migration + settings rates + 3 new test files); frontend ~3 files (1 new page + api extension + App/ReportDialog edits + CSS) + test suites.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I. MVP Validation: PASS — closes the 017 feedback loop; corrective-feedback curation directly serves the MVP discovery question.
- II. Read-Only + Feedback: PASS — no canonical mutation; lookup is read-only over existing reports; category + status remain structured with human triage. Excerpt is a read projection, not a mutation.
- III. No accounts/tracking: PASS — no login; form-only reference (never in URL/history); aggregates-only counters, no per-lookup IP-to-reference records; hashed-IP throttle identity only (015 precedent).
- IV. Monorepo separation: PASS — `apps.feedback` extension + frontend page, communicating only via versioned REST.
- V. Provenance: PASS — no transit data touched; note fields are new curation data on `FeedbackReport`.
- VI. Simple stack: PASS — plain Django view + cache reuse; no new services.
- VII. Admin: PASS — curation exclusively through Django Admin; the status page is a public passenger surface, not an admin frontend.
- VIII. Schedule gating: PASS — no schedule content.
- IX. Meta AI: N/A — no AI involvement.

Post-design re-check: no new gates tripped — research/data-model/contracts/quickstart introduce no accounts, tracking, AI, schedule content, or extra services. The 017 receipt-copy change is passenger-facing text, not a contract break (submit contract unchanged).

## Project Structure

### Documentation (this feature)

```text
specs/20261212-140533-feedback-status-tracking/
├── spec.md              # Feature specification
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── status-lookup.md # Phase 1 output (REST contract + page contract + receipt update)
└── tasks.md             # Phase 2 output (/speckit-tasks command — NOT created here)
```

### Source Code (repository root)

```text
backend/
├── apps/feedback/
│   ├── models.py        # + public_response, private_note
│   ├── views.py         # + lookup() (validate → lookup → budget → 200/404)
│   ├── urls.py          # + path("feedback/lookup/", ...)
│   ├── admin.py         # + both fields editable
│   ├── migrations/      # + 0002_note_fields
│   └── tests/
│       ├── test_lookup_contract.py   # 200/400/404/429 shapes, private-note/message exclusion
│       ├── test_lookup_validation.py # normalisation, malformed, unknown, excerpt rule
│       ├── test_lookup_throttle.py   # lookup budgets + miss budget + aggregates-only
│       └── test_admin.py             # extend: fields editable, passenger fields readonly
├── config/
│   ├── urls.py          # unchanged (include already covers feedback urls)
│   └── settings.py      # + feedback_lookup_min/day + feedback_lookup_miss_min rates
└── .env.prod.example    # + FEEDBACK_LOOKUP_THROTTLE_* docs

frontend/
├── src/
│   ├── api/feedback.js                 # + getFeedbackStatus(reference, {signal})
│   ├── components/StatusPage.jsx       # new: form + states + result (new)
│   ├── components/StatusPage.test.jsx  # new suite
│   ├── App.jsx                         # + /feedback/status route + header status button
│   └── components/ReportDialog.jsx     # receipt copy: link reference to /feedback/status
└── tests (colocated *.test.jsx per component)
```

**Structure Decision**: Extend the existing `apps.feedback` Django app in place (per-domain layout, 017 precedent) plus a new colocated frontend page; REST remains the only boundary crossing.

## Complexity Tracking

> No constitution violations — table intentionally empty.
