# Data Model: Feedback Status Tracking

**Feature**: 20261212-140533-feedback-status-tracking | **Date**: 2026-12-12

## FeedbackReport — extended (FR-006, FR-008)

Existing table `feedback_feedbackreport` (017). One migration adds two curator-only text columns; all 017 columns, indexes, and semantics unchanged.

- `public_response`: `TextField(blank=True, default="", validators=[MaxLengthValidator(2000)])` — curator-authored message shown verbatim as plain text on the next public status lookup (max 2000 characters, enforced by model validation; over-long input is rejected in Admin and never saved). Empty means "no message yet". Editable only in Django Admin; never accepted from any public endpoint (no write path exists).
- `private_note`: `TextField(blank=True, default="")` — curator-only working note. MUST NOT appear in any public response, log line, or aggregate; excluded by explicit response whitelisting (see Contracts C1). Editable only in Django Admin.
- `status`: `CharField(max_length=16, choices=[new, reviewed, resolved, dismissed], default=new)` — public input rejected (supplied value → 400); Admin-editable only. Lifecycle: `new` → `reviewed`|`dismissed`|`resolved`, plus free re-triage among `reviewed`|`dismissed`|`resolved` (Admin only, so a misfiled resolution can be corrected); `resolved` = curator acted (fixed data or replied), `dismissed` = curator will not act.
- Unchanged: `reference` (unique `FB-XXXXXXXX`), `category`, `message` (full text stays server-side; only the 140-char excerpt projection leaves), `route`/`stop` (SET_NULL), `created_at`/`updated_at`, composite `(status, created_at)` index.
- State transitions: `new` → `reviewed`|`dismissed`|`resolved`, plus free re-triage among `reviewed`|`dismissed`|`resolved` for correcting misfiled resolutions (Admin only; no transitions exposed publicly).

Validation rules (lookup path, all before budget checks):
- Body must be a JSON object with a string `reference`; trim surrounding whitespace, uppercase the input, then require the `FB-XXXXXXXX` shape (anything else → 400 with format example).
- Unknown reference → 404 with not-found wording (never another report's data, never a list).
- Lookup responses are built from an explicit field whitelist `{reference, display_status, category, submitted_at, excerpt, public_response}` — the raw triage `status`, the full `message`, and the `private_note` are unreachable by construction. `display_status` is mapped server-side (`new`→Received, `reviewed`→In review, `resolved`→Closed, `dismissed`→Closed) so internal queue vocabulary never leaves the server.
- Excerpt rule: first 140 leading characters of the stored message, or the whole message when it is shorter than 140 characters.
- `public_response` longer than 2000 characters → model/Admin validation error; never persisted, never served.

## StatusLookup (FR-001…FR-005, FR-009, transient — no persistence)

- Input: normalised reference string (trimmed, uppercased, shape-checked).
- Output: exactly one of `found` (status-plus-excerpt-plus-response), `format-error`, `not-found`, or `service-error` (loading/throttled/network/server with retry guidance and preserved input).
- Carries no account, session, or tracking data; reference never enters the URL, history, or logs beyond the POST body.

## Throttle & aggregate counters (FR-010, storage: `transport_throttle_cache`)

- `feedback_lookup_min` / `feedback_lookup_day`: consumed by every shape-valid lookup.
- `feedback_lookup_miss_min`: additionally consumed only on unknown-reference outcomes.
- `lookup_total` / `lookup_hit` / `lookup_miss`: aggregate-only counters in the same cache; no per-lookup rows, no IP linkage.
