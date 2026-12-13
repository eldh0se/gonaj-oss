# Feature Specification: Lightweight Aggregate Telemetry

**Feature Branch**: `20261213-150217-lightweight-aggregate-telemetry`

**Created**: 2026-12-13

**Status**: Draft

**Input**: User description: "implement lightweight aggregate telemetry. MVP requires only minimal aggregates, no tracking. For current constraints, custom aggregate counters are preferred over a full telemetry platform. Eg:- search success, journey match rate, feedback counts. Existing Django logging and throttle cache already cover backend signals. Counts of usage and reliability. No names, no locations, no cookies. Only totals like 50 searches per day. Need simple daily counts, no user tracking. Please show: searches, route views, journey questions, answered vs not-answered, errors, feedback reports. One admin page with date-wise totals is enough. No cookies, no login, no personal data. Refer the current chat history for more info."

## Clarifications

### Session 2026-12-13

- Q: What should count as one search for the daily totals (FR-001)? → A: Submitted searches plus Find direct routes requests (automatic map area loads excluded).
- Q: Should throttled or rejected requests be included in the daily totals (FR-001 to FR-006)? → A: Exclude throttled and rejected requests from success totals, count blocks separately.
- Q: Should frontend-only failures such as map loading errors be included in the daily error totals (FR-005)? → A: Backend errors only, exclude frontend map loading failures.
- Q: Should voice transcription usage be counted separately from journey requests (FR-003)? → A: Count transcription requests and failures as separate daily totals.
- Q: Does the internal totals view need a data export for sharing (FR-007)? → A: On-screen totals plus CSV download of daily rows.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - View daily totals (Priority: P1)

A non-technical operations viewer opens a single internal page and sees date-wise totals for the MVP: searches, route views, journey questions, answered vs not-answered, errors, feedback reports.

**Why this priority**: This is the core value. Without one trusted place for daily totals, MVP usefulness cannot be judged.

**Independent Test**: Can be fully tested by generating known usage on two different days and verifying the internal page shows the correct per-day totals.

**Acceptance Scenarios**:

1. **Given** a day with 50 searches (30 with results, 20 without), 20 route views, 12 stop views, 2 search-area errors, and 10 feedback reports, **When** the viewer opens the totals page, **Then** that date row shows 50, 30, 20, 20, 12, 2, and 10 in the matching columns.
2. **Given** two days of usage, **When** the viewer reviews the page, **Then** each date appears as a separate row with its own totals.

---

### User Story 2 - Judge MVP usefulness from success rates (Priority: P1)

A manager compares answered vs not-answered journey requests and searches with vs without results to decide whether discovery is working. While automated answers are disabled, "answered" means direct routes were found.

**Why this priority**: Raw traffic is not success. Success rates directly answer whether users find transport options.

**Independent Test**: Can be fully tested by creating a mix of successful and unsuccessful searches and verifying the derived success rate matches the mix.

**Acceptance Scenarios**:

1. **Given** 10 journey requests with 7 finding direct routes, **When** the viewer checks that date, **Then** success is shown as 7 of 10.
2. **Given** automated answers are disabled, **When** journey totals are reviewed, **Then** no automated-answer metric is presented as success.

---

### User Story 3 - Verify no tracking (Priority: P2)

A privacy reviewer inspects what is stored and confirms totals contain no names, locations, cookies, identifiers, query text, or audio.

**Why this priority**: Open access without accounts is a governance constraint. Trust depends on provable minimisation.

**Independent Test**: Can be fully tested by performing searches and feedback submissions and confirming stored aggregates contain only counts.

**Acceptance Scenarios**:

1. **Given** usage and feedback activity, **When** stored aggregates are inspected, **Then** only counts and dates are present.
2. **Given** a public user, **When** the user browses or searches, **Then** no login is required and no tracking notice beyond aggregates is needed.

### Edge Cases

- What happens on a day with zero usage? The date row shows zeros or is absent without breaking totals.
- How are day boundaries handled? All events count toward a single calendar day in Asia/Kolkata time.
- What happens when automated answers are re-enabled later? The answered definition expands but historical direct-route totals keep their meaning.
- What happens during an error spike? Errors are counted by area (search, journey, feedback) without storing error details containing personal data.
- What happens under concurrent usage? Simultaneous events never lose counts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST record total searches per day, where a search is a submitted text search for routes/stops or a Find direct routes request; automatic map area loads MUST NOT be counted.
- **FR-002**: System MUST record total route detail views and stop detail views per day as separate totals.
- **FR-003**: System MUST record total journey requests per day.
- **FR-004**: System MUST record journey requests with results vs without results per day.
- **FR-005**: System MUST record total backend errors per day, grouped by area (search, journey, feedback); frontend-only map loading failures are out of scope.
- **FR-006**: System MUST record total feedback reports per day, grouped by category.
- **FR-007**: System MUST present all daily totals in a single internal date-wise view accessible only to authorized operations viewers and allow CSV download of daily rows.
- **FR-008**: System MUST NOT store personal data in aggregates, including names, locations, device identifiers, cookies, query text, transcripts, or audio.
- **FR-009**: System MUST attribute each event to one calendar day in Asia/Kolkata time.
- **FR-010**: System MUST require no login and set no tracking markers for public users to produce these totals.
- **FR-011**: System MUST retain daily totals for at least 180 days to allow trend review.
- **FR-012**: System MUST exclude throttled and rejected requests from success totals and record them as a separate blocked-request count per day.
- **FR-013**: System MUST record voice transcription requests and transcription failures as separate daily totals, distinct from journey request totals.
- **FR-014**: System MUST record text searches with results vs without results per day as separate totals.
- **FR-015**: Slow-response aggregates are out of scope; latency investigation MUST use existing structured request logs, not new counters.

### Key Entities *(include if feature involves data)*

- **Daily Aggregate**: One record per calendar date holding all counts for that date (searches with/without results, route views, stop views, journey asked/found, errors by area, feedback by category).
- **Event Category**: The type of happening being counted (search, route view, journey request, journey with result, error, feedback). Categories define which counter increases; no per-user linkage exists.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An operations viewer can find yesterday's searches, route views, journey success rate, errors, and feedback totals in under 2 minutes.
- **SC-002**: 100% of stored telemetry records contain only counts and dates with zero personal-data fields on audit.
- **SC-003**: Sampled usage reconciles with reported totals within 1% over a 7-day audit.
- **SC-004**: A manager can state journey success rate (`journey_found / journey_asked`) and search success rate (`search_found / (search_found + search_no_result)`) for any of the last 30 days from the internal view alone.

## Assumptions

- Public users remain anonymous; no user-level or session-level tracking is in scope.
- While automated answers are disabled, journey success means direct routes were found from the local dataset.
- A calendar day is defined in Asia/Kolkata time.
- The internal view serves a small operations team (fewer than 10 viewers) and low MVP traffic.
- Daily totals are sufficient; per-hour breakdowns, funnels, and session replay are out of scope.
- Retention of 180 days of daily rows is sufficient for validation trends.
- Slow-response tracking stays in existing logs; no per-request latency counters are added for the MVP.
- Search totals count debounced requests (300ms), so paused typing can yield multiple counts per intent; treat searches as directional volume and `journey_found / journey_asked` as the validation signal.
