# Implementation Plan: Lightweight Aggregate Telemetry

**Branch**: `20261213-150217-lightweight-aggregate-telemetry` | **Date**: 2026-12-13 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/20261213-150217-lightweight-aggregate-telemetry/spec.md` plus clarifications Session 2026-12-13 (search = text + Find direct routes, throttled counted separately, backend errors only, transcribe separate, Admin + CSV).

## Summary
Backend-only daily counters for searches with/without results, route views, stop views, journey asked/found, backend errors by area, feedback by category, blocked requests, and transcription totals. Single per-day row incremented atomically with `F()` expressions; internal Admin list + CSV download; no frontend changes, no personal data, no new infrastructure. Slow-response tracking stays in existing logs per FR-015.

## Technical Context
**Language/Version**: Python 3.13, Django 5.2.18, DRF 3.18.3
**Primary Dependencies**: Django, djangorestframework, psycopg, existing `DatabaseCache` throttle, Django Admin, gunicorn
**Storage**: PostgreSQL 16 (+PostGIS image, plain tables used); new table `core_metricday`, 180+ rows max
**Testing**: Django `TestCase` via `python backend/manage.py test`, following `backend/tests/` and `apps/*/tests/` patterns
**Target Platform**: Linux server, single 1GB VPS, `compose.prod.yml` + Caddy
**Project Type**: Web-service monorepo (backend change only; frontend untouched)
**Performance Goals**: Telemetry overhead <5ms p95 per request; Admin list <2s; zero lost increments under concurrency; 7-day audit reconciliation within 1%; latency follow-up via existing logs, no new timing counters
**Constraints**: No Redis/Celery/Kafka/routing-engine; no frontend JS; no PII/query-text/audio; Asia/Kolkata day boundary; single deployable app; Admin-only operations UI; slow-response aggregates out of scope per FR-015
**Scale/Scope**: <10k events/day, ~180 retained rows, <10 operations viewers

## Constitution Check
*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*
- **I MVP Validation First**: PASS — directly measures service discovery, journey success, feedback volume for Kochi MVP.
- **II Read-Only + Feedback**: PASS — no dataset mutation; feedback counted by generic vocabulary only.
- **III Open Access, Minimal Data**: PASS — counts-only, no login, no tracking; query terms explicitly excluded; matches allowed minimal aggregates class.
- **IV Monorepo Separation**: PASS — backend-only; no new public API; frontend unchanged.
- **V App-Owned Data + Provenance**: PASS — operational table only; transit provenance untouched.
- **VI Simple Synchronous Stack**: PASS — `F()` increments + Admin + optional prune management command; no queue/event bus.
- **VII Django Admin Ops**: PASS — dashboard is `ModelAdmin` list + CSV action, no separate admin frontend.
- **VIII Schedule Gating**: PASS — no schedule data required.
- **IX Meta AI**: PASS — no model changes; transcribe counts only, transcripts/audio never stored.

Post-design re-check: PASS — `research.md`, `data-model.md`, `contracts/`, `quickstart.md` introduce no new violations.

## Project Structure
### Documentation (this feature)
```text
specs/20261213-150217-lightweight-aggregate-telemetry/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── metrics-admin.md
└── tasks.md
```

### Source Code (repository root)
```text
backend/
├── apps/
│   ├── core/
│   │   ├── models.py          # MetricDay (new)
│   │   ├── metrics.py         # incr helpers (new)
│   │   ├── admin.py           # MetricDayAdmin + CSV (edit)
│   │   ├── management/commands/prune_metrics.py (optional, new)
│   │   └── tests/test_metrics.py (new)
│   ├── transport/api/views.py # instrument search + detail (edit)
│   ├── journey/views.py       # instrument journey + transcribe (edit)
│   └── feedback/views.py      # instrument feedback create (edit)
└── tests/
```
**Structure Decision**: Backend-only change in existing `backend/apps/` layout; `core` owns the operational entity; no frontend or infra changes.

## Complexity Tracking
No constitution violations requiring justification.
