# UI Contract: About Page (018-about-page)

**Spec**: [../spec.md](../spec.md) · No backend/API contract — frontend route contract only.

## Route contract

| Route | Renders | Notes |
|---|---|---|
| `/about` | About page (header + explainer + GitHub link + back nav) | Direct load and refresh MUST work (SPA fallback already configured) |
| `/` | Map view (unchanged) | Header now includes About entry |
| `/routes/:routeId` | Route overlay on map (unchanged) | Must keep working; `/about` route is declared before the `*` catch-all |

## Header contract

- Header contains a link labelled "About" with `href="/about"` on all main views (map + about).
- App title continues to link to `/`.

## About page contract

- Renders a top-level heading naming the project (e.g. "About Gonaj").
- Renders explainer text covering: name meaning, open-source public-transport purpose, Kochi/Greater Cochin focus, in-scope list, out-of-scope list, schedule-data caveat.
- Renders an external link: text identifies GitHub, `href` is exactly `https://github.com/eldh0se/gonaj-oss`, `target="_blank"`, `rel` includes `noopener noreferrer`.
- Renders a back action returning to `/` (header home link satisfies this; an explicit back link is acceptable in addition).
- Renders with zero network requests: blocking the GitHub destination MUST NOT affect page content.

## Styling

- About page MUST reuse the existing app header, page layout, and `App.css` visual language (typography, spacing, link/button styles).
- No new design system, fonts, or bespoke styles; new classes, if any, follow existing naming patterns.
- Content must remain readable at 360px width with no horizontal scrolling.

## Out of contract (explicitly unchanged)

- No new API endpoints, no Admin changes, no Caddy/Vite config changes, no analytics events.
