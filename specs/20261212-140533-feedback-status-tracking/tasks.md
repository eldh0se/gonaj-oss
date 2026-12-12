# Tasks: Feedback Status Tracking

**Input**: Design documents from `/specs/20261212-140533-feedback-status-tracking/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/status-lookup.md, quickstart.md

**Tests**: Included — plan.md explicitly specifies backend (`test_lookup_contract.py`, `test_lookup_validation.py`, `test_lookup_throttle.py`, extend `test_admin.py`) and frontend (`StatusPage.test.jsx`, `api/feedback.js` tests, App routing test) suites, and the repo gate requires green suites.

**Organization**: Tasks grouped by user story; each story is an independently testable increment.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Exact file paths in every description

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm green baseline before feature work

- [X] T001 [P] Run backend baseline suite (`cd backend && python manage.py test apps.feedback`) and confirm green before changes
- [X] T002 [P] Run frontend baseline suite (`cd frontend && npm test`) and confirm green before changes

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared schema + configuration every story depends on. MUST complete before ANY user story work.

- [X] T003 [P] Add `public_response` (`TextField(blank=True, default="", validators=[MaxLengthValidator(2000)])`) and `private_note` (`TextField(blank=True, default="")`) to `FeedbackReport` in `backend/apps/feedback/models.py` and generate the migration in `backend/apps/feedback/migrations/` via `makemigrations`
- [X] T004 [P] Add lookup throttle rates in `backend/config/settings.py` (`feedback_lookup_min` via `FEEDBACK_LOOKUP_THROTTLE_MINUTE` default `30/min`, `feedback_lookup_day` via `FEEDBACK_LOOKUP_THROTTLE_DAY` default `200/day`, `feedback_lookup_miss_min` via `FEEDBACK_LOOKUP_MISS_MINUTE` default `10/min`) and document all three vars in `.env.prod.example`

**Checkpoint**: Migration applies cleanly; rates resolve from env with documented defaults — user story work can now begin.

---

## Phase 3: User Story 1 — Check my feedback status by reference (Priority: P1) 🎯 MVP skeleton

**Goal**: Any passenger opens `/feedback/status`, submits a `FB-XXXXXXXX` reference through the form, and sees the passenger-worded status, category, submission date, 140-char excerpt, and public response (or no-message-yet state). No login.

**Independent Test**: File a report via the 017 dialog, open `/feedback/status` logged-out, enter the reference lowercase with surrounding spaces, and confirm the correct `Received` status plus excerpt; repeat with an unknown reference and confirm the not-found guidance (quickstart step 1).

### Tests for User Story 1

> Write these FIRST; ensure they FAIL before implementation.

- [X] T005 [P] [US1] Contract test for `POST /api/v1/feedback/lookup/` in `backend/apps/feedback/tests/test_lookup_contract.py` (200 shape `{reference, status, category, submitted_at, excerpt, public_response}` with `public_response: null` when empty; full `message` and `private_note` absent; 400 malformed; 404 unknown; 429 throttled)
- [X] T006 [P] [US1] Validation test (whitespace-trim + uppercase normalisation, malformed-shape 400, unknown-reference 404, excerpt equals first 140 leading chars, excerpt equals whole message when shorter than 140 chars) in `backend/apps/feedback/tests/test_lookup_validation.py`
- [X] T007 [P] [US1] Frontend suite for form states (idle/loading/result/format-error/not-found/throttled/network-error with preserved input, single in-flight submit, uppercase normalisation) in `frontend/src/components/StatusPage.test.jsx`

### Implementation for User Story 1

- [X] T008 [US1] Implement `lookup()` view in `backend/apps/feedback/views.py` (validate body → trim/uppercase/shape-check → DB lookup by unique `reference` → consume `feedback_lookup_min/day` budgets → build whitelist-only response with computed 140-char excerpt and `public_response` or `null`; 400/404/429 per contract C1)
- [X] T009 [US1] Wire `path("feedback/lookup/", ...)` for the lookup view in `backend/apps/feedback/urls.py`
- [X] T010 [P] [US1] Implement `getFeedbackStatus(reference, {signal})` (POST JSON body, `ApiError` mapping, abort support) in `frontend/src/api/feedback.js`
- [X] T011 [US1] Create status page (form-only reference input, states machine, `new→Received / reviewed→Reviewed / dismissed→Closed` wording table, labelled result fields Reference/Status/Category/Submitted/Your message/Curator response, excerpt + response/no-message-yet rendering, Enter submits, focus management) in `frontend/src/components/StatusPage.jsx`
- [X] T012 [US1] Add `/feedback/status` route plus header status button next to the report button in `frontend/src/App.jsx`
- [X] T013 [P] [US1] Update 017 receipt copy to link the saved reference to `/feedback/status` in `frontend/src/components/ReportDialog.jsx` (and update `frontend/src/components/ReportDialog.test.jsx`)

**Checkpoint**: US1 fully functional and testable independently per its Independent Test above.

---

## Phase 4: User Story 2 — Curator adds a response visible to the passenger (Priority: P1)

**Goal**: Curator authors/edits/clears the public response (and keeps a separate private note) in Django Admin; each change is visible on the next public lookup, and the private note never leaks.

**Independent Test**: In Admin add a public response + private note, save, look up the reference (requires US1 endpoint), confirm the response shows and the private note is absent from the response body; edit then clear and confirm the page follows (quickstart step 2). Admin persistence itself is verifiable without US1.

**Depends on**: Foundational (columns) for implementation; US1 lookup endpoint for end-to-end visibility verification.

### Tests for User Story 2

- [X] T014 [P] [US2] Extend `backend/apps/feedback/tests/test_admin.py` (both `public_response` and `private_note` editable; over-long `public_response` over 2000 chars rejected by model validation; all passenger-submitted fields readonly; status transitions intact; add/edit/clear lifecycle reflected via lookup test client with private-note exclusion asserted on the response body)

### Implementation for User Story 2

- [X] T015 [US2] Configure `FeedbackReportAdmin` in `backend/apps/feedback/admin.py` (editable `public_response` labelled shown-to-passenger + `private_note` labelled never-public; passenger fields stay readonly)

**Checkpoint**: US1 + US2 work together — the full passenger↔curator loop is closed.

---

## Phase 5: User Story 3 — Failed or abusive lookups fail plainly (Priority: P2)

**Goal**: Enumeration-style probing is slowed by a miss-only budget while genuine mistypes stay usable; abuse visibility exists as aggregates only with zero per-lookup tracking.

**Independent Test**: Drive sustained unknown-reference lookups and confirm the miss budget (default `10/min`) throttles probing while valid lookups keep working; confirm `lookup_total/hit/miss` aggregates increment with no IP→reference records anywhere; confirm the reference never appears in URL/history and lookup traffic uses POST body only (quickstart steps 3–4).

### Tests for User Story 3

- [X] T016 [P] [US3] Abuse tests in `backend/apps/feedback/tests/test_lookup_throttle.py` (normal `feedback_lookup_min/day` budgets; miss-only `feedback_lookup_miss_min` budget slows sustained misses without blocking hits; aggregate counters increment; no per-lookup IP→reference record created)

### Implementation for User Story 3

- [X] T017 [US3] Enforce the miss-only budget plus `lookup_total`/`lookup_hit`/`lookup_miss` aggregate counters in `backend/apps/feedback/views.py`, reusing the `_HashedThrottle` + explicit-check pattern from `backend/apps/transport/api/throttling.py`

**Checkpoint**: All user stories independently functional; abuse surface hardened per clarify decisions.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: End-to-end validation and regression sweep

- [X] T018 Run `quickstart.md` validation (all 5 steps) in `specs/20261212-140533-feedback-status-tracking/quickstart.md` and fix any deviations
- [X] T019 [P] Run full suites green (`cd backend && python manage.py test apps.feedback`, `cd frontend && npm test`) including the untouched 017 submit flow and receipt tests

## Phase 7: Resolved state + backend-owned display status (follow-up)

**Purpose**: Terminal `resolved` triage state; raw queue vocabulary removed from the public contract

**Tests first** (write, confirm FAIL, then implement):

- [X] T020 [P] Update backend tests: `backend/apps/feedback/tests/test_lookup_contract.py` (200 shape carries `display_status` for `new`/`reviewed`/`resolved`/`dismissed` incl. a `resolved` fixture; raw `status` key absent from every response) and `backend/apps/feedback/tests/test_admin.py` (`resolved` in the status-transition loop)
- [X] T021 [P] Update `frontend/src/components/StatusPage.test.jsx` (mocks carry `display_status`; assert `In review` and `Closed`; no wording-table behaviour expected)

**Implementation**:

- [X] T022 Add `resolved` to `STATUS_CHOICES` in `backend/apps/feedback/models.py` and generate the migration via `makemigrations`
- [X] T023 Return backend-mapped `display_status` (`new`→Received, `reviewed`→In review, `resolved`→Closed, `dismissed`→Closed) and drop raw `status` from the lookup response in `backend/apps/feedback/views.py`
- [X] T024 Render `display_status` verbatim and remove the `STATUS_WORDING` table in `frontend/src/components/StatusPage.jsx`
- [X] T025 Run full suites green (`cd backend && python manage.py test apps.feedback`, `cd frontend && npm test`)

**Checkpoint**: No public response anywhere contains raw triage vocabulary; curators can mark reports resolved.

---

## Phase 8: Shared site header (follow-up)

**Purpose**: Status page uses the same header as every other page

- [X] T026 [P] Update `frontend/src/components/StatusPage.test.jsx` (router-wrapped renders; header shows brand/About links and both action buttons; report button calls the handler)
- [X] T027 Extract shared `SiteHeader` in `frontend/src/components/SiteHeader.jsx`, lift the single report dialog to `App` level, and use the header in `MapPage` and `StatusPage` (`frontend/src/App.jsx`, `frontend/src/components/StatusPage.jsx`)

---

## Phase 9: Mobile burger menu for secondary header actions (follow-up)

**Purpose**: Declutter the shared header on narrow viewports without hiding the report entry

- [ ] T028 [P] Extend header tests (`frontend/src/components/StatusPage.test.jsx` or new `frontend/src/components/SiteHeader.test.jsx`): burger toggles the menu, selection and Escape close it, `aria-expanded` reflects state, Report button stays outside the menu
- [ ] T029 Implement the burger menu in `frontend/src/components/SiteHeader.jsx` + `frontend/src/App.css` (≤48rem: `About` + status button collapse into the menu; Report stays visible)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories (shared columns + rates)
- **User Stories (Phase 3–5)**: Depend on Foundational
  - US1 → US2 (US2's end-to-end visibility check needs the US1 endpoint; US2's Admin work itself needs only Foundational)
  - US3 needs US1's endpoint (adds miss-budget enforcement to the lookup path)
  - Recommended order: US1 → US2 → US3 (priority + dependency order coincide)
- **Polish (Phase 6)**: Depends on all stories complete

### Within Each Story

- Tests written FIRST and confirmed FAIL before implementation (T005–T007 → T008–T013; T014 → T015; T016 → T017)
- Endpoint/view before wiring; API client before page; page before route/nav

### Parallel Opportunities

- T001 ∥ T002 (baseline suites); T003 ∥ T004 (different files: models vs settings)
- T005 ∥ T006 ∥ T007 (three separate test files); T010 ∥ backend track (different files); T013 ∥ page track
- T014, T016 test files can be drafted in parallel once Foundational + US1 respectively land
- T019 ∥ T018 (suite run vs manual quickstart pass)

---

## Parallel Example: User Story 1

```bash
# Launch all US1 tests together (different files, no dependencies):
Task: "Contract test for POST /api/v1/feedback/lookup/ in backend/apps/feedback/tests/test_lookup_contract.py"
Task: "Validation test in backend/apps/feedback/tests/test_lookup_validation.py"
Task: "Frontend suite in frontend/src/components/StatusPage.test.jsx"

