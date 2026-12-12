# Quickstart: Feedback Status Tracking

**Feature**: 20261212-140533-feedback-status-tracking | **Date**: 2026-12-12

## Prerequisites

- Backend migrated (`./manage.py migrate` — includes the note-fields migration); admin reachable; `npm test` (frontend) green on main.

## Validate

1. **Happy path**: file a report (017 dialog) → note the `FB-XXXXXXXX` receipt → open `/feedback/status` (header `View issue/feedback status` button) → enter reference lowercase with spaces → result shows `Received`, category, date, 140-char excerpt, and the no-message-yet state.
2. **Curator loop**: in Django Admin add a public response + a private note → save → look up again → public response visible, private note absent from the response body (verify via network inspector); edit then clear the response → page follows each change.
3. **Failures**: empty input (required message), malformed shape (format example), unknown reference (not-found guidance), double-submit (single in-flight lookup), forced throttle (429 + Retry-After + retry, input preserved).
4. **Abuse surface**: confirm the reference never appears in the URL bar/history; confirm lookup uses POST with body (no query params); confirm aggregates-only (no per-lookup IP→reference rows anywhere).
5. **Receipt + header buttons**: the header has `Report issue/feedback` beside `View issue/feedback status`; the 017 receipt also links to `/feedback/status`; direct navigation with no prior submission works identically.

## Full suite

- `cd backend && ./manage.py test apps.feedback` plus `cd frontend && npm test`.
