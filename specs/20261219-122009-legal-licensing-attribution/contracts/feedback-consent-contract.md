# Feedback Consent Contract

- Request `POST /api/v1/feedback/` gains: `license_accepted: boolean (required true)`, `license_version: string (optional echo, server pins to active)`.
- Missing/false acceptance → `400 {detail: actionable message}`; no row created.
- Success persists `license_version=<active>` + `license_accepted_at=now` (server time); both non-editable thereafter; Admin exposes them via `readonly_fields` plus list-display. Legacy rows use `license_version="pre-notice"` with NULL acceptance time and are excluded from reuse-grant counts.
- UI: unchecked checkbox + concise CC0+grant notice with OSM mention; submit blocked until ticked; keyboard/screen-reader operable.
