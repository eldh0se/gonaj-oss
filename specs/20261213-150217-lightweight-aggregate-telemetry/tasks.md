# Tasks: Lightweight Aggregate Telemetry

**Input**: Design documents from `specs/20261213-150217-lightweight-aggregate-telemetry/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/metrics-admin.md, quickstart.md

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify baseline and scaffolding before model work

- [X] T001 Verify backend test baseline runs via `backend/manage.py test` in `backend/manage.py`
- [X] T002 [P] Verify Admin login and existing app registration in `backend/apps/core/admin.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Daily aggregate store, atomic helper, Admin shell — MUST complete before any story instrumentation

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Create MetricDay model with `date` PK plus integer counters in `backend/apps/core/models.py` (fields: `date` (date, primary key); all counters `int >= 0, default 0`; rules: `All counters non-negative integers; increments only`, `Exactly one row per date (get_or_create + atomic F() update)`, `No text/PII fields exist on this entity by design`)
- [X] T004 Generate and verify migration for MetricDay in `backend/apps/core/migrations/`
- [X] T005 Implement atomic `incr_metric(day, field)` helper using `F()` and Asia/Kolkata date in `backend/apps/core/metrics.py`
- [X] T006 Register MetricDayAdmin list view with CSV download action per `contracts/metrics-admin.md` in `backend/apps/core/admin.py` (cumulative column target; extended by T012 for US1 and T018 for US2)
- [X] T007 [P] Add MetricDay schema test (one-row-per-date, integers-only, no PII fields) in `backend/apps/core/tests/test_metrics.py`

**Checkpoint**: Foundation ready — `MetricDay` migrates, increments atomically, appears in Admin

---

## Phase 3: User Story 1 — View daily totals (Priority: P1) 🎯 MVP

**Goal**: Operations viewer sees date-wise searches, route/stop views, errors, feedback in one internal page plus CSV

**Independent Test**: Generate 2 text searches (1 hit, 1 miss), 1 route view, 1 stop view, 1 feedback; Admin row and CSV match expected counts

- [X] T008 [P] [US1] Instrument text-search counters (`searches` plus `search_found` when count > 0 else `search_no_result`, bbox excluded) in `backend/apps/transport/api/views.py`
- [X] T009 [US1] Instrument detail-view counters (`route_detail` → `route_views`; `stop_detail` → `stop_views`) in `backend/apps/transport/api/views.py`
- [X] T010 [P] [US1] Instrument feedback-created counters by category (`feedback_incorrect`, `feedback_missing`, `feedback_outdated`, `feedback_other`) in `backend/apps/feedback/views.py`
- [X] T011 [P] [US1] Instrument backend error counters by area (`error_search`, `error_journey`, `error_feedback`, frontend-only excluded) at area-aware call sites in `backend/apps/transport/api/views.py` (also cover journey and feedback areas from `backend/apps/journey/views.py` and `backend/apps/feedback/views.py`; keep `backend/apps/transport/api/errors.py` formatting-only)
- [X] T012 [US1] Wire US1 counters to Admin list and CSV column order in `backend/apps/core/admin.py` (depends on T008–T011)
- [X] T013 [US1] Add US1 increment tests (search found/miss, route/stop views, feedback category, error area) in `backend/apps/core/tests/test_metrics.py`
- [X] T014 [US1] Run quickstart validation for US1 scenarios in `specs/20261213-150217-lightweight-aggregate-telemetry/quickstart.md`

**Checkpoint**: US1 fully functional and testable independently — Admin + CSV show correct daily totals

---

## Phase 4: User Story 2 — Judge MVP usefulness (Priority: P1)

**Goal**: Manager derives journey and search success rates from asked/found totals while automated answers stay disabled

**Independent Test**: 10 journey requests with 7 direct-route hits show `journey_found=7`, `journey_no_result=3`; throttled calls appear only in `blocked`

- [X] T015 [P] [US2] Instrument journey counters (`journey_asked`, `journey_found` else `journey_no_result`, direct-routes also increment `searches`) in `backend/apps/journey/views.py`
- [X] T016 [P] [US2] Instrument throttled/rejected path to increment `blocked` only, excluded from success totals in `backend/apps/transport/api/throttling.py`
- [X] T017 [US2] Instrument transcription counters (`transcribe_asked`, `transcribe_failed`, never `journey_*` directly) in `backend/apps/journey/views.py`
- [X] T018 [US2] Expose success-rate columns and CSV fields per `contracts/metrics-admin.md` in `backend/apps/core/admin.py` (depends on T015–T017)
- [X] T019 [US2] Add US2 tests (journey found/miss, blocked exclusion, transcribe separation) in `backend/apps/core/tests/test_metrics.py`
- [X] T020 [US2] Run quickstart validation for US2 scenarios in `specs/20261213-150217-lightweight-aggregate-telemetry/quickstart.md`

