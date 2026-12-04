# Tasks: About Page

**Input**: Design documents from `/specs/018-about-page/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Included — quickstart.md and the UI contract require automated route/link tests (`npm test` must stay green), and the repo's established pattern is vitest + Testing Library in `frontend/src/App.test.jsx`.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm a green baseline before changing anything

- [X] T001 Run baseline frontend test suite with `npm test` in `frontend/` to confirm green starting point

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

No foundational tasks — this feature is frontend-only with no shared infrastructure, database, API, or config changes. Route registration is story-scoped (US1). Proceed directly to user stories.

**Checkpoint**: No blockers — user story implementation can begin immediately

---

## Phase 3: User Story 1 - Learn what Gonaj is (Priority: P1) 🎯 MVP

**Goal**: Visitor opens About from the header and reads the static explainer (name meaning, Kochi focus, MVP in-scope/out-of-scope, schedule-data caveat)

**Independent Test**: Open `/`, activate the "About" header link → explainer renders; load `/about` directly in a fresh tab → renders without going through the map (quickstart steps 1, 2, 5)

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T002 [US1] Write failing test: header "About" link navigates to `/about` and explainer heading renders in `frontend/src/App.test.jsx`
- [X] T003 [US1] Write failing test: `/about` deep-load via MemoryRouter initialEntries renders explainer without the map, with `fetch` stubbed to reject so the test also proves FR-007 zero-network render, in `frontend/src/App.test.jsx`

### Implementation for User Story 1

- [X] T004 [US1] Create AboutPage component with explainer sections reusing existing `App.css` classes (no new design system, fonts, or bespoke styles) in `frontend/src/components/AboutPage.jsx`
- [X] T005 [US1] Register `/about` route before the `*` catch-all and add header "About" Link in `frontend/src/App.jsx`
- [X] T006 [US1] Run `npm test` in `frontend/` and confirm US1 tests pass with no regressions

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Find the GitHub repository (Priority: P1)

**Goal**: About page links to the canonical GitHub repository in a new tab

**Independent Test**: Activate the GitHub link → opens `https://github.com/eldh0se/gonaj-oss` in a new tab; `href` matches exactly (quickstart step 3)

**Story dependency**: Builds on the US1 component (same file) — implement sequentially after Phase 3

### Tests for User Story 2

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T007 [US2] Write failing test: GitHub anchor has exact href `https://github.com/eldh0se/gonaj-oss` with `target="_blank"` and `rel` containing `noopener noreferrer` in `frontend/src/App.test.jsx`

### Implementation for User Story 2

- [X] T008 [US2] Add GitHub link section to the About page in `frontend/src/components/AboutPage.jsx` (depends on T004)
- [X] T009 [US2] Run `npm test` in `frontend/` and confirm US2 test passes with no regressions

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Return to the map (Priority: P2)

**Goal**: Visitor returns from the About page to the working map in a single action

**Independent Test**: Activate back/home navigation from `/about` → main map view returns fully usable; direct `/about` load still offers a way back (quickstart step 4)

### Tests for User Story 3

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T010 [US3] Write failing test: back/home navigation from `/about` returns to the map view in `frontend/src/App.test.jsx`

### Implementation for User Story 3

- [X] T011 [US3] Ensure back navigation from the About page (header title link and/or explicit back link) in `frontend/src/App.jsx` and `frontend/src/components/AboutPage.jsx` (depends on T005)
- [X] T012 [US3] Run `npm test` in `frontend/` and confirm US3 test passes with no regressions

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Styling compliance, end-to-end validation, final regression gate

- [X] T013 [P] Verify About page styling complies with the contract Styling section (reuses header/layout/App.css visual language, readable at 360px) by reviewing `frontend/src/components/AboutPage.jsx` against `specs/018-about-page/contracts/about-page.md`
- [X] T014 [P] Run quickstart end-to-end validation (steps 1-8: link, content, GitHub, return, deep-link, offline-GitHub, small screen, anonymous) per `specs/018-about-page/quickstart.md`
- [X] T015 Final regression gate: run `npm test` in `frontend/` and confirm existing routes (`/`, `/routes/:id`, `*` fallback) are unaffected

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: No tasks required - BLOCKS nothing
- **User Stories (Phase 3+)**: US1 first; US2 depends on US1 (same component file, sequential); US3 depends on US1 route work (sequential)
- **Polish (Final Phase)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: No dependencies on other stories - start immediately
- **User Story 2 (P1)**: Depends on US1 component existing (T004) - same-file extension
- **User Story 3 (P2)**: Depends on US1 route existing (T005) - navigation target must exist

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Component before route wiring where applicable (T004 before T005 is flexible; both before T006)
- Story verification (`npm test`) before moving to next priority

### Parallel Opportunities

- T002 + T003 are same-file (`App.test.jsx`) - run sequentially
- T013 + T014 can run in parallel (review vs manual validation, different artifacts)
- T015 runs last (final gate after all stories + polish checks)
- US phases are sequential by file dependency, not parallelizable across developers without coordination (all touch `App.jsx` / `AboutPage.jsx`)

---

## Parallel Example: Polish Phase

```bash
# T013 and T014 touch different artifacts and can run together:
Task: "Verify About page styling complies with contract Styling section in frontend/src/components/AboutPage.jsx"
Task: "Run quickstart end-to-end validation per specs/018-about-page/quickstart.md"
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 2)

1. Complete Phase 1: Setup (T001 baseline green)
2. Phase 2: Foundational - nothing required, skip
3. Complete Phase 3: User Story 1 (explainer + route + header link)
4. Complete Phase 4: User Story 2 (GitHub link - same-file follow-on)
5. **STOP and VALIDATE**: Test US1+US2 independently per quickstart steps 1-3, 5
6. Deploy/demo if ready

### Incremental Delivery

1. Setup baseline green → foundation ready (no-op)
2. Add User Story 1 → Test independently → MVP core (explainer reachable)
3. Add User Story 2 → Test independently → MVP complete (GitHub link)
4. Add User Story 3 → Test independently → Full feature (round-trip navigation)
5. Polish → styling compliance + quickstart validation + regression gate

### Single-Developer Note

All story phases touch `frontend/src/App.jsx` and/or `frontend/src/components/AboutPage.jsx` — implement sequentially T001 → T015. The whole feature is small enough to land as one increment after the MVP checkpoint.

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable per its Independent Test criteria
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Content gate (constitution Principle VIII): copy MUST say "schedule information where data exists" and MUST NOT imply timetables are available - enforced in T004 and reviewed in T013
- Styling gate (plan Constraints + contract Styling section): reuse header/layout/App.css visual language - enforced in T004 and reviewed in T013
- Avoid: new dependencies, backend/API changes, Caddy/Vite config changes, analytics events (all out of contract)
