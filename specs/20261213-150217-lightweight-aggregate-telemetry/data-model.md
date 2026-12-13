# Data Model: Lightweight Aggregate Telemetry

## Entity: Daily Aggregate (`MetricDay`)
One row per calendar day (Asia/Kolkata). Operational data only; no relation to transit domain entities.

### Fields
- `date` (date, primary key): calendar day in Asia/Kolkata.
- `searches` (int >= 0, default 0): submitted text searches + Find direct routes requests. Excludes map bbox loads.
- `search_found` / `search_no_result` (int >= 0): text-search subset with vs without results; direct-routes outcomes stay in `journey_found` / `journey_no_result`.
- `route_views` (int >= 0): route detail views.
- `stop_views` (int >= 0): stop detail views, counted separately from route views.
- `journey_asked` (int >= 0): journey requests accepted (post-validation, pre-budget).
- `journey_found` / `journey_no_result` (int >= 0): with vs without direct routes.
- `error_search`, `error_journey`, `error_feedback` (int >= 0): backend errors by area. Frontend map failures out of scope.
- `feedback_incorrect`, `feedback_missing`, `feedback_outdated`, `feedback_other` (int >= 0): created feedback by category.
- `blocked` (int >= 0): throttled/rejected requests, excluded from success totals.
- `transcribe_asked`, `transcribe_failed` (int >= 0): voice transcription totals, separate from journey.

### Validation rules
- All counters non-negative integers; increments only (no decrements except prune).
- Exactly one row per `date` (`get_or_create` + atomic `F()` update).
- No text/PII fields exist on this entity by design.
- Retention: keep >= 180 days; older rows may be pruned by management command (optional).

### State transitions
- `missing` → `created` on first event of the day → `incremented` on each subsequent event. No other transitions.

## Entity: Event Category (conceptual, not stored)
Labels routing each backend event to exactly one counter: `search`, `route_view`, `journey_asked/found/no_result`, `error_*`, `feedback_*`, `blocked`, `transcribe_*`. No per-user linkage.
