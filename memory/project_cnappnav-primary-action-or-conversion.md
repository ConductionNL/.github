---
name: cnappnav-primary-action-or-conversion
description: CnAppNav primary-action slot + openregister nav-only manifest conversion — cross-repo PR chain pending nc-vue publish
metadata:
  node_type: memory
  type: project
  originSessionId: ea327ab0-953f-4d1b-8fee-7f20fa02a6b5
  hub: hub_programmes
  visibility: public
---

2026-05-26: Manifest-driven-nav rollout reached the two hand-built apps.

**opencatalogi** (PR #686, MERGED): was already manifest-driven (CnPageRenderer); just added the three footer items + roadmap page + bumped nc-vue to beta.101. Admin-merged (its `development` quality gates are pre-existing red, unrelated to a manifest/lockfile change).

**nextcloud-vue #444** (→ `beta`, awaiting review): adds `#primary-action` slot + `nav.primaryAction` manifest field to `CnAppNav`, rendered as `NcAppNavigationNew` in NcAppNavigation's default slot (above `#list`). Slot wins over manifest field; nothing renders when neither present. Schema v1+v2 `nav.primaryAction` added (nav block is `additionalProperties:false`). 47/47 CnAppNav tests, check:docs green. Also carries two gate-required pre-existing drift fixes: regenerated CnAppRoot partial (stale supportDialog prop) + lockfile's missing @nextcloud/event-bus.

**openregister #1919** (DRAFT, blocked on #444): genuine hand-built shell — converted `MainMenu.vue` (raw NcAppNavigation) to manifest-driven `CnAppNav` fed by new `src/manifest.json` (main: Chat/Registers/Schemas/Templates/Tables/Files/Agents; footer: Documentation→openregister.conduction.nl + Features&roadmap; settings foldout: 12 admin items). Org-switcher preserved via `#primary-action` slot (live store label). `router/index.js` got `name` on every route (CnAppNav navigates by named route). `main.js` registers ~20 nav MDI icons by name. `nav.includePersonalSettings:false` (no CnAppRoot, no per-user settings dialog).

**ALL MERGED** (2026-05-26): opencatalogi #686, nc-vue #444 (published beta.103), openregister #1919 (manifest-driven nav, incl. validate-manifest ajv fix + pre-existing lint cleanup in DashboardIndex/ObjectDetails), docudesk #260 (Phase-2 nav, refreshed beta.101→beta.103). All admin-merged; production apps' pre-existing red gates (phpcs/composer/stylelint, dev's Code Quality already red) inherited, not introduced by the manifest+dep changes.

**Lockfile surgical-bump recipe (when full regen pulls unwanted transitives or hits EOVERRIDE/ERESOLVE):** reset lockfile to `origin/development` (known npm-ci-clean), then Edit-tool replace the nc-vue `version`+`resolved`+`integrity` in BOTH the `packages` entry AND the legacy `dependencies` mirror (lockfileVersion 2 has both), plus the root `packages[""].dependencies` spec. Safe only if `npm view nc-vue@<old> dependencies` == `@<new>` (verify identical first). Local `npm ci --dry-run` ERESOLVE on docudesk is pre-existing (dev's lockfile ERESOLVEs too in npm 11 w/o --legacy-peer-deps); CI is the arbiter.

**Verification gotchas (local OR build via useLocalLib):**
- OR webpack `localLib = ../nextcloud-vue/src`; a worktree at `/tmp/nextcloud-vue` is auto-picked-up by `/tmp/or-nav`'s build (clean isolation, no touching occupied submodule checkouts).
- nc-vue `src/index.js` imports `validateManifestV2.compiled.js` — a build artifact. Run `npm run build:validators` in the nc-vue worktree first or OR's webpack errors "doesn't exist".
- `npm install --legacy-peer-deps` does NOT install peerDeps → webpack + @nextcloud/webpack-vue-config's peers (node-polyfill-webpack-plugin, vue-loader, etc.) missing. Install them `--no-save` (exclude `vue`/`vue-template-compiler` — they conflict with OR's override).
- Stale `openregister-integration-global.js` in the dev container throws `useNcFormBox undefined` — NOT a webpack entry on development, orthogonal to nav work, absent in clean builds.
- Deep-link hard-loads (typing `/features-roadmap`) 404 server-side (SPA history-mode, no catch-all) — pre-existing; client-side nav clicks work.

See [[manifest-tier4-fleet-rollout]] and [[vue-logic-in-ncvue]].
