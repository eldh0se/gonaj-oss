# Data Model: Legal Licensing Attribution

## Changes (additive only)

### FeedbackReport += reuse-grant acceptance

- `license_version: CharField(max_length=32, default="gonaj-inbound-1.0")` — inbound-notice version accepted for new rows. Server pins to active version on create; client echo optional. Legacy rows use `pre-notice`.
- `license_accepted_at: DateTimeField(null=True, blank=True)` — server timestamp of acceptance for new rows. Set server-side, never client-supplied. Legacy rows keep NULL.
- Validation: `feedback` POST MUST reject when checkbox acceptance absent/false or version mismatch with 400 + actionable message; NOTHING persisted.
- State machine unchanged: `new → reviewed → resolved/dismissed`; acceptance fields immutable after create, exposed via `readonly_fields` plus list-display in Admin.
- Backfill: existing rows get `license_version="pre-notice"` + `license_accepted_at=NULL`; new rows always carry `gonaj-inbound-1.0` and server time.

### License documentation (not database)

- `DATA_LICENSES.md`: MIT-code-only statement, ODbL inventory (record groups + endpoints), Collective-Database reference-only rule, trademark notice, commercial placeholder.
- `README.md` license section: pointer to LICENSE + DATA_LICENSES.md + commercial placeholder.

### ODbL scope (inventory, no schema change)

- Record groups: `transport.Stop`, `transport.Route`, `transport.RouteMaster`, route/stop memberships, `ImportRun`/`OsmSnapshot` provenance where OSM-derived.
- Endpoints: public read endpoints serving stops/routes/connectivity (map/search/detail) — named in DATA_LICENSES.md.

## Non-goals

No RTO schedule tables, no telemetry schema, no commercial entitlements in this feature.
