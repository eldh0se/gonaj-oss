# Quickstart: About Page (018-about-page)

**Spec**: [spec.md](./spec.md) · **Contract**: [contracts/about-page.md](./contracts/about-page.md)

## Prerequisites

- Node toolchain for `frontend/` (see `frontend/package.json`).
- No backend or database needed — this feature is frontend-only.

## Run

```sh
cd frontend
npm install   # first time only
npm run dev   # Vite dev server
npm test      # vitest run — must pass before and after the change
```

## Validate (maps to spec acceptance scenarios)

1. **Header link (US1-1)**: Open `/`, confirm a visible "About" link in the header; activate it → About page appears.
2. **Explainer content (US1-2)**: Read the view → name meaning ("Go on a journey"), Kochi focus, in-scope/out-of-scope lists all present.
3. **GitHub link (US2)**: Activate the GitHub link → opens `https://github.com/eldh0se/gonaj-oss` in a new tab; inspect `href` for exact match.
4. **Return (US3)**: Activate back/home navigation → main map view returns, fully usable.
5. **Deep-link**: Load `/about` directly in a fresh tab and refresh → view renders without going through the map first.
6. **Offline-GitHub**: Block `github.com` (or go offline) → about text still renders completely.
7. **Small screen**: Narrow viewport to 360px → no horizontal scrolling, all text readable.
8. **Anonymous**: No login prompt or state anywhere in the flow.

## Regression guard

- Existing routes still work: `/` map, `/routes/:id` overlay, `*` fallback.
- Full suite green: `cd frontend && npm test`.
