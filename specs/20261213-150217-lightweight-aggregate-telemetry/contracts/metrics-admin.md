# Contract: Metrics Admin View + CSV

No new public REST API. The only interface is the internal Admin list + CSV download.

## Admin list columns (in order)
`date, searches, search_found, search_no_result, route_views, stop_views, journey_asked, journey_found, journey_no_result, error_search, error_journey, error_feedback, feedback_incorrect, feedback_missing, feedback_outdated, feedback_other, blocked, transcribe_asked, transcribe_failed`

## CSV download
- Same column order as list view; header row required; one row per date ascending; integers only, no quoting of text fields (none exist).
- Filename: `metrics-YYYY-MM-DD.csv` for the exported range.

## Counter rules (binding)
- Count only accepted backend events; throttled/429 increments `blocked` only.
- Map bbox `stop_list` calls without `search` never increment `searches`.
- Text `route_list`/`stop_list` with `search` increments `searches` plus `search_found` when count > 0 else `search_no_result`.
- `route_detail` increments `route_views`; `stop_detail` increments `stop_views`.
- Backend errors increment `error_*` by area; frontend-only failures never increment.
- Transcribe increments `transcribe_*` only, never `journey_*` directly (a later journey call counts separately).
- Success rates derive as `journey_found / journey_asked` and `search_found / (search_found + search_no_result)`; no automated-answer metric while LLM disabled.
- Slow responses are not counted; use existing structured logs for latency follow-up.

## Privacy guarantee
- Response contains `date` + integers only. Any additional field breaks this contract.
