# Feature Specification: Legal Licensing Attribution

**Feature Branch**: `20261219-122009-legal-licensing-attribution`

**Created**: 2026-12-19

**Status**: Draft

**Input**: User description: "Code/data/brand separation (DATA_LICENSES.md, README license section, trademark notice, legal links); OSM ODbL compliance (visible linked attribution on all map states, ODbL tables/endpoints documented, Collective Database reference-only rule); static crowdsourcing inbound license (submission CC0/grant notice, explicit acceptance, recorded acceptance, staging-only unverified workflow). Items 3/5/6 (RTO schedules, live telemetry, anti-scrape monetization) parked."

## Clarifications

### Session 2026-12-19
- Q: How precisely must the data-licenses document identify ODbL-covered records and endpoints? → A: Named record groups and public endpoints (Option A).
- Q: How should the map credit link to the OpenStreetMap copyright page behave? → A: New tab external link to copyright page (Option A).
- Q: Where should site visitors find the code, data, and brand license explanations? → A: Expand About page sections plus footer links (Option A).
- Q: How must visitors accept the reuse notice before a feedback report can be sent? → A: Unchecked checkbox, submit blocked until ticked (Option A).
- Q: What inbound-rights wording should the feedback dialog require acceptance of? → A: CC0 dedication plus fallback perpetual sublicensable grant including OSM rights (Option B).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Understand what the license covers (Priority: P1)

A visitor wonders whether they may reuse the app, map data, or brand. They open the project license documentation from the README and from the site, and learn that source code is MIT, map/data layers carry separate data licenses, and the Gonaj name and logo are not covered by MIT and must not be reused by forks.

**Why this priority**: Prevents legal misunderstanding and brand impersonation; foundational for civic trust and MIT adoption.

**Independent Test**: Can be fully tested by opening the README license section, the data-licenses document, and the site legal links; delivers clarity without any map or feedback interaction.

**Acceptance Scenarios**:

1. **Given** a visitor reads the README license section, **When** they look for code versus data terms, **Then** they find that MIT covers source code only and are directed to the data-licenses document for data layers and commercial-terms placeholder.
2. **Given** a visitor reads the data-licenses document, **When** they look for brand terms, **Then** they find that the Gonaj name and logo require separate permission and forks must use a different name and logo.
3. **Given** a visitor is on the site, **When** they seek legal information, **Then** they can reach the license and data-license explanations from the About content and site footer.

### User Story 2 - See OpenStreetMap credit on the map (Priority: P1)

A map viewer notices small credit text on the map, understands the base map comes from OpenStreetMap contributors, and can open the official OSM copyright page.

**Why this priority**: ODbL Produced-Work attribution is a legal obligation for every map render.

**Independent Test**: Can be fully tested by loading the map, zooming/panning, and simulating tile failure; attribution stays visible and the copyright link works.

**Acceptance Scenarios**:

1. **Given** the map is displayed with tiles, **When** the viewer looks at the map credit area, **Then** a visible `© OpenStreetMap contributors` notice is shown and activates the official OSM copyright page.
2. **Given** map imagery fails to load, **When** stops, search, and route details still work, **Then** the OSM credit remains visible and accurate.
3. **Given** a contributor reads project docs, **When** they ask which stored records and read endpoints contain ODbL-derived data, **Then** the data-licenses document names them.

### User Story 3 - Submit feedback with informed reuse consent (Priority: P2)

An anonymous visitor reports a wrong route or missing stop. Before sending, they see a short notice explaining that factual transit edits may be reused, commercialized, and contributed upstream to OpenStreetMap, explicitly accept it, and receive confirmation that the report is unverified and staged for human review.

**Why this priority**: Without inbound rights the project cannot legally reuse corrections in a commercial API or push fixes upstream.

**Independent Test**: Can be fully tested by opening the report dialog, attempting submit without acceptance, then accepting and submitting; delivers a receipt and a staged report without requiring map or license-doc changes.

**Acceptance Scenarios**:

