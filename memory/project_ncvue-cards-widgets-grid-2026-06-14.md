---
name: ncvue-cards-widgets-grid-2026-06-14
description: nextcloud-vue Cards-vs-Widgets families + default-page rework + unified responsive grid — DELIVERED to development; racing-reset survival recipe
metadata:
  node_type: memory
  type: project
  originSessionId: 6630ccb1-c3ed-4d79-b916-a5593c105140
  hub: hub_programmes
  visibility: public
---

2026-06-14 — Big nextcloud-vue UI change, **MERGED to origin/development** (codeberg, commit `35728b53`).

**What shipped:**
- **Cards vs Widgets two-family model**: Widgets render on `CnWidgetWrapper` chrome (shared Actions menu: Refresh/Documentation/Request-a-feature) — data, related, object-table, card-grid, form-renderer, map-viewer, integration. Cards stay on `CnDetailCard` (no menu) — KPI/stats/tiles/info, **object metadata**. Doc: `docs/architecture/cards-and-widgets.md`.
- **Default detail page**: auto-body = Data widget + new **`CnRelatedObjectsWidget`** (related objects via uses/used/contracts + files + leaf entry-points; deep-links sidebar tab via new `CnObjectSidebar.requestedTab`). Metadata dropped from page → **`CnObjectMetadataModal`** opened from Data widget's "Metadata" action item.
- **Knowledge sidebar dedupe**: collectives `Knowledge`→`Collectives`, xwiki `Articles`→`Knowledge`. (pipelinq manifest has its own custom "Knowledge base" xwiki tab — app-level, untouched.)
- **Unified responsive grid engine** (this-turn add): `src/utils/grid.js` (`cnGridCellStyle` emits CSS vars) + `src/css/grid.css` (`.cn-grid`/`.cn-grid__item`, **12→6→1** collapse). Consumed by `CnWidgetGrid` (v2 manifest slots) AND `CnDetailPage` (grid mode + auto-body), replacing the duplicate fixed-position CSS grids (old `CnWidgetGrid` was fixed-12-col 4px-gap no-collapse = "just positions"). `CnDashboardGrid` (GridStack) left as-is.

**⚠️ RACING-RESET INCIDENT + recovery recipe** (the documented orchestration hazard, hit live mid-task):
- External orchestration ran `git reset --hard` / `git checkout development` + merges on the repo **mid-session**, twice wiping ~3h of *uncommitted* work and hijacking the working tree/branch. `origin/development` also moved under me (2e2becae→3879bead→b74fc635→35728b53) as it pushed.
- **Recovery that worked**: the orchestration **commits uncommitted WIP to a `wip-capture-<date>` branch BEFORE resetting** → recoverable via `git reflog` / `git fsck --unreachable` (found commit `b21fac23` "snapshot uncommitted feature WIP"). `git checkout <wip-commit> -- .` restored everything.
- **Survival protocol**: commit to a local feature branch + **immutable tag** immediately (`default-page-cards-widgets-wip-2026-06-14`), and **push branch+tag to Codeberg ASAP** — remote refs survive local resets. Backup branches left on Codeberg: `feat/default-page-grid-recovered`, `deliver/cards-widgets-grid-2026-06-14`, `grid-engine-only` (can be deleted later).
- **The orchestration ALSO integrated my WIP itself** via its own PR #10 ("relocate request-feature + related-objects/metadata widgets + docs refresh") → development already had the cards/widgets work; I only needed to add the **grid engine** on top. Lesson: before re-delivering after a reset, **check what the orchestration already merged** (`git cat-file -e origin/development:<file>`) and deliver only the delta.
- Delivery mechanics on a moving branch: branch off CURRENT `origin/development`, apply only the delta diff (`git diff <base> <mine> -- src tests | git apply --3way`), then **fast-forward push** `branch:development`. The `~/.claude` **fleet-force-push guard blocks `git reset --hard origin/<shared>`** (use new branch off origin instead).

**Gotchas:**
- Worktree at /tmp lacks the gitignored build artifact `src/utils/validateManifestV2.compiled.js` → ALL manifest/schema/index-page/AppRoot tests cascade-fail with "Cannot find module ...compiled.js". Copy it from the main checkout before running jest in a worktree. Symlink `node_modules` + `docusaurus/node_modules` from the main repo too (but the racing orchestration `npm install` churns them → transient `jest-environment-jsdom not found` / vue-docgen load failures).
- Pre-existing failing suites on development (NOT mine, verified): CnAppRoot (getCapabilities guard), CnCellRenderer, CnChatPage, CnContextMenu, CnFilesTabOpenFile, CnFormDialog(+TenantAutofill), CnMapWidget, createCrudStore, safeMarkdownDompurifyConfig. Dev has FIXED the request-feature suites that failed on consolidated.
- lib uses **Jest** (`npm test`), not vitest. Docs gates: `check:docs` (props/slots mentioned in co-located `src/components/CnX/CnX.md` AND `docs/components/`), `check:jsdoc` (baselines), `check:integration-parity`. Regen partials: `cd docusaurus && npm run prebuild:docs`.

**BETA CUT 2026-06-14**: merged development→beta (commit `aaecaf74`, pushed origin/beta) → triggers `.forgejo/workflows/release-npm.yml` (push:[main,beta] → reusable `Conduction/.github/.forgejo/workflows/release-npm.yml@main`, semantic-release prerelease). Published betas had already advanced to **beta.113** (orchestration cut betas from beta's pre-existing 11 commits — support-dialog/a11y/CnFormDialog/manifest-shell fixes); my push is the FIRST beta with cards/widgets+grid → next is ~beta.114. Merge conflicts resolved: CnWidgetGrid (kept BOTH beta's `dataSource` forwarding AND dev's `title`/`documentationUrl` chrome-prop forwarding), CnWidgetGrid.spec (kept dataSource tests + dropped obsolete gridCellStyle test for the new cell-vars test), build-headers.md (took dev). KEPT beta's corrected `.releaserc.json` (no `--provenance`/github) — dev's releaserc still has the OLD config, so always keep beta's on merge. Backup branch on Codeberg: `beta-release-2026-06-14`. **Monitor: Codeberg Actions WEB UI (queued runs invisible to API; ~18min/run + long queue); DON'T push to beta again until done.** `.releaserc.json` branches=[main, beta-prerelease]; release-npm.yml also on workflow_dispatch.

NOT YET: confirm beta.114 published (`npm view @conduction/nextcloud-vue dist-tags`); apps bump to consume; `nextcloud-vue.conduction.nl` docs rebuild. Related: [[union-merge-no-regression]], [[env-churn-decidesk-corruption-2026-06-13]].