# Launch independent implementation tracks together:
Task: "Implement getFeedbackStatus in frontend/src/api/feedback.js"
Task: "Update receipt copy in frontend/src/components/ReportDialog.jsx"
```

---

## Implementation Strategy

### MVP First

1. Complete Phase 1 (Setup) + Phase 2 (Foundational)
2. Complete Phase 3 (US1: lookup skeleton + page)
3. **STOP and VALIDATE** per US1 Independent Test
4. Add Phase 4 (US2) to close the curator loop → shippable MVP (lookup + responses)
5. Add Phase 5 (US3) abuse hardening → hardened release

### Incremental Delivery

Setup + Foundational → US1 (lookup works, no-message-yet always) → US2 (responses flow) → US3 (abuse-hardened) → Polish (quickstart + green suites). Each step leaves all previous stories working.

---

## Notes

- [P] = different files, no dependencies on incomplete work
- [US1]/[US2]/[US3] map to spec user stories for traceability
- Verbatim constraints preserved from data-model.md: `TextField(blank=True, default="")`, first-140-char excerpt, `new/reviewed/dismissed`, budget defaults `30/min`, `200/day`, miss `10/min`
- Private-note exclusion is asserted at the response-body level, not by trust in serializers
- Commit after each task or logical group; stop at any checkpoint to validate
