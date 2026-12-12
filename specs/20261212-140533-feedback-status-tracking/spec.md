# Feature Specification: Feedback Status Tracking

**Feature Branch**: `20261212-140533-feedback-status-tracking`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "For the feedback reports, create a page where the user can enter the reference id for their submitted feedback and check it's status. No login required. Add a comment section in the feedback backend for the Admin. Later, on the feedback status page for the user they can see the comment added by the admin."

## Clarifications

### Session 2026-12-12

- Q: Should a successful status lookup display the passenger's original submitted message? → A: Partial excerpt (short recognition excerpt, not the full message).
- Q: How should the spec guard against a curator accidentally publishing internal notes in the publicly visible admin comment? → A: Two fields — public response plus private internal note (never shown publicly).
- Q: Should the feedback reference ever appear in the status page URL, or only in the lookup form? → A: Form entry only (reference never appears in the URL).
- Q: What should the backend record about public status lookups for abuse detection? → A: Aggregate counts only (no per-lookup or IP records kept).
- Q: How should the spec treat clients that generate a high volume of unknown-reference (miss) lookups? → A: Stricter budget for misses (tighter limit on unknown-reference lookups than on successful ones).

### Session 2026-12-12 (status hardening follow-up)

- Q: Should the API keep returning raw internal triage states for the frontend to relabel? → A: No — the backend owns the passenger wording and returns only `display_status`; raw `status` never leaves the server, so clients cannot learn internal queue vocabulary or probe triage transitions.
- Q: Do we need a terminal state for "curator acted", distinct from "won't act"? → A: Yes — add internal `resolved` (curator acted: fixed data or replied), keeping `dismissed` (won't act). Public mapping: `new`→Received, `reviewed`→In review, `resolved`→Closed, `dismissed`→Closed; the curator's public response carries the nuance. No stored public `Closed` state — it is a display label only.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Check my feedback status by reference (Priority: P1)

A passenger who previously submitted anonymous feedback kept the receipt reference (form `FB-XXXXXXXX`). They open a status page, type or paste the reference, and submit. The page shows the report's current review status and, when the curator has written one, the public response. No login, account, or personal information is requested at any point.

**Why this priority**: This is the entire user-facing value — it closes the loop opened by 017-anonymous-feedback, whose receipt explicitly said "there is no lookup". Without it, passengers cannot know what happened to their report.

**Independent Test**: Submit a feedback report to obtain a valid reference, open the status page in a logged-out browser, enter the reference, and confirm the status and (when set) the public response appear. Repeat with an unknown reference and confirm a plain not-found explanation.

**Acceptance Scenarios**:

1. **Given** a submitted report with reference `FB-XXXXXXXX`, **When** the passenger enters that exact reference on the status page and submits, **Then** the page shows the report's current status in plain wording and any public response.
2. **Given** the status page, **When** the passenger submits an empty or whitespace-only reference, **Then** the page explains a reference is required and nothing is looked up.
3. **Given** the status page, **When** the passenger submits a malformed reference (wrong shape), **Then** the page explains the expected `FB-XXXXXXXX` format with an example.
4. **Given** the status page, **When** the passenger submits a well-formed but unknown reference, **Then** the page explains no report was found for that reference and suggests checking the characters.
5. **Given** a looked-up report with no public response yet, **When** the status is shown, **Then** the page states plainly that there is no curator message yet instead of showing an empty or broken response area.

---

### User Story 2 - Curator adds a response visible to the passenger (Priority: P1)

A curator reviewing feedback in Django Admin opens a FeedbackReport, writes or updates a plain-text message in a dedicated public-response field, and saves. The next time the passenger looks up that reference on the public status page, the new response is visible alongside the status.

**Why this priority**: The public response is the other half of the requested feature; a status label alone (new/reviewed/dismissed) tells the passenger almost nothing about what the curator decided or needs.

**Independent Test**: In Django Admin, add a public response to a known report, save, then look up that reference on the public status page and confirm the response text appears. Clear the response, save, look up again, and confirm the page shows the no-message-yet state.

**Acceptance Scenarios**:

1. **Given** a report in Django Admin, **When** the curator writes a public response and saves, **Then** the saved response persists on the report and appears on the next public status lookup.
2. **Given** a report with an existing public response, **When** the curator edits the response and saves, **Then** the public status page shows the updated text (single current message, not a history).
3. **Given** a report with its public response cleared in Admin, **When** the passenger looks it up, **Then** the page shows the no-message-yet state rather than stale text.

---

### User Story 3 - Failed or abusive lookups fail plainly (Priority: P2)

A passenger mistypes a reference, pastes extra spaces, uses lowercase, loses network, or retries rapidly. Each case gets a plain-language explanation and a retry path, and the lookup never reveals other passengers' reports.

**Why this priority**: An anonymous public lookup is easy to mistype and attractive to enumerate; clear errors keep it usable while leaking nothing.

**Independent Test**: Drive each failure (empty, malformed, unknown, lowercase-with-spaces, network failure, rapid repeat lookups) and confirm the page message, the single-record-only guarantee, and the retry path.

**Acceptance Scenarios**:

1. **Given** a reference typed in lowercase with surrounding spaces, **When** the passenger submits, **Then** the lookup still succeeds by normalising case and trimming whitespace.
2. **Given** a lookup that fails due to network or server error, **When** the failure occurs, **Then** the page explains the lookup could not complete, keeps the typed reference, and offers a retry.
3. **Given** any lookup, **When** it completes, **Then** at most the single matching report is shown — never a list of reports and never another report's content on a miss.

---

### Edge Cases

- Reference normalisation: leading/trailing whitespace is trimmed and lowercase input is treated as uppercase (`fb-ab12cd34` finds `FB-AB12CD34`); internal spaces or extra characters are malformed.
- Unknown reference returns a not-found explanation with the same wording whether the shape is valid or not beyond format checking; no timing or content signal distinguishes "never existed" from "deleted".
- Report whose linked route/stop was deleted still looks up normally (link clears per 017; status and both note fields are unaffected).
- Public response containing markup, links, or special characters is stored verbatim and rendered as plain text (never executed).
- Excerpt boundary: a message shorter than the 140-character window displays in full as its excerpt (excerpt = first 140 chars, or the whole message when shorter); the excerpt rule never withholds part of a short message.
- Rapid repeat lookups are throttled with a plain busy message and retry guidance rather than a silent failure or a block page; sustained unknown-reference probing is slowed further by a stricter miss budget.
- Direct navigation to the status page with no prior submission works the same as arriving from the receipt link or header status button.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a public status page/route that accepts a feedback reference and shows its review status; the page MUST require no login, account, or personal information. The reference MUST be submitted through the lookup form only and MUST never appear in the page URL (no query or path parameter carrying it).
- **FR-002**: The lookup MUST accept a reference of the form `FB-XXXXXXXX` (8 uppercase alphanumerics), trimming surrounding whitespace and treating lowercase input as uppercase; empty input MUST be rejected with a required-field message and malformed input with a format example.
- **FR-003**: A successful lookup MUST display the report's passenger status covering all stored states, plus the report's reference, category, and submission date, and a recognition excerpt of the submitted message (first 140 leading characters, or the whole message when it is shorter than 140 characters) so the passenger can confirm it is their report without exposing more than the excerpt window. Every displayed value MUST carry a visible field label (Reference, Status, Category, Submitted, Your message, Curator response). The backend MUST own the passenger wording: the lookup response carries only `display_status`, mapped server-side as `new`→Received, `reviewed`→In review, `resolved`→Closed, `dismissed`→Closed. The raw internal triage `status` MUST NOT appear in any public response — exposing queue vocabulary would let clients probe triage transitions and adapt adversarial submissions around what gets dismissed, and internal process states must never become a public interface.
- **FR-004**: A lookup for a well-formed but unknown reference MUST return a plain not-found explanation suggesting the passenger check the characters; it MUST NOT disclose any other report's data.
- **FR-005**: The lookup MUST expose at most one report per request — no listing, search, enumeration, or paginated browsing of reports on any public surface (the non-disclosure rule in FR-004 covers every lookup outcome).
- **FR-006**: The FeedbackReport record MUST carry a single curator-authored plain-text public response (empty by default, max 2000 characters enforced by model validation) plus a separate curator-only private internal note (empty by default), both editable only through the existing internal review interface; the public lookup MUST display only the public response and MUST never accept either field from passengers. The private note MUST NOT appear on any public surface. The triage `status` lifecycle is `new` → `reviewed`|`dismissed`|`resolved`, plus free re-triage among `reviewed`|`dismissed`|`resolved` (Admin only); `resolved` means the curator acted (fixed data or replied), `dismissed` means the curator will not act.
- **FR-007**: Whenever the stored public response is non-empty, the public status lookup MUST display it verbatim as plain text alongside the status; when empty, the page MUST show a no-message-yet state instead of an empty comment block. The private internal note MUST be excluded from every public lookup response.
- **FR-008**: The existing internal review interface MUST show both the public-response and private-note fields on the feedback change/list surface with all passenger-submitted fields remaining read-only except `status` (existing 017 triage behaviour unchanged); status transitions (`new` → `reviewed`|`dismissed`, plus `reviewed` ↔ `dismissed`) MUST keep working.
- **FR-009**: The status page MUST handle loading, validation, not-found, throttled, network-error, and server-error states with plain-language messages, MUST keep the typed reference on retryable errors, and MUST block duplicate in-flight lookups.
- **FR-010**: Public status lookups MUST be throttled per IP (reusing the existing throttle machinery with dedicated lookup budgets) and MUST return a busy-with-retry message when the limit is hit, rather than failing silently. For abuse visibility the backend MUST keep aggregate counts only (total lookups, hits, misses); it MUST NOT retain per-lookup records linking IPs to references. Unknown-reference (miss) lookups MUST additionally count against a stricter miss budget so sustained guessing is slowed without punishing occasional mistypes.
- **FR-011**: The status page MUST be reachable from the existing app (a header button placed next to the report entry, and the post-submission receipt reference area) without disturbing map state; opening it MUST NOT require a prior in-session submission. Both pages MUST share one header component so navigation never changes between routes.
- **FR-012**: On narrow viewports (the existing ≤48rem mobile breakpoint) the shared header MUST collapse secondary navigation (`About`, `View issue/feedback status`) into a burger menu at the top right; `Report issue/feedback` MUST stay visible outside the menu. The menu MUST toggle on tap, close on selection and on Escape, and expose its open state accessibly (`aria-expanded`).

### Key Entities

- **FeedbackReport** (existing, extended): A passenger's anonymous report — receipt reference (`FB-XXXXXXXX`), category, message, optional route/stop links, review status (`new`/`reviewed`/`resolved`/`dismissed`, `new` default; terminal states `resolved` = acted upon, `dismissed` = won't act), timestamps; extended with a curator-authored plain-text public response shown to the passenger on lookup and a separate curator-only private internal note that is never exposed publicly. The public surface exposes only the backend-computed `display_status` (Received / In review / Closed), never the raw triage value.
- **StatusLookup** (transient, no persistence): A reference-in / report-view-out interaction — normalised reference input, one of found status-plus-response, format error, not-found, or service error; carries no account, session, or tracking data.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A passenger with a saved reference can reach the status page and see the correct status plus any public response in under 1 minute with no login.
- **SC-002**: Every valid reference lookup shows the matching report's status and current public response (or the no-message-yet state); every unknown reference shows a not-found explanation — zero cases leak another report's content.
- **SC-003**: A curator can add, edit, and clear the public response message using only the existing internal review interface (no new tooling beyond its configuration), and each change is visible on the next public lookup of that reference; the private internal note never appears on any public lookup.
- **SC-004**: Malformed, empty, and lowercase-with-spaces inputs are all handled with plain guidance, and normalised valid input still resolves — 100% of the documented input cases behave as specified.
- **SC-005**: Throttled or failed lookups present a plain explanation with a retry path instead of a dead end or silent failure.

## Assumptions

- Reference format stays `FB-` followed by 8 uppercase alphanumerics, generated server-side as in 017; lookup normalises case/whitespace but never accepts any other shape.
- The curator authorship is split into a single current public response (plain text, max 2000 characters, enforced by model validation — over-long input is rejected in Admin and never saved), not a threaded history — editing replaces the previous text and clearing restores the no-message-yet state — plus a separate private internal note that is never shown publicly.
- The status page shows reference, plain-worded status, category, submission date, and a short recognition excerpt of the passenger's submitted message (not the full text) for confirmation, plus the public response when present.
- Internal status values map to passenger wording Received / Reviewed / Closed, matching contract C2.
- Lookup uses a dedicated per-IP throttle budget reusing existing machinery (same pattern as 017's `feedback_min`/`feedback_day`); only the machinery is reused, not the submission budget values.
- No authentication, no public report listing, no passenger editing, no per-lookup tracking, and no analytics/tracking are introduced; Constitution principles II (read-only + feedback), III (no accounts), and VII (existing internal review interface only) continue to hold.
- Entry is a new public page/route (header button next to the report entry, plus the receipt link); the 017 report dialog itself is unchanged except the receipt reference area linking to the new page.
