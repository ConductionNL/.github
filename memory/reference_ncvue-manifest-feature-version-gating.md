---
name: ncvue-manifest-feature-version-gating
description: "nc-vue manifest features are version-gated (menuItem.query, children keyed-merge); USE_LOCAL_LIB sibling shadows node_modules"
metadata:
  node_type: memory
  type: reference
  originSessionId: bf1a3445-e04f-4597-af20-cf46ba88f53d
  hub: ops-incidents
  visibility: public
---

Manifest capabilities live in @conduction/nextcloud-vue and are **version-gated** — a leaf app that emits a newer manifest shape will silently fail schema validation (see [[manifest-validation-discards-backend-delta]]) if its pinned nc-vue predates the feature. Two that bit procest's case-type nav (PR#163) 2026-07-07:
- `menuItem.query` (schema `$defs/menuItem` allows `query`; renderer builds `router.push({name,query})`) — needed so `/api/manifest` children can pass `?caseType=<uuid>`. Absent in published **beta.146** (procest was pinned `^1.0.0-beta.145`); present from ~beta.151+ and on origin/beta+development.
- `children:'id'` in `KEYED_ARRAYS` (mergeManifestDelta) — without it a delta REPLACES a menu group's whole `children[]` (dropping the app's own leaves) instead of merging by id.
Fix: bump the dep (`npm i @conduction/nextcloud-vue@1.0.0-beta.158`), rebuild.

**USE_LOCAL_LIB trap (webpack.config.js):** `useLocalLib = process.env.USE_LOCAL_LIB==='false' ? false : fs.existsSync('../nextcloud-vue/src')`. So if a sibling `apps-extra/nextcloud-vue` checkout EXISTS, the local build **aliases nc-vue to that sibling and IGNORES node_modules** — bumping the npm dep does nothing until you build with `USE_LOCAL_LIB=false`. The sibling here sat on an old branch (beta.141) and shadowed the beta.158 install; `[compared for emit]` in webpack output = byte-identical bundle = you're building the wrong nc-vue. Also clear `node_modules/.cache` if a filesystem-cache serves stale modules.

Immutable-cache after a local rebuild: bump `appinfo/info.xml` <version> AND `occ config:app:set <app> installed_version --value=X` so the `?v=` asset buster changes. See [[nc-immutable-cache-bust]], [[ncvue-app-lib-resolution-and-beta-publish]].

**Two CnIndexPage card/filter gaps (beta.158):** (1) the index self-fetch base `filter` (useSelfFetchList.resolveFilterMap) resolves ONLY `@route.<name>`/`:param` tokens — NOT `@me`/the resolveFilterTokens grammar. To scope an index to the current user, use a thin custom wrapper mounting `<CnIndexPage :filter="{ assignee: uid }">` with uid from `getCurrentUser().uid` (procest MyWorkCards.vue). (2) Card view (`view-mode=cards` → CnCardGrid → CnObjectCard) does NOT apply column `formatter`s — relation/enum columns (caseType/status) render raw UUIDs in cards; only the table view resolves cnFormatters. Same in the stock Cases index. A `config.cardComponent` (registry name) would be needed to render resolved names.

Procest components that fetch via `objectStore.fetchCollection('<bareSchema>')` MUST `await initializeStores()` (src/store/store.js) first, else "Object type not registered" — a `type:dashboard`→`type:custom` conversion loses whatever used to register the types on direct navigation (fixed WorkflowBoard.vue this way).