1. **Given** the report dialog is open, **When** the visitor reads the submission area, **Then** a concise reuse notice (public-domain dedication plus perpetual sublicensable grant including OSM contribution) is shown.
2. **Given** the visitor has not accepted the reuse notice, **When** they attempt to submit, **Then** submission is blocked with a clear message and nothing is stored.
3. **Given** the visitor accepts and submits a valid report, **When** the report is stored, **Then** the acceptance (license version and time) is recorded with the report and the report enters an unverified staged state for human moderation, never directly modifying canonical data.

### Edge Cases

- What happens when the OSM copyright page is unreachable? Map and credit still render; the link failure must not break the map.
- How does the reuse notice behave for screen-reader and keyboard users? It must be readable, focusable, and acceptance must be operable without a pointer.
- What happens when a previously accepted report is edited before submit? Acceptance remains required at submit time; no silent submission.
- What happens when legal docs are opened offline or fail to load? The app shell must still render; legal content degrades to its last deployed static text.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Project MUST publish a data-licenses document declaring that MIT covers source code only and identifying separate terms for each data layer.
- **FR-002**: README license section MUST direct readers to the code license, the data-licenses document, and a commercial-terms placeholder.
- **FR-003**: Project MUST publish a trademark notice stating the Gonaj name and logo are not granted under MIT and forks must rebrand.
- **FR-004**: Site MUST expose legal explanations (code license, data licenses, brand notice) via expanded About page sections plus footer links.
- **FR-005**: Map view MUST always display a visible `© OpenStreetMap contributors` credit that opens the official OSM copyright page in a new tab as a labelled external link with accessible name `OpenStreetMap copyright, external link opens in new tab`, in every map state including tile failure.
- **FR-006**: Data-licenses document MUST enumerate by name which stored record groups and public read endpoints contain ODbL-derived data.
- **FR-007**: Data-licenses document MUST state the Collective Database rule: external schedule/crowdsourced layers stay logically separate and link to OSM records by reference key only, with no geometry merging.
- **FR-008**: Feedback submission MUST present a concise inbound-rights notice combining CC0 public-domain dedication with a fallback worldwide perpetual irrevocable royalty-free sublicensable grant including OSM contribution rights before submit.
- **FR-009**: Feedback submission MUST require explicit acceptance via an initially unchecked checkbox; submit MUST stay disabled/blocked until ticked, and unaccepted submissions MUST NOT be stored.
- **FR-010**: System MUST record inbound-rights acceptance (license identifier/version and acceptance time) with each feedback report created after release; pre-existing rows are marked `pre-notice` with no acceptance time and are excluded from reuse-grant compliance counts.
- **FR-011**: Submitted feedback MUST enter an unverified staged state for human moderation and MUST NOT directly modify canonical transit records.
- **FR-012**: The submission receipt and the public feedback status lookup MUST describe reports as unverified and staged for human review until reviewed.

### Key Entities

- **License documentation**: Code license statement, data-licenses document, trademark notice; explains what each artifact covers and where commercial terms live.
- **ODbL dataset scope**: The set of stored record groups and read endpoints derived from OpenStreetMap; subject to ODbL attribution and share-alike boundary.
- **Feedback reuse grant**: Visitor's acceptance of public-domain dedication and reuse grant for a submitted correction, recorded with version and time; report stays staged until human review.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of map states checked (tiles loaded, zoomed, panned, tiles failed) show the linked OSM credit.
- **SC-002**: 9 out of 10 first-time reviewers can correctly state in under 2 minutes that code is MIT, data has separate terms, and forks must rebrand.
- **SC-003**: 100% of stored feedback reports created after release carry a recorded reuse-grant acceptance.
- **SC-004**: Zero accepted feedback reports modify canonical transit records without a separate human moderation action.
- **SC-005**: Legal explanations are reachable within 2 activations from any site view (header/footer/About).

## Assumptions

- License stays MIT for code; no license change in this feature.
- RTO/RTI schedule licensing, live GPS telemetry consent, and metered/commercial API tiers are explicitly out of scope (parked).
- Inbound-rights notice uses a single combined CC0-dedication plus fallback grant text; exact legal wording is subject to maintainer review before release.
- OSM remains the only ODbL data source in scope; no new ODbL imports land with this feature.
- Site remains anonymous and tracker-free; acceptance records contain no personal data beyond the report itself.
