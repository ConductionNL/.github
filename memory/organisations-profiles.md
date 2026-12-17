---
name: organisations-profiles
description: "OpenRegister Organisations and User Profiles"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---
# OpenRegister Organisations and User Profiles

## Dual Organisation System
- **Nextcloud orgs** (`/api/organisations`): integer IDs + UUIDs, RBAC system. `organisation` system field references these.
- **Register org objects** (`/api/objects/voorzieningen/organisatie`): separate UUIDs, data fields (`organisatie`, `geregistreerdDoor`).
- Different entities — creating register object does NOT create Nextcloud org.
- `/api/organisations/{uuid}/join` only accepts Nextcloud org UUIDs.
- System auto-stamps `organisation` RBAC field with user's active Nextcloud org UUID on object creation.
- Test setup: join users to Nextcloud org BEFORE creating objects as that user.

## UUID Matching Requirement (Critical for Permissions)
- The frontend fetches org data from `voorzieningen/organisatie/{activeOrg.uuid}` where `activeOrg.uuid` comes from the login API's internal org table.
- **The internal Nextcloud org UUID MUST match a register object UUID** in `voorzieningen/organisatie` — otherwise the fetch returns 404 and edit/delete buttons are disabled.
- `test-setup.sh` creates register org objects with the **same UUID** as the internal org (via `_overrideUuid` or re-creation).
- The `checkOrganizationPermissions()` function in `tilburg-woo-ui/src/utilities/organization-permissions.js` compares `userActiveOrg.uuid` (internal) with `object['@self'].organisation` (register).
- **Admin user limitation**: "Default Organisation" (the auto-created org) has NO matching register object. Admin will always see org fetch 404 errors in console. This is expected — use test personas for beheer testing.

## Test Setup (softwarecatalog/test-setup.sh)
- Password for ALL test accounts: set in test-setup.sh (not recorded here)
- `create_object()` filters by `@self.owner` to avoid matching stale objects from previous test runs
- `dienst` schema: `type` field must be an **array** (e.g., `["Implementatieondersteuning"]`), not a string
- Run `CLEANUP_DUPLICATES=1 bash test-setup.sh` to remove duplicate test objects from old runs
- Org assignments: jan.pietersen → Test Leverancier BV, maria.vanderberg → Test Gemeente, linda.bakker → Test Samenwerking
- Set active org via: `docker exec nextcloud php occ user:setting '{user}' openregister active_organisation {uuid}`

## User Profile vs Contact Person Objects
- `/api/user/me` (GET/PUT): Nextcloud IConfig fields (firstName, lastName, middleName, functie, email)
- Stored in `core/firstName` etc. + AccountManager, NOT in contactpersoon register objects
- "Mijn Account" page reads from `/api/user/me`
- Test setup: `PUT /api/user/me` to seed fields per user
