# Bug Assessment: Stop marker route list uses different styling

- **Slug**: stop-route-list-parity
- **Created**: 2026-12-24
- **Source**: pasted text
- **Verdict**: valid
- **Severity**: low

## Report (verbatim)

> The route list shown when the user click/tap on any stop marker should follow the same design as the main routes list.

## Symptom

On the map, opening a stop with serving routes shows a plain list of buttons instead of the full-width styled rows used in the Routes tab. Route selection still works; the mismatch affects presentation, not route data or navigation.

## Reproduction

1. Open the map page and select the Routes tab with a nonempty result list. Note the shape, spacing, and typography of the route buttons.
2. Click or tap a visible map stop marker whose stop is served by at least one route.
3. Compare the rows under **Serving routes** with those in the Routes tab. Expect the same row styling, with metadata shown only where available.

These steps are grounded in the code paths below; no browser reproduction was run during assessment.

## Suspected Code Paths

- [`frontend/src/components/MapView.jsx:178`](../../../frontend/src/components/MapView.jsx#L178) — stop marker click handlers forward the selected marker to the app.
- [`frontend/src/App.jsx:302`](../../../frontend/src/App.jsx#L302) — selecting a stop loads its detail and updates the stop card.
- [`frontend/src/App.jsx:479`](../../../frontend/src/App.jsx#L479) — the stop card renders serving routes as plain buttons, outside the main result list's styling scope.
- [`frontend/src/components/ResultsList.jsx:169`](../../../frontend/src/components/ResultsList.jsx#L169) — the Routes tab renders route-name markup and optional metadata in styled result rows.
- [`frontend/src/App.css:230`](../../../frontend/src/App.css#L230) — the list reset, spacing, and button styling are scoped to the main results list.
- [`backend/apps/transport/api/views.py:419`](../../../backend/apps/transport/api/views.py#L419) — stop-detail serving route entries contain only `id` and `name`.

## Root Cause Hypothesis

**Confidence: high.** The app renders route rows independently in the two contexts. Only the Routes tab uses the markup and CSS scope that give rows their visual design. The smaller stop-detail response explains why the rows cannot show the same metadata, but it does not prevent them from sharing the same layout and styles.

## Proposed Remediation

**Preferred**: Extract the route-row markup and its styling hook for reuse by the Routes tab and the stop card. Keep the existing main-list label and optional metadata behavior, and preserve the stop card's existing `Route <id>` fallback for a nullish name. Share the list spacing and row styles without applying main-results heading, search, or pagination styles to the overlay. Keep the stop card's loading, error, and empty states and route selection behavior unchanged. No backend change is needed.

**Files likely to change**:

- [`frontend/src/App.jsx`](../../../frontend/src/App.jsx)
- [`frontend/src/components/ResultsList.jsx`](../../../frontend/src/components/ResultsList.jsx)
- `frontend/src/components/RouteRow.jsx` (new shared component, if extracted)
- [`frontend/src/App.css`](../../../frontend/src/App.css)
- [`frontend/src/App.test.jsx`](../../../frontend/src/App.test.jsx)

**Tests to add or update**:

- Exercise the map marker callback with a stop that returns a serving route. Verify that the stop card and Routes tab give that route the same row presentation hooks, and that the stop row omits unavailable metadata while the main row still shows it when supplied.
- Select the serving route and verify that the expected route detail opens. Cover the existing null-name fallback with a fixture and retain the stop with no serving routes as an empty-state case.
- Compare both surfaces in a browser at desktop and mobile widths; DOM tests do not establish visual parity or rule out overflow in the overlay.

## Risks & Considerations

- Avoid broadening result-list selectors in a way that restyles unrelated overlay buttons or alters the Stops tab.
- Do not add route-detail requests per row to populate metadata; the fix requires no API changes, migrations, new dependencies, or logging changes.

## Open Questions

- None for visual parity using the existing stop-detail data.
