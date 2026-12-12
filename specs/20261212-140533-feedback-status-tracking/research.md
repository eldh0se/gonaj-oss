# Research: Feedback Status Tracking

**Feature**: 20261212-140533-feedback-status-tracking | **Date**: 2026-12-12

No NEEDS CLARIFICATION remained in Technical Context (stack, storage, and test runner are fixed by the repo and 017 precedent). Decisions below resolve the plan-time parameters flagged in the spec Assumptions and Clarifications, verified against the codebase.

## Decision: POST lookup with body-carried reference

- Decision: `POST /api/v1/feedback/lookup/` accepting `{"reference": "FB-XXXXXXXX"}` in the JSON body; the reference never appears in a query or path parameter. Request shape validation runs before any budget check (015/017 ordering precedent in `views.feedback` + `check_budgets`).
- Rationale: A GET lookup would place references in query strings and therefore in server access logs, contradicting the clarify decision (aggregates only, no IP-to-reference linkage). POST keeps the reference in the body; with `authentication_classes=[]` there is no session and hence no CSRF exposure, same as the existing 017 POST. Frontend form-only entry (clarify Q3) is enforced independently by never reading the URL.
- Alternatives considered: GET with `?reference=` — rejected, leaks references into access logs and conflicts with the aggregates-only logging decision.

## Decision: Lookup + miss throttle scopes

- Decision: New scopes reusing `_HashedThrottle` + explicit budget checks: `feedback_lookup_min` (`FEEDBACK_LOOKUP_THROTTLE_MINUTE`, default `30/min`), `feedback_lookup_day` (`FEEDBACK_LOOKUP_THROTTLE_DAY`, default `200/day`), plus miss-only `feedback_lookup_miss_min` (`FEEDBACK_LOOKUP_MISS_MINUTE`, default `10/min`), consumed only on unknown-reference outcomes. Ordering: validate → DB lookup → consume normal budget → on miss additionally consume miss budget (a miss that exceeds either budget → 429). Documented in `.env.prod.example` alongside the 017 vars.
- Rationale: Genuine use is rare (one lookup per saved reference), so 30/min/day-200 is generous to humans behind shared IPs while the 10/min miss budget slows reference-guessing bots without punishing occasional mistypes (clarify Q5). Validation-first ordering means malformed input never burns budget.
- Alternatives considered: Single shared budget — rejected, lets bots probe at the full human rate; temporary IP block — rejected, over-punishes shared/mobile IPs and needs new state.

## Decision: 140-character recognition excerpt, computed not stored

- Decision: Successful lookups return `excerpt` = first 140 leading characters of the stored message (message stripped; no ellipsis marker needed — frontend truncates display). Computed in Python at lookup time; nothing stored.
- Rationale: 140 chars is enough to recognise one's own report but too short to leak the substance of a long sensitive message (clarify Q1). Computing avoids a migration/backfill and keeps the stored message canonical.
- Alternatives considered: Full message echo — rejected by clarify; stored excerpt column — rejected, redundant data that can drift.

## Decision: Passenger status wording is owned by the backend (supersedes frontend mapping, 2026-12-12)

- Decision: The lookup endpoint returns only `display_status`, mapped server-side (`new`→Received, `reviewed`→In review, `resolved`→Closed, `dismissed`→Closed); the raw triage `status` never leaves the server and the frontend renders `display_status` verbatim. This supersedes the earlier frontend-mapping-table decision below, which is retained for history only.
- Rationale: exposing raw triage states turns internal queue vocabulary into a public interface — observable `reviewed`-vs-`dismissed` transitions let clients probe moderation behaviour and adapt adversarial submissions around what gets dismissed. Hiding the queue behind one backend-owned label removes the oracle while keeping copy changes to a single mapping both sides share via the contract.
- Alternatives considered: Frontend relabelling of raw states (the original decision) — rejected on review: deploy convenience does not outweigh leaking internal process states; exact-shape contract tests pin the safe vocabulary instead.

## Decision (superseded): Passenger status wording lived in the frontend

- Decision: Backend returns raw `status` (`new`/`reviewed`/`dismissed`); a single mapping table in the frontend renders `Received` / `Reviewed` / `Closed`. Wording changes ship without a backend deploy.
- Rationale: Keeps the API stable and the wording decision in one place next to the other plain-language copy; backend stays vocabulary-neutral.
- Alternatives considered: Backend-rendered label — rejected, couples copy changes to API deploys.

