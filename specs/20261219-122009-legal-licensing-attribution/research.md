# Research: Legal Licensing Attribution

## R1: Inbound-rights wording (FR-008)

- Decision: Single combined notice — CC0 1.0 public-domain dedication for factual edits with fallback worldwide perpetual irrevocable royalty-free sublicensable grant including OSM contribution rights, versioned (e.g. `gonaj-inbound-1.0`).
- Rationale: Clarification Session 2026-12-19 chose Option B; CC0 alone may be unenforceable for some contributions in some jurisdictions, fallback preserves commercial reuse and upstream OSM contribution.
- Alternatives considered: CC0-only (simpler, weaker enforceability); grant-only (loses public-domain clarity volunteers expect).

## R2: Acceptance mechanism (FR-009)

- Decision: Initially unchecked checkbox in `ReportDialog`, submit disabled/blocked until ticked; server re-validates and rejects unaccepted posts with actionable 400.
- Rationale: Explicit auditable consent; implicit-by-send is legally weaker; separate accept-screen adds friction.
- Alternatives considered: implicit consent (rejected — weak evidence); two-step wizard (rejected — overkill for one checkbox).

## R3: Legal surface placement (FR-004)

- Decision: Expand About page with Code/Data/Brand sections + footer links to README license anchors and `DATA_LICENSES.md`; no new route.
- Rationale: Clarification chose About+footer; tracker-free, no router growth, reachable within 2 activations (SC-005).
- Alternatives considered: dedicated `/legal` page (more navigation/chrome); repo-only docs (fails SC-005 for site visitors).

## R4: OSM attribution behavior (FR-005/FR-006/FR-007)

- Decision: Keep Leaflet credit control rendering `© OpenStreetMap contributors` as labelled external link to `https://www.openstreetmap.org/copyright`, `target=_blank rel=noopener`, accessible name `OpenStreetMap copyright, external link opens in new tab`, persistent across loading/empty/error/tile-failure states; `tiles.js` holds template URL + attribution URL constants. `DATA_LICENSES.md` names ODbL record groups (Stop, Route, RouteMaster, memberships, ImportRun/Snapshot where OSM-derived) and read endpoints serving them, plus Collective-Database reference-only rule.
- Rationale: ODbL Produced-Work duty; new-tab preserves map state and matches existing external-link pattern (About GitHub link).
- Alternatives considered: same-tab link (loses map state); text-only credit (non-compliant).

## R5: Acceptance storage shape (FR-010)

- Decision: Two additive fields on `FeedbackReport`: `license_version: CharField(32)` defaulting to active version for new rows, `license_accepted_at: DateTimeField(null=True, blank=True)` set to server now on create; legacy rows backfilled to `pre-notice` with NULL time. API accepts optional `license_version` echo but server pins to active version to avoid client spoofing; Admin exposes both via `readonly_fields`.
- Rationale: Minimal, auditable, no PII; `pre-notice` backfill keeps legacy rows distinguishable from consented rows.
- Alternatives considered: boolean only (loses versioning for future wording changes); free-text acceptance copy (bloat, inconsistent).

## R6: Test strategy

- Decision: Backend — validation tests (missing acceptance → 400, no row; accepted post persists version+timestamp; legacy `pre-notice` rows excluded from counts; non-writable guard), admin `readonly_fields` test. Frontend — ReportDialog tests (blocked until tick, blocked message, passthrough version), StatusPage test (unverified-staged notice on receipt and result), MapView/tiles tests (linked credit present with correct href/target/aria-label, visible on tile error), About/footer test (legal anchors reachable).
- Rationale: Matches existing `backend/apps/feedback/tests/` and `*.test.jsx` patterns without new harnesses.
