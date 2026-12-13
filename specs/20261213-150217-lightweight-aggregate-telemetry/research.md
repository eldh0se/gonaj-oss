# Research: Lightweight Aggregate Telemetry

## Counting mechanism
- **Decision**: Direct atomic increment on a single per-day row using Django `F()` expressions, in the same PostgreSQL database, no new infrastructure.
- **Rationale**: MVP traffic is <10k events/day; `F()` is atomic under concurrency, adds <5ms overhead, survives restarts, needs no Redis/Celery/Kafka.
- **Alternatives considered**: DB-cache counters with nightly flush (rejected: extra cron state, loss risk on eviction); log parsing (rejected: fragile, delays validation); staging table + nightly rollup command (rejected as default: unnecessary for 180 rows; kept only as optional prune command).

## Hook points (backend-only)
- **Decision**: Explicit view-level increments, not middleware.
- **Rationale**: Must exclude automatic map bbox loads (FR-001), exclude throttled/rejected from success totals and count blocks separately (FR-012), count backend errors only (FR-005), and separate transcribe totals (FR-013). Middleware cannot distinguish these.
- **Alternatives considered**: Middleware auto-count (rejected: overcounts bbox, mixes throttled with success).

## Increment map
- `route_list`/`stop_list` with non-empty `search` → `searches` plus `search_found` (count > 0) else `search_no_result`; Find direct routes request → `searches` + `journey_asked`; `route_detail` → `route_views`; `stop_detail` → `stop_views`; `journey` with routes found → `journey_found` else `journey_no_result`; throttled (`Throttled`/429) → `blocked` only; `transcribe` success/failure → `transcribe_asked`/`transcribe_failed`; backend 4xx/5xx in instrumented views → `error_*` by area; `feedback` created → `feedback_*` by category.
- **Rationale**: Matches clarifications Session 2026-12-13 and keeps frontend unchanged (no extra payload).

## Day boundary
- **Decision**: Calendar day in Asia/Kolkata using Django `TIME_ZONE=Asia/Kolkata` + `USE_TZ=True`; one row per date, `get_or_create` on first event.
- **Rationale**: Spec FR-009; existing settings already fix this; avoids UTC-midnight split for Kochi users.
- **Alternatives considered**: UTC day (rejected: mismatches manager expectations).

## Admin + CSV
- **Decision**: Django Admin `ModelAdmin` list view with `list_display` of all counters plus a CSV download action; no public frontend changes.
- **Rationale**: Satisfies Constitution VII (Admin as operations interface) and FR-007; zero auth work (Admin login already exists); CSV header is the contract.
- **Alternatives considered**: Separate React dashboard (rejected: needs auth, exposes metrics publicly, violates VII).

## Privacy
- **Decision**: Allowlist schema containing only `date` + integer counters; no query text, names, locations, identifiers, cookies, transcripts, or audio at any layer.
- **Rationale**: Satisfies FR-008, FR-010, Constitution III/IX; audit is a field-list check.
- **Alternatives considered**: Threshold-aggregated search terms (rejected for MVP: requires constitution amendment + legal review).

## Slow responses
- **Decision**: No latency counters; slow-response investigation uses existing structured request logs.
- **Rationale**: Keeps MVP to FR-005 errors + FR-015 out-of-scope rule; avoids threshold tuning and per-request timing overhead.
- **Alternatives considered**: `slow_*` counters over 2s (rejected: extra complexity for low MVP traffic).

## Testing
- **Decision**: Django `TestCase` in `backend/apps/core/tests/` following existing `backend/tests/` and `apps/*/tests/` patterns; isolate throttle DB-cache per test as in `transport/tests/factories.py`.
- **Rationale**: No new test runner; proves atomic increments, exclusions, CSV shape, and no-PII schema.
