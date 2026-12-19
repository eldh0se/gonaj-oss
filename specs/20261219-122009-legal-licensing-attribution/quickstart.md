# Quickstart: Legal Licensing Attribution

## Prerequisites

- Backend env per `docs/setup-backend.md`; frontend `npm install`.

## Validate

1. **Docs**: open `README.md` license section → links to `LICENSE`, `DATA_LICENSES.md`, commercial placeholder. Open `DATA_LICENSES.md` → MIT-code-only, ODbL inventory, Collective rule, trademark notice. Expected: all anchors resolve.
2. **Site legal reach**: load `/`, open About → Code/Data/Brand sections present; footer links reach them in ≤2 activations.
3. **Map credit**: load map → credit `© OpenStreetMap contributors` links to `https://www.openstreetmap.org/copyright` in new tab. Block tiles (offline/devtools) → credit still visible; stops/search still work.
4. **Consent gate**: open Report → submit without tick → blocked message, no network row. Tick → submit succeeds; receipt and status lookup show unverified-staged notice; Admin shows staged `new` + acceptance version/time; canonical stops/routes unchanged.
5. **API**: `POST /api/v1/feedback/` without `license_accepted:true` → 400; with `true` → 201 + persisted version/timestamp.
6. **Tests**: `cd backend && python manage.py test apps.feedback` ; `cd frontend && npm test -- --run`.

## Deploy gate

- OSM credit verified in prod build; legal copy reviewed by maintainer.
