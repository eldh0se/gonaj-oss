# Data Licenses

This document explains what each part of Gonaj is covered by. The
source code is MIT-licensed (see [LICENSE](LICENSE)); data layers,
map imagery, and the project brand carry their own terms below.

## 1. Source code (MIT only)

All software in this repository — backend, frontend, docs, and specs —
is released under the MIT License. MIT covers code only. It does not
grant rights to the datasets described below, nor to the Gonaj name
or logo (see Trademark).

## 2. Base map and stop geometry (Open Data Commons ODbL 1.0)

Street network, stop positions, and route memberships are derived from
[OpenStreetMap](https://www.openstreetmap.org/copyright) snapshots
imported offline and carry the
[Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/).
Rendered maps are a Produced Work: every map view credits
`© OpenStreetMap contributors` with a link to the ODbL copyright page.

ODbL-derived record groups:

- `transport.Stop`, `transport.Route`, `transport.RouteMaster`,
  route/stop memberships, and the `ImportRun`/`OsmSnapshot`
  provenance rows that describe the extract.

Public read endpoints serving ODbL-derived data:

- stop search, area listing, and stop detail;
- route search, route detail, and direct-connectivity answers built
  from the imported stop/route matrix.

## 3. Collective Database rule

Each external data layer (official schedules, crowdsourced corrections)
stays logically separate from the ODbL layer. Layers are linked only by
reference keys (record IDs, coordinates) — stop/route geometry is never
merged or re-licensed. Do not import third-party schedule data into
OpenStreetMap unless its license explicitly allows it.

## 4. Crowdsourced corrections (CC0 1.0 + fallback grant)

By submitting a correction, the contributor dedicates factual transit
edits to the public domain under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), or —
where a dedication is unenforceable — grants Gonaj a worldwide,
perpetual, irrevocable, royalty-free, sub-licensable license to use,
modify, commercialize, and contribute the edits to OpenStreetMap.

- Inbound notice version: `gonaj-inbound-1.0`.
- Submissions stay staged for human review and never edit canonical
  data directly; only accepted, reviewed reports inform curation.

## 5. Trademark

The `Gonaj` name, logo, and the `gonaj.in` service identity are not
covered by the MIT license. Forks and redeployments must use a
different name and logo so they cannot impersonate the official
service.

## 6. Commercial terms (placeholder)

Free public use of this site continues without tracking. Separate
commercial terms for bulk data access or high-volume API use will be
published here when they exist; until then, contact the maintainers.
