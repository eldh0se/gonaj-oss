# Quickstart: Validate Lightweight Aggregate Telemetry

## Prerequisites
- Fresh clone with `backend/`, PostgreSQL running, env from `docs/setup-backend.md`.
- Admin superuser created; no frontend changes needed.

## Setup
1. Apply migrations: `python backend/manage.py migrate`
2. Create superuser if needed: `python backend/manage.py createsuperuser`
3. Run server: `python backend/manage.py runserver`

## Validate end-to-end
1. Generate usage: submit 2 route text searches (1 with results, 1 without), open 1 route detail and 1 stop detail, call Find direct routes once with a known pair and once with an unknown pair, submit 1 `missing` feedback, trigger 1 throttled call.
2. Open Admin metrics list; confirm one row for today matches: `searches=4` (2 text + 2 direct-routes), `search_found=1`, `search_no_result=1`, `route_views>=1`, `stop_views>=1`, `journey_asked=2`, `journey_found=1`, `journey_no_result=1`, `feedback_missing=1`, `blocked>=1`.
3. Download CSV; confirm header matches `contracts/metrics-admin.md` and values equal the list view.
4. Privacy audit: inspect table schema; confirm only `date` + integer columns exist; search codebase for metric writes passing query text — expect zero matches.

## Expected outcomes
- Admin page loads in under 2 minutes with correct per-day totals.
- Reconciliation of test actions vs totals matches within 1 row (100%).
- No login required for public calls; Admin requires login.

See `data-model.md` for fields and `contracts/metrics-admin.md` for column order.