**Checkpoint**: US1 AND US2 work independently — success rates computable from Admin/CSV alone

---

## Phase 5: User Story 3 — Verify no tracking (Priority: P2)

**Goal**: Privacy reviewer proves aggregates hold only counts and dates with no login or tracking

**Independent Test**: Usage plus feedback leaves schema with `date` + integers only; grep for query-text/transcript writes returns zero matches

- [X] T021 [US3] Add no-PII audit test (field allowlist, no query text/cookies/identifiers/transcripts/audio) in `backend/apps/core/tests/test_metrics.py`
- [X] T022 [US3] Verify public endpoints require no login and set no tracking markers in `backend/config/settings.py` (pass = anonymous reads work, `Set-Cookie` absent on public GETs, schema test green; no code change unless violation found)

**Checkpoint**: All stories independently functional with privacy guarantee proven

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Retention, docs, and final validation

- [X] T023 [P] Add optional prune-metrics management command for rows older than 180 days in `backend/apps/core/management/commands/prune_metrics.py`
- [X] T024 Verify telemetry overhead `<5ms p95` per request and Admin list `<2s` via timing assertion plus manual Admin load check in `backend/apps/core/metrics.py`
- [X] T025 Run full `quickstart.md` validation and reconcile 7-day sample within 1% in `specs/20261213-150217-lightweight-aggregate-telemetry/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories
- **User Stories (Phase 3+)**: Depend on Foundational; proceed in priority order P1 → P1 → P2, or in parallel if staffed
- **Polish (Final)**: Depends on all desired stories being complete

### User Story Dependencies

- **US1 (P1)**: Starts after Foundational; no dependencies on other stories
- **US2 (P1)**: Starts after Foundational; integrates counter columns with US1 but independently testable
- **US3 (P2)**: Starts after Foundational; audit covers US1+US2 counters but independently testable

### Within Each Story

- Models/helpers before view instrumentation
- Instrumentation before Admin wiring
- Implementation before tests run (tests verify increments, exclusions, CSV shape)
- Story complete before next priority

### Parallel Opportunities

- T002 runs parallel with T001 (different files)
- T007 runs parallel with model/helper tasks once model file exists
- T008, T010, T011 run in parallel (different files); T009 shares `backend/apps/transport/api/views.py` with T008 so it follows T008
- T015–T016 run in parallel (different files); T017 shares `backend/apps/journey/views.py` with T015 so it follows T015
- T023 runs parallel with final verification

---

## Parallel Example: User Story 1

```bash
# Launch US1 instrumentation together (different files, no ordering):
Task T008: "Instrument text-search counters in backend/apps/transport/api/views.py"
Task T010: "Instrument feedback-created counters in backend/apps/feedback/views.py"
Task T011: "Instrument backend error counters in backend/apps/transport/api/errors.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL)
3. Complete Phase 3: US1
4. **STOP and VALIDATE**: Admin row + CSV match quickstart US1 scenario
5. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational → foundation ready
2. US1 → test independently → deploy/demo (MVP)
3. US2 → success rates → deploy/demo
4. US3 → privacy audit → deploy/demo

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to US1/US2/US3 for traceability
- Each story independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate independently

---

## Phase 6: Convergence

**Purpose**: Close remaining verification gaps found in convergence review (no new behavior)

- [ ] T026 Add CSV download shape test asserting header order and values per `contracts/metrics-admin.md` in `backend/apps/core/tests/test_metrics.py` per FR-007 (partial)
- [ ] T027 Add prune command test covering 180-day minimum rejection and old-row deletion in `backend/apps/core/tests/test_metrics.py` per FR-011 (partial)
- [ ] T028 Add public-response header test asserting no login and no `Set-Cookie` on anonymous reads in `backend/apps/core/tests/test_metrics.py` per FR-010 (partial)
- [ ] T029 Record single-upsert timing check against plan performance goals in `backend/apps/core/metrics.py` per plan Technical Context (partial)
