# Data Model: About Page (018-about-page)

**Spec**: [spec.md](./spec.md) · **Date**: 2026-12-04

No persistent entities. This feature introduces no database tables, no API resources, no migrations, and no per-user state. The single conceptual entity is static content compiled into the frontend bundle.

## Entity: About content (static, code-owned)

| Field | Description | Source |
|---|---|---|
| `title` | Page heading ("About Gonaj") | Fixed string |
| `body_sections` | Explainer sections: project purpose + name meaning; Kochi/Greater Cochin focus; MVP in-scope list; MVP out-of-scope list; data-source note (OSM snapshot import, provenance-tracked); feedback note | README + constitution |
| `github_url` | Canonical repository URL `https://github.com/eldh0se/gonaj-oss` | git remote `origin`, hardcoded |
| `back_target` | Navigation target returning to the main map (`/`) | Fixed route |

## Validation rules

- `github_url` MUST equal the canonical URL exactly; enforced by test asserting the anchor `href`.
- Body MUST NOT promise schedule/timetable availability beyond "where data exists" (constitution Principle VIII gate).
- Body MUST NOT reference accounts, login, tracking, or native apps as available (Principles II/III + stack constraints).
- No validation beyond static review: there are no inputs, no forms, no state transitions.

## Relationships & lifecycle

- None. Content has no relations to `Route`/`Stop`/other domain entities, no CRUD, no lifecycle — it ships with the bundle and changes only via code edits.
