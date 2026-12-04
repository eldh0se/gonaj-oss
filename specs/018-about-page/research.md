# Research: About Page (018-about-page)

**Date**: 2026-12-04
**Spec**: [spec.md](./spec.md)

All Technical Context unknowns are resolved below; no NEEDS CLARIFICATION remains.

## Decision 1: Route placement — `/about` Route above the catch-all

- **Decision**: Add `<Route path="/about" element={<AboutPage />}>` in `App`'s `<Routes>`, declared before the existing `<Route path="*" element={<MapPage />}>`. Keep `/` and `/routes/:routeId` behaviour unchanged.
- **Rationale**: `App.jsx` already uses react-router-dom v6 (`Routes`, `Route`, `Link`) with `*` falling through to `MapPage`; today `/about` would wrongly render the map. A dedicated route is the smallest change satisfying FR-008 (stable shareable URL, direct load on refresh/deep-link).
- **Alternatives considered**:
  - Modal/overlay on top of the map — rejected: cannot satisfy FR-008 deep-link/shareable-URL without a route anyway, and adds overlay state complexity.
  - Standalone static HTML page outside the SPA — rejected: duplicates header/footer, breaks SPA navigation and styling, and complicates the Caddy/Vite setup for no benefit.

## Decision 2: Component location — `frontend/src/components/AboutPage.jsx`

- **Decision**: New presentational component `AboutPage.jsx` under `frontend/src/components/`, following the existing flat-components convention (all UI lives in `components/`; there is no `pages/` directory). Header in `App.jsx` gains an "About" `Link`.
- **Rationale**: Matches scaffold precedent (JSX permitted where the scaffold sets the precedent per constitution amendment v1.4.0); keeps the diff to ~2 files plus tests.
- **Alternatives considered**: New `pages/` directory — rejected: no such convention exists in this repo; consistency beats layering at this size.

## Decision 3: Content source and form — static JSX from README + constitution

- **Decision**: Hardcoded static JSX sections: what Gonaj is ("Go on a journey", open-source public-transport information), Kochi/Greater Cochin focus, MVP in-scope vs out-of-scope (incl. "schedule information where data exists" per Principle VIII — never promise timetables), and a GitHub section. No backend, no API, no CMS/Admin.
- **Rationale**: Spec assumptions fix content source to README + constitution; static text satisfies FR-002/FR-003/FR-007 (renders with zero network) and keeps Principles II/III/VII intact (read-only, no accounts, no admin UI).
- **Alternatives considered**: Backend-driven content/API — rejected: unjustified complexity, violates Principle VI for a static explainer.

## Decision 4: GitHub link — hardcoded canonical URL, new tab

- **Decision**: `<a href="https://github.com/eldh0se/gonaj-oss" target="_blank" rel="noopener noreferrer">` with an explicit "(external)" label. Canonical URL verified against git remote `origin`. A test asserts the exact `href`.
- **Rationale**: Satisfies FR-004; `rel="noopener noreferrer"` is the standard safe-new-tab practice; exact-href test guards against drift in deployed builds (spec acceptance scenario 2.2).
- **Alternatives considered**: Config/env-driven URL — rejected: single canonical repo, no per-environment variance; hardcoding plus a test is simpler and verifiable.

## Decision 5: Deep-link infrastructure — no change needed

- **Decision**: No Caddy/Vite config change. Production `Caddyfile` already has `try_files {path} /index.html` SPA fallback, so `/about` serves the bundle; dev uses Vite default SPA fallback with `BrowserRouter`; tests use `MemoryRouter` with `initialEntries={["/about"]}` following existing `App.test.jsx` patterns (`/routes/7` precedent).
- **Rationale**: Verified by reading `Caddyfile`, `vite.config.js`, `main.jsx` (BrowserRouter), and `App.test.jsx` (MemoryRouter deep-link tests). Frontend-only feature: no API proxy involvement.
- **Alternatives considered**: Hash routing or server redirects — rejected: unnecessary; current stack already handles path routing.

## Decision 6: Testing — extend existing vitest suite

- **Decision**: Add tests in the style of `App.test.jsx` (vitest + Testing Library, `MemoryRouter`): (a) header shows About link on `/` and navigates to `/about`; (b) `/about` renders explainer headings/content; (c) GitHub link has exact href + new-tab attributes; (d) back/home navigation returns to map. Run with `npm test` (`vitest run`) in `frontend/`.
- **Rationale**: Matches repo's established test runner and patterns; covers every acceptance scenario in the spec without new tooling.
- **Alternatives considered**: E2E/browser tests — rejected: no such harness exists in the repo; unit/route tests suffice for static content.
