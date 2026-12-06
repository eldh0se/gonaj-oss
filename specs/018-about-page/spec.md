# Feature Specification: About Page

**Feature Branch**: `018-about-page`

**Created**: 2026-12-04

**Status**: Draft

**Input**: User description: "Create an about page to explain what this project is about and link to Github. static explainer linked from header."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Learn what Gonaj is (Priority: P1)

A first-time visitor sees the Gonaj header, notices an "About" link, opens it, and reads a short static explanation of what the project is, who it serves, and what it can and cannot do yet.

**Why this priority**: This is the core value of the feature — answering "what is this?" for new users and setting correct MVP expectations, which directly supports MVP usefulness validation.

**Independent Test**: Can be fully tested by opening the app header, activating the About link, and reading the explainer; delivers value by informing the visitor without requiring any other feature.

**Acceptance Scenarios**:

1. **Given** the visitor is on any app view showing the header, **When** they activate the "About" link, **Then** a static About page is shown explaining the project.
2. **Given** the visitor is on the About page, **When** they read the content, **Then** they learn the project name meaning ("Go on a journey"), the Kochi/Greater Cochin focus, and the MVP scope (browse stops/routes, direct-service search, report discrepancies; no accounts, no realtime tracking, no mobile app).
3. **Given** the GitHub site is unreachable, **When** the visitor opens the About page, **Then** the full explainer text still renders.

---

### User Story 2 - Find the GitHub repository (Priority: P1)

A visitor who wants source code, contribution details, or further documentation follows a link from the About page to the project's GitHub repository.

**Why this priority**: The request explicitly requires a GitHub link; without it the page fails its stated purpose for open-source discovery.

**Independent Test**: Requires the US1 About page and route as a prerequisite; once it exists, this story is verifiable on its own by opening the About page and activating the GitHub link, connecting users to the repository.

**Acceptance Scenarios**:

1. **Given** the visitor is on the About page, **When** they activate the GitHub link, **Then** they are taken to `https://github.com/eldh0se/gonaj-oss` (opens in a new tab, clearly labelled as an external link).
2. **Given** the GitHub link is presented, **When** it is inspected, **Then** its destination matches the canonical repository URL and remains correct in deployed builds.

---

### User Story 3 - Return to the map (Priority: P2)

A visitor who opened the About page returns to the main map/search experience without losing their place or getting stuck.

**Why this priority**: Keeps the explainer a lightweight detour rather than a dead end; important for continued MVP validation but secondary to the explainer itself.

**Independent Test**: Requires the US1 About page and route as a prerequisite; once it exists, this story is verifiable on its own by opening the About page and navigating back, restoring the map experience.

**Acceptance Scenarios**:

1. **Given** the visitor is on the About page, **When** they activate the back/home navigation, **Then** they return to the main map view.
2. **Given** the visitor arrived via a direct about URL, **When** the page loads, **Then** header navigation and a way back to the main view are still available.

### Edge Cases

- What happens when the GitHub URL is unreachable (offline or blocked)? The about content itself must still render fully; the link failure must not break the page.
- How does the page behave on small screens? Content must remain readable without horizontal scrolling.
- How does the page behave without login or stored state? It must render identically for anonymous visitors with no account or session required.
- What happens on deep-link or refresh of the about URL? The About page must load directly without requiring prior navigation through the map.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The app header MUST include a visible "About" navigation entry on all main views.
- **FR-002**: The About page MUST present a static explanation of the project: name meaning, open-source public-transport information purpose, initial Kochi/Greater Cochin focus, and how to get from A to B.
- **FR-003**: The About page MUST state the current MVP scope in plain language: what users can do (browse stops/routes on a map, search direct options, report discrepancies) and what is out of scope (no accounts/login, no realtime tracking, no mobile app, schedule features only where data exists).
- **FR-004**: The About page MUST include a clearly labelled link to the GitHub repository at `https://github.com/eldh0se/gonaj-oss` that opens in a new tab.
- **FR-005**: The About page MUST be accessible without login, account, or tracking, consistent with open-access principles.
- **FR-006**: The About page MUST provide navigation back to the main map view (header home/title link and/or explicit back action).
- **FR-007**: The about content MUST remain fully readable when the GitHub link target is unreachable; link failure MUST NOT block page rendering.
- **FR-008**: The About page MUST be reachable via a stable, shareable URL path (e.g. `/about`) that loads directly on refresh and deep-link.

### Key Entities

- **About content**: Static explainer text (project purpose, region focus, MVP scope, data-source note, feedback note); no user data, no persistence, no per-user state. Attributes: title, body sections, GitHub URL, back-navigation target.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A first-time visitor can reach the about explainer from the header in under 30 seconds with no prior instruction.
- **SC-002**: 90% of sampled visitors can correctly state what Gonaj is for and name one out-of-scope item after reading the page.
- **SC-003**: The GitHub link takes visitors to the correct repository on first activation in 100% of trials.
- **SC-004**: The About page loads completely (all text visible) in under 3 seconds on a standard broadband connection and remains fully usable with no login.
- **SC-005**: Visitors can return from the About page to the working map in a single action with a 100% success rate.

## Assumptions

- About content is static and maintained with the codebase; no CMS or admin editing is required for this iteration.
- Content source is the project README and constitution (project purpose, Kochi focus, MVP scope, OSM import with provenance, no-login principle).
- Canonical GitHub URL is `https://github.com/eldh0se/gonaj-oss` (from git remote `origin`).
- "Linked from header" means a persistent header entry plus a stable `/about`-style path; exact label ("About") may be adjusted during design if equally discoverable.
- No analytics or per-user tracking is added to measure page views; validation uses minimal aggregate signals only.
- Responsive web delivery only; no native mobile app work is implied.
