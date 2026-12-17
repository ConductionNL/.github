---
name: or-seed-cli-gotchas
description: "Why OpenRegister seed/repair steps silently no-op on CLI/automated installs — RBAC, id-hydration, availability"
metadata:
  node_type: memory
  type: reference
  originSessionId: a572df6f-ea14-43fa-be45-747ced3c16c9
  hub: or-gotchas
  visibility: public
---

Procest's Bezwaar/Beroep caseTypes never seeded on the :8080 (CLI/automated) install. Root-caused 2026-06-22 to THREE bugs that likely affect every OR-backed seed in the fleet (other procest seeds + other apps using the same `SeedDataService.getObjectId` pattern):

1. **`isEnabledForUser('openregister')` is false in session-less contexts** (occ, repair steps, background jobs) even when OR is enabled globally → the repair's availability guard `return`ed early. Fix: also accept `IAppManager::isInstalled()`.

2. **OR `saveObject` enforces RBAC against the current user**; occ/CLI runs as `Anonymous` → *"User 'Anonymous' does not have permission to 'create' objects in schema 'Case Type'"*. Web installs work (admin request context); CLI/automated installs silently fail. Fix: an occ command that impersonates an admin via `IUserSession::setUser($firstAdminFromGroupManager)` before seeding. (Matches the fleet `shillinq:rules:seed-testdata` / `hrmq:rules:seed-testdata` manual-seed pattern.)

3. **`saveObject`'s returned entity is NOT hydrated with the new id** — both `getId()` and `getUuid()` return empty. So `getObjectId(savedObject)` returned `''`, and child objects got an empty parent ref (statusType.caseType='' → fails uuid-format validation; roleType schema was lenient so they were created BROKEN with empty caseType). Fix: assign deterministic UUIDs in the create payload UP FRONT (OR honors a provided `id`/`uuid` on create — proven) and use those, rather than reading the id back off the return. Prefer `getUuid()` over `getId()` in `getObjectId` as a fallback.

Implemented in procest: `lib/Command/SeedBezwaarBeroepCommand.php` (`occ procest:bezwaar:seed`, idempotent, admin-impersonating) + `SeedDataService` (caseTypeId from seed uuid, status/role ids generated up front) + `SettingsService::isOpenRegisterAvailable` (isInstalled fallback). Commit a62b65adc on origin/development. `occ procest:bezwaar:seed` → 2 caseTypes + 19 statusTypes + 10 roleTypes + 2 workflows.

CAVEAT still open: the inline repair step `SeedBezwaarBeroepData` does NOT impersonate, so CLI/automated installs still won't auto-seed — run the occ command post-install. Web installs auto-seed fine. Related: [[layered-versioned-app-deltas-2026-06-21]] caseType/seed work in procest. Bezwaar/Beroep caseTypes have FIXED uuids in `lib/Settings/bezwaar_seed_data.json` (`…be2a`/`…be30`) so the manifest's Bezwaren/Beroepen case-filtered views reference them portably.