## Decision: Page route `/feedback/status` with nav + receipt links

- Decision: New route `/feedback/status` (React Router, same `<Routes>` block as `/about`); header button next to the report entry (`View issue/feedback status` beside `Report issue/feedback`) plus updating the 017 receipt copy to point at the page. No URL-carried reference, no prefill from URL.
- Rationale: Groups the page under the feedback domain, reachable without a prior in-session submission (FR-011); updating the stale "no lookup" receipt text is required to avoid contradicting the new feature.
- Alternatives considered: `/status` top-level — rejected, less discoverable grouping; dialog instead of page — rejected, spec explicitly requires a page.

## Decision: Aggregates as cache counters, no new tables

- Decision: Hit/miss/total lookup counters live as plain increments in the existing `transport_throttle_cache` DB table (same backend as throttle counters); no per-lookup rows, no IP linkage, no new model. Readable via Django shell for ops; not exposed on any public surface.
- Rationale: Satisfies "backend keeps aggregate counts" (clarify Q4) with zero schema and zero tracking surface; consistent with Constitution III minimal signals.
- Alternatives considered: New counter model — rejected, persistent table invites per-lookup scope creep; no counters at all — rejected, probing would be invisible.

## Decision: Extend `apps.feedback` in place

- Decision: `public_response` + `private_note` are `TextField(blank=True, default="")` columns on `FeedbackReport` with one migration; both editable in `FeedbackReportAdmin`, all passenger-submitted fields stay readonly; serializers/responses explicitly whitelist public fields so the private note and full message can never serialise.
- Rationale: Per-domain app layout (017 precedent); explicit response whitelisting (rather than model-serialiser exclusion) makes accidental exposure a test failure, not a data leak.
- Alternatives considered: Separate curator-note model — rejected, 1:1 join for two text fields with no independent lifecycle.

## Decision: Backend owns display_status; new `resolved` triage state (2026-12-12 follow-up)

- Decision: `FeedbackReport.status` gains `resolved` (curator acted: fixed data or replied) alongside `dismissed` (won't act); lifecycle `new` → `reviewed`|`dismissed`|`resolved` with free Admin re-triage among the three terminal-adjacent states. No stored public `Closed` state — "Closed" is a display label for both `resolved` and `dismissed`, with the curator's public response carrying the nuance.
- Rationale: `reviewed` conflated "looked at" with "acted upon", leaving curators no truthful terminal state for fixed reports and forcing `dismissed` to cover both outcomes. Splitting the states keeps the internal queue honest while the shared `Closed` label keeps the public surface coarse (single bit: still open vs done), minimising what observers can infer.
- Alternatives considered: Public `Closed` stored state — rejected, duplicates `dismissed`/`resolved` and forks the lifecycle; frontend derivation of "fixed vs not" from response presence — rejected, infers facts the data doesn't assert.

## Decision: StatusPage follows the 017 dialog design language

- Decision: New `StatusPage.jsx` reuses `.gonaj-journey` form patterns, existing button styles, `role=status`/`role=alert` messaging, theme tokens, and focus/Enter-submit behaviour; full-width sheet on mobile. No new palette, type, radius, or motion.
- Rationale: Visual consistency with the 017 precedent section "Frontend Design Adherence"; a lookup form has the same state machine (idle/loading/error/result) as the report dialog.
- Alternatives considered: Bespoke page styling — rejected, fragments the single-page-map visual language.

## Addendum: Analyze remediation (2026-12-12)

- **Public-response length cap (U1)**: `MaxLengthValidator(2000)` on `public_response`, enforced at the model level so over-long input is rejected in Admin and never saved or served. Mirrors the 017 2000-char message limit. `private_note` stays unbounded (never served, internal only).
- **Short-message excerpt (U2)**: excerpt = first 140 leading chars, or the whole message when shorter. "Never the full text" is therefore read as "never more than the 140-char window"; the boundary is now explicit in spec, data-model, contract C1, and task T006.
- **Status wording (T1)**: single canonical mapping `new→Received / reviewed→Reviewed / dismissed→Closed`, matching contract C2; the spec assumption's "In review or" alternative is removed.
- **Non-disclosure wording (D1)**: FR-004 keeps the canonical non-disclosure clause; FR-005 now cross-references it instead of restating it.
