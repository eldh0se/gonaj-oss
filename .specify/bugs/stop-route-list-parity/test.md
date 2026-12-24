# Bug Verification: Stop marker route list design parity

- **Slug**: stop-route-list-parity
- **Tested**: 2026-12-24
- **Assessment**: [assessment.md](./assessment.md)
- **Fix**: [fix.md](./fix.md)
- **Result**: verified

## Summary

The original symptom no longer reproduces in local Chromium: serving-route rows opened from a Leaflet stop marker match the main Routes list at desktop and mobile viewport widths. The targeted regression tests and production build pass.

## Checks Performed

| Check | Command / Action | Result | Notes |
|-------|------------------|--------|-------|
| Reproduction (post-fix) | Local headless Chromium: open Routes tab, click a Leaflet stop marker, compare serving rows, select a serving route | pass | Repeated at 1280 × 900 and 390 × 844 with mocked API responses. Computed button/name styles and list spacing match; rows fill their width; no horizontal overflow; route detail opens. |
| New / updated tests and regression suite | `npm --prefix frontend test -- --silent src/App.test.jsx src/components/RouteOverlay.test.jsx src/components/SearchBox.test.jsx` | pass | Exit 0: 34 passed, 1 skipped across 3 files. Covers map-marker selection, metadata, null-name fallback, empty state, search/result lists, and route overlays. |
| Production build | `npm --prefix frontend run build` | pass | Exit 0; Vite built 50 modules successfully. |
| Whitespace validation | `git diff --check` | pass | Exit 0; no errors. |
| Lint / type-check | Not configured in the frontend package scripts | skipped | No additional tooling introduced. |

## Output Excerpts

```text
Test Files  3 passed (3)
     Tests  34 passed | 1 skipped (35)

✓ 50 modules transformed.
✓ built in 651ms

1280x900: PASS — marker opens stop, row/name styles and spacing match,
full-width rows, no overflow, fallback/metadata correct, route navigation works
390x844: PASS — marker opens stop, row/name styles and spacing match,
full-width rows, no overflow, fallback/metadata correct, route navigation works
```

## Residual Risks

- Browser verification used local mocked API responses and blocked remote map tiles, not a deployed backend or production dataset.
- The mobile check used a narrow viewport with mouse input; physical-device touch and other browsers were not exercised.
- One existing test was skipped by the test suite. No new failures were observed in the targeted modules; the complete frontend and backend suites were not run.

## Recommendation

Close the bug as verified locally end-to-end. No source changes were made during verification. The temporary browser and development server were stopped after the checks.
