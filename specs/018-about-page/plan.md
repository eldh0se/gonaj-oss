# Implementation Plan: About Page

**Branch**: `018-about-page` | **Date**: 2026-12-04 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/018-about-page/spec.md`

## Summary

Add a static About page explaining what Gonaj is (name, Kochi focus, MVP scope) with a link to `https://github.com/eldh0se/gonaj-oss`, reachable from the app header at a stable `/about` route. Approach: new presentational component `frontend/src/components/AboutPage.jsx`, one `/about` route declared before the `*` catch-all in `App.jsx`, header `Link`, and vitest route tests. No backend, API, database, or infra changes. See [research.md](./research.md) for decisions.

## Technical Context

**Language/Version**: JavaScript with JSX on React 18.3.1 + react-router-dom 6.28.0 (JSX permitted by scaffold precedent, constitution v1.4.0)

**Primary Dependencies**: `react`, `react-dom`, `react-router-dom` (all already in `frontend/package.json`); no new dependencies

**Storage**: N/A — static content in the bundle; no database, no API, no persistence

**Testing**: vitest 2.1.8 + @testing-library/react + jsdom via `npm test` (`vitest run`) in `frontend/`

**Target Platform**: Responsive web frontend (desktop + mobile browsers); no native app

**Project Type**: Web application — frontend-only change

**Performance Goals**: Static render with zero data fetching; full text visible in under 3s on standard broadband (SC-004); no measurable impact on map views

**Constraints**: No login/accounts/tracking (Principle III); read-only, no dataset or Admin changes (Principles II/VII); must not promise unavailable schedule data (Principle VIII); must not break `/`, `/routes/:routeId`, `*` routes; GitHub link opens in new tab with `noopener noreferrer`; About page MUST reuse the existing app header, layout, and `App.css` visual language — no new design system, fonts, or bespoke styles

**Scale/Scope**: One new component + one route + header link + tests (~2 source files, ~1 test addition); content in English, maintained in code

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design — all pass.*

- **I. MVP Validation First** — PASS: explainer sets correct expectations and aids usefulness validation; supports the "is it useful?" question without expanding scope.
- **II. Read-Only Product** — PASS: static text only; no dataset mutation, no new feedback mechanics.
- **III. Open Access / Minimal Data** — PASS: no login, no tracking, no analytics events; identical render for anonymous visitors.
- **IV. Monorepo Separation** — PASS: frontend-only; cross-boundary API untouched.
- **V. Provenance** — PASS: no data records created or altered.
- **VI. Simple Synchronous Stack** — PASS: no new tech, deps, or services; reuses existing router.
- **VII. Django Admin** — PASS: N/A, no data operations; no admin UI built.
- **VIII. Schedule Gating** — PASS with content gate: copy MUST say "schedule information where data exists" and MUST NOT imply timetables are available. Enforced in contract + quickstart review step.
- **IX. Meta AI** — PASS: N/A, no AI involvement.

## Project Structure

### Documentation (this feature)

```text
specs/018-about-page/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   └── about-page.md    # UI route/header/view contract (no API contract: none exists)
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
frontend/
├── src/
│   ├── App.jsx                        # add /about Route + header "About" Link
│   ├── App.test.jsx                   # extend: about route/link/content/back-nav tests
│   └── components/
│       └── AboutPage.jsx              # NEW: static explainer + GitHub link
└── (unchanged: main.jsx, api/, other components, vite.config.js, Caddyfile, backend/)
```

**Structure Decision**: Option 2 (Web application), frontend-only slice. New component goes in the existing flat `frontend/src/components/` directory (no `pages/` convention exists). No backend, config, or infra files change: Caddy's `try_files {path} /index.html` already provides the SPA fallback for `/about` deep-links.

## Complexity Tracking

No constitution violations — this section is intentionally empty.
