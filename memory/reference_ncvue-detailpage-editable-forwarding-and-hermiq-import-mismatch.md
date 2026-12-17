---
name: ncvue-detailpage-editable-forwarding-and-hermiq-import-mismatch
description: CnDetailPage content.editable must be forwarded on the type:data widget path; hermiq register-import breaks on OR unstable.15
metadata:
  node_type: memory
  type: reference
  originSessionId: 697f3ca4-57d0-421c-9de3-1291eca2eea4
  modified: 2026-07-22T23:02:26.639Z
  hub: hub_platform
  visibility: public
---

Two findings from live-verifying the hermiq agent detail page (2026-07-18).

## CnDetailPage `content.editable` forwarding — 3 separate render paths
`CnDetailPage.vue` renders `CnObjectDataWidget` in DIFFERENT places, each needing its OWN `:editable` binding:
- **manifest `type:"data"` widget** (from `config.widgets[]`, e.g. hermiq's `agent-core`) — the branch guarded by `v-if="isDataWidget(item) && currentSchema"` (~line 326). THIS is the one a manifest `content.editable:false` must reach.
- **auto-body** CnObjectDataWidget (default detail body) — separate instance.
- **geo** widget — has `:editable="widgetContentFor(item).editable !== false"` and always did.

🔥 The item-2d fix "make the detail page use one editor" set `agent-core.content.editable:false` in the manifest, but the forwarding `:editable="widgetContentFor(item).editable !== false"` was applied to the WRONG path (auto-body/geo) / only landed on **Codeberg beta**, so the **published GitHub beta.216 had no `:editable` on the type:data widget** → the inline click-to-edit pencils stayed on. Fixed in nc-vue **beta.217** (ConductionNL/nextcloud-vue#514) by adding the binding right after `:columns` on the type:data `CnObjectDataWidget`; hermiq pinned via #20. `CnObjectDataWidget` honours `editable:false` fully (`isEditable() → if(!this.editable) return false`; prop default true). 🔑 A "reported-done-but-dead" fix that only a LIVE browser run caught — grep the compiled dist (`grep -c "editable.*!== false" dist/esm/components/CnDetailPage/CnDetailPage.vue.js` must be ≥2) to confirm a publish actually carries it. See [[ncvue-publish-min-release-age-and-github-token]], [[github-primary-codeberg-mirror]].

## hermiq register re-import fails on OpenRegister 0.2.17-unstable.15
`InitializeSettings` repair step → `Repair warning: Hermiq configuration import issue: Call to undefined method OCA\OpenRegister\Db\OrganisationMapper::getDefaultOrganisationFromConfig()`. The deployed OR (0.2.17-unstable.15) lacks that method, so `occ upgrade`/repair does NOT re-import `hermiq_register.json` → any NEW Agent schema field (e.g. item-6 `uploadFolder`) never goes live (`imported_config_hermiq_version` stays empty; DB schema lacks the field). Pre-existing env mismatch, not caused by the schema change. Verify a field is live: `psql ... "select properties::text like '%uploadFolder%' from oc_openregister_schemas where slug='agent'"`.

## Two agent-detail blockers — ROOT-CAUSED + FIXED (2026-07-20/22)
Both were real backend bugs (NOT env-only), each with a real root cause + merged fix, live-verified end-to-end:
- 🔥🔥 **Skill install 500** = an **OpenRegister core bug**, not OR-version noise. `ValidateObject::transformPropertyForOpenRegister` only strips an array-items `$ref` when `is_object($propertySchema->items)` — but `Schema::getSchemaObject()` returns `items` as a **PHP associative array** for some schemas (e.g. hermiq `Skill.installedOn.items {"$ref":"Agent"}`), so the strip is SKIPPED, the bare `$ref` reaches Opis → `UnresolvedReferenceException: schema:///Agent#` → HTTP 500 on EVERY skill install. Scalar string `$ref` (Memory.agentId) is fine — separate branch, no object cast. Fix = normalise array-shaped `items` to an object before the strip (**OR PR #2041**, +regression test in `ValidateObjectArrayRefTest`). 🔑 Debug technique that cracked it: a CLI bootstrap probe (`require lib/base.php` → `ObjectService`/`ValidateObject` → `validateObject()`) showed `items is_object=false / is_array=true` + reproduced the throw; after the fix `valid=true`. Also surfaced: hermiq Skill imported as slug **`agentskill`** (collided with a pre-existing `skill` id 21) — a red herring here, but note the collision.
- 🔥 **Tool-catalog 403** = a **hermiq authz gap**. `ToolOversightController::canAccessAgent` denied any private agent the caller didn't own/wasn't invited to, with NO admin bypass. Seeded agents read `owner="__system__"` (confirmed HTTP-context via OR `@self.owner`, not just CLI) + `isPrivate=true`, so an instance admin could open the detail page (OR admin-read) but got 403 on the tool-grants/activity oversight widgets. Fix = `IGroupManager::isAdmin` bypass as the final clause (**hermiq PR #22**) — scoped to the oversight controller. 🔑 magic-table `owner` column says "admin" but OR's `getOwner()`/`@self.owner` returns `__system__` — trust the OR read, not the column.
✅ Live-verified after deploy: skill install → 200 + widget shows "…· Detach"; tool-catalog → 200 (60 tools) + granted-only toggle. Item 2b's frontend `installedOn`-read fix was necessary but NOT sufficient — the OR 500 was the real blocker.

## Deploy/verify mechanics that worked
- Served checkout = bind-mount `apps-extra/hermiq → custom_apps/hermiq`; `js/` is **gitignored** (built, not committed) — a fresh `npm run build` is required after switching code, and browsers need a cache-bust: `occ config:app:set core cachebuster --value=<n+1>`.
- Force PHP opcache clear: `docker exec nextcloud apachectl -k graceful`.
- 🔥 The concurrent-session collision RECURRED even after preserving their WIP to a branch: the OTHER session switched the served checkout back to its branch mid-verify (info.xml 0.1.80 vs installed 0.1.86 → **503 downgrade-refused**). Recovery: `occ config:app:set hermiq installed_version --value=<their info.xml version>` + rebuild THEIR `js/` (their `package.json` pin) so JS matches their PHP. LESSON: "user says idle" ≠ idle — a shared dev instance with another live session is unsafe to deploy onto, full stop.
