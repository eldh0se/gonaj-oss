# Implementation Plan: Legal Licensing Attribution

**Branch**: `20261219-122009-legal-licensing-attribution` | **Date**: 2026-12-19 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/20261219-122009-legal-licensing-attribution/spec.md`

## Summary

Publish code/data/brand separation (MIT code-only, `DATA_LICENSES.md`, trademark notice, README + About/footer links), make OSM attribution a visible new-tab link in every map state with a named ODbL table/endpoint inventory and Collective-Database rule, and gate anonymous feedback on an unchecked CC0+fallback-grant checkbox whose acceptance (version + timestamp) is stored with the staged report. Parked: RTO schedules, live telemetry, commercial API tiers.

## Technical Context

**Language/Version**: Python 3.14 backend, JS/React 18.3 frontend (existing scaffold)

**Primary Dependencies**: Django + DRF 3.18, Leaflet 1.9.4, Vite 6 / Vitest 2.1

**Storage**: PostgreSQL (existing); one additive migration on `FeedbackReport` (license acceptance fields)

**Testing**: Django TestCase (`backend/apps/feedback/tests/`), Vitest (`frontend/src/**/*.test.jsx`)

**Target Platform**: Responsive web (existing deployable app)

**Project Type**: Web application (Django API + React frontend)

**Performance Goals**: No new latency budget; legal docs static; feedback POST unchanged in size class (two small fields)

**Constraints**: Anonymous, tracker-free; no PII in acceptance record; attribution visible including tile-failure state; keyboard/screen-reader operable consent

**Scale/Scope**: 5 new/edited docs, 1 model migration, 1 API field pair, 2–3 UI components (About, footer, ReportDialog, MapView credit)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I MVP validation: PASS — legal clarity + reusable corrections directly support trust and future evidence-based curation.
- II Read-only + feedback: PASS — reports stay `new`/staged, human triage in Admin; FR-011 adds no direct dataset mutation.
- III No accounts/minimal data: PASS — anonymous submit retained; only `license_version` + `license_accepted_at` added, no identity/tracking.
- IV Monorepo separation: PASS — frontend/backend interact only via versioned `/api/v1/feedback/` contract.
- V Provenance: PASS — no import/provenance changes; docs only inventory existing ODbL groups.
- VI Simple stack: PASS — docs + migration + UI copy; no new services, queues, or engines.
- VII Admin: PASS — acceptance fields surfaced read-only in Admin; triage workflow unchanged.
- VIII Schedule gates: PASS — schedule features untouched; parked items stay parked.
- IX AI: PASS — no model/provider/prompt changes.
- Compliance gate: OSM attribution + anonymous-feedback privacy review verified in quickstart before public deploy.

Post-design re-check: no new violations introduced (see research.md R4, data-model.md).

## Project Structure

### Documentation (this feature)

```text
specs/20261219-122009-legal-licensing-attribution/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── docs-contract.md
│   ├── map-attribution-contract.md
│   └── feedback-consent-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
DATA_LICENSES.md            # new
README.md                   # license section edit
frontend/src/components/
├── AboutPage.jsx           # legal sections
├── SiteHeader.jsx / App.jsx # footer legal links
├── MapView.jsx             # linked OSM credit (tileConfig render)
└── ReportDialog.jsx        # CC0+grant notice + unchecked checkbox gate
frontend/src/api/
├── tiles.js                # attribution URL constant
└── feedback.js             # license_version passthrough
backend/apps/feedback/
├── models.py               # license_version, license_accepted_at
├── migrations/0004_*.py    # additive migration
├── views.py                # require + persist acceptance (no serializers module)
└── admin.py                # read-only acceptance display
backend/apps/feedback/tests/
└── (validation/contract/admin additions)
frontend/src/components/*.test.jsx
└── (attribution + consent additions)
```

**Structure Decision**: Web-application layout; docs at repo root, API change additive and backward-compatible at validation layer (old clients without acceptance get 400 with actionable message), UI changes isolated to listed components.

## Complexity Tracking

No constitution violations; table not applicable.
