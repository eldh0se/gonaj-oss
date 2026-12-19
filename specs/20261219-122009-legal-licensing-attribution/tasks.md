# Tasks: Legal Licensing Attribution

**Input**: Design documents from `/specs/20261219-122009-legal-licensing-attribution/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Baseline verification before changes

- [X] T001 Verify test baselines run for Django and vitest suites in `backend/` and `frontend/`
- [X] T002 [P] Confirm active inbound version `gonaj-inbound-1.0` recorded in `specs/20261219-122009-legal-licensing-attribution/spec.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared constants/decisions that all stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T003 Define active inbound license version constant `gonaj-inbound-1.0` for backend in `backend/apps/feedback/views.py`
- [X] T004 [P] Define matching inbound version constant for frontend in `frontend/src/api/feedback.js`
- [X] T005 Draft approved CC0+fallback notice copy with OSM mention for reuse in `DATA_LICENSES.md` and dialog

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Understand license coverage (Priority: P1) 🎯 MVP

**Goal**: MIT-code-only, data licenses, trademark notice published and reachable from site

**Independent Test**: README section links LICENSE + DATA_LICENSES.md + commercial placeholder; About shows Code/Data/Brand; footer reaches them in ≤2 activations

- [X] T006 [P] [US1] Create `DATA_LICENSES.md` skeleton with MIT-code-only scope, trademark notice, commercial placeholder, and empty ODbL/Collective headings in `DATA_LICENSES.md`
- [X] T007 [P] [US1] Expand README license section to link `LICENSE`, `DATA_LICENSES.md`, commercial placeholder in `README.md`
- [X] T008 [US1] Add Code/Data/Brand legal sections to About page in `frontend/src/components/AboutPage.jsx`
- [X] T009 [US1] Add footer legal links to About/data-license anchors in `frontend/src/App.jsx`
- [X] T010 [P] [US1] Add About/footer legal reachability test in `frontend/src/components/AboutPage.test.jsx`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - See OpenStreetMap credit (Priority: P1)

**Goal**: Visible linked OSM attribution in every map state with named ODbL inventory

**Independent Test**: Map shows `© OpenStreetMap contributors` new-tab link to copyright page; persists on tile failure; DATA_LICENSES.md names record groups + endpoints

- [X] T011 [P] [US2] Expose copyright URL constant alongside tile config in `frontend/src/api/tiles.js`
- [X] T012 [US2] Render linked `© OpenStreetMap contributors` credit (`target=_blank`, `rel="noopener noreferrer"`, visible text `© OpenStreetMap contributors`, `aria-label="OpenStreetMap copyright, external link opens in new tab"`) persistent across loading/empty/error/tile-failure in `frontend/src/components/MapView.jsx`
- [X] T013 [P] [US2] Add linked-attribution + tile-failure visibility tests in `frontend/src/components/MapView.test.jsx`
- [X] T014 [US2] Document named ODbL record groups and public read endpoints plus Collective rule in `DATA_LICENSES.md`

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Feedback reuse consent (Priority: P2)

**Goal**: Anonymous feedback gated on explicit CC0+grant checkbox; acceptance stored; staged workflow preserved

**Independent Test**: Unticked submit blocked with message and no row; ticked submit stores `license_version` + `license_accepted_at`, stays `new`, leaves canonical data untouched

- [X] T015 [US3] Add fields `license_version: CharField(max_length=32, default="gonaj-inbound-1.0")` and `license_accepted_at: DateTimeField(null=True, blank=True, server now on create for new rows, never client-supplied, immutable after create)` to `FeedbackReport` in `backend/apps/feedback/models.py`
- [X] T016 [US3] Create additive migration with legacy backfill (`license_version="pre-notice"`, `license_accepted_at=NULL`) preserving new-row default `gonaj-inbound-1.0` in `backend/apps/feedback/migrations/0004_feedbackreport_license_acceptance.py`
- [X] T017 [US3] Require `license_accepted: true`, pin `license_version` to active version, persist server timestamp, reject otherwise with 400 in `backend/apps/feedback/views.py`
- [X] T018 [P] [US3] Add validation tests (missing acceptance → 400 no row; accepted persists version+timestamp; non-writable guard) in `backend/apps/feedback/tests/test_validation.py`
- [X] T019 [P] [US3] Show acceptance fields as `readonly_fields=("license_version", "license_accepted_at")` plus list-display in Admin in `backend/apps/feedback/admin.py`
- [X] T020 [US3] Add CC0+grant notice with unchecked checkbox gating submit, keyboard/screen-reader operable, passing `license_accepted`/`license_version` in `frontend/src/components/ReportDialog.jsx`
- [X] T021 [US3] Pass through `license_accepted`/`license_version` without logging PII in `frontend/src/api/feedback.js`
- [X] T022 [P] [US3] Add consent-gate tests (blocked until ticked, blocked message, version passthrough) in `frontend/src/components/ReportDialog.test.jsx`
- [X] T023 [US3] Show unverified-staged notice (`not verified yet, staged for human review`) on receipt and status result in `frontend/src/components/StatusPage.jsx`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Verification and consistency across stories

- [X] T024 [P] Run `quickstart.md` end-to-end validation in `specs/20261219-122009-legal-licensing-attribution/quickstart.md`
- [X] T025 [P] Run backend and frontend suites per validation in `specs/20261219-122009-legal-licensing-attribution/quickstart.md`
- [X] T026 Verify no RTO/telemetry/commercial scope leak in `DATA_LICENSES.md` (also sweep `backend/apps/feedback/models.py`, `frontend/src/components/ReportDialog.jsx`)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P1 → P2)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Independently testable; T014 fills ODbL section in `DATA_LICENSES.md` after T006 skeleton
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - Independently testable

### Within Each User Story

- Models before views/services before UI
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- T002, T004, T006, T007, T010, T011, T013, T018, T019, T022, T024, T025 marked [P]
- Once Foundational completes, US1/US2/US3 can start in parallel (T006 creates the skeleton; T014 fills the ODbL section in sequence)

---

## Parallel Example: User Story 1

```text
Task: "Create DATA_LICENSES.md with MIT-code-only scope, ODbL inventory, Collective-Database reference-only rule, trademark notice, commercial placeholder in DATA_LICENSES.md"
Task: "Expand README license section to link LICENSE, DATA_LICENSES.md, commercial placeholder in README.md"
Task: "Add About/footer legal reachability test in frontend/src/components/AboutPage.test.jsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
