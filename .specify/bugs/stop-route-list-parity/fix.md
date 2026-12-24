# Bug Fix: Match stop marker route rows to the Routes tab

- **Slug**: stop-route-list-parity
- **Fixed**: 2026-12-24
- **Assessment**: [assessment.md](./assessment.md)
- **Status**: applied

## Summary

The stop card and Routes tab now render serving routes with the same row markup and styles. The stop card still uses its existing API data and name fallback, and selecting a row still opens route detail.

## Changes

| File | Change | Notes |
|------|--------|-------|
| [RouteRow.jsx](../../../frontend/src/components/RouteRow.jsx) | Added | Shared route button, label markup, and optional metadata. |
| [ResultsList.jsx](../../../frontend/src/components/ResultsList.jsx) | Modified | Uses the shared row and retains the main list's label formatting and pagination. |
| [App.jsx](../../../frontend/src/App.jsx) | Modified | Uses the shared row for serving routes and retains the `Route <id>` fallback. |
| [App.css](../../../frontend/src/App.css) | Modified | Shares list spacing and button styling and removes the obsolete stop-card list overrides. |
| [App.test.jsx](../../../frontend/src/App.test.jsx) | Modified | Covers marker selection, row parity, and unchanged navigation and empty-state behavior. |

## Tests Added or Updated

- [App.test.jsx](../../../frontend/src/App.test.jsx): opening the stop from its map marker produces the shared route row, omits unavailable metadata, preserves the null-name fallback, and opens the expected route detail when selected.
- [App.test.jsx](../../../frontend/src/App.test.jsx): the existing stop-card centering test now also asserts the empty serving-routes message.

## Local Verification

- `npm --prefix frontend test -- --silent src/App.test.jsx src/components/RouteOverlay.test.jsx` → 22 passed, 1 skipped.
- `npm --prefix frontend run build` → passed.
- `git diff --check` → passed.
- Local headless Chromium with mocked API responses: clicked a Leaflet stop marker at 1280 × 900 and 390 × 844. Computed row styles and list spacing matched the Routes tab, rows filled the list width, the stop card had no horizontal overflow, and selecting a serving route opened route detail at both sizes.

## Deviations from Assessment

None.

## Follow-ups

- Run `/speckit-bug-test slug=stop-route-list-parity` for workflow verification.
