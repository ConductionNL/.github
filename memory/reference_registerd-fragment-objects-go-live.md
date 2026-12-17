---
name: registerd-fragment-objects-go-live
description: "components.objects[] in a register.d fragment creates LIVE OR objects on the next repair run — seed/example fixtures belong in the change folder"
metadata:
  node_type: memory
  type: reference
  originSessionId: bfd70571-4335-47cf-a887-5165737ba5e0
  hub: or-gotchas
  visibility: public
---

Anything declared under `components.objects[]` in a `lib/Settings/register.d/*.json` fragment (or the register monolith) is fed by `SettingsService` → OpenRegister `ConfigurationService::importFromApp()` and becomes **live objects fleet-wide on the next repair-step run** (`occ upgrade` / app enable). ADR-037 fragment version-hashing guarantees the re-import fires.

**Why it matters:** "example" or "seed fixture" data placed there ships to every instance. A change whose contract says "creates no live object" must keep fixtures OUT of the merge path.

**How to apply:** put illustrative fixtures in the change's own folder (`openspec/changes/<name>/seed-data.json`, @self envelope, placeholder values) — never globbed by SettingsService. Only put objects in `components.objects[]` when live seeding is the explicit intent (e.g. decidesk seed data per ADR-001). Validate fragments with the real-merge reflection technique (`SettingsService::deepMergeConfig()` per `RegisterFragmentMergeTest.php`) against monolith + all fragments, asserting pre-existing properties and `required` survive byte-identical. Discovered 2026-07-05 during openbuild `data-registers-schema-declaration` (PR #98). [[spectr-nextcloud-replatform]]
