---
name: ncvue-dependency-install-actions-2026-07-10
description: "nc-vue hard/soft dependency model + in-place install/enable — MERGED to beta (#144); NC34 app-enable API gotchas; follow-up"
metadata:
  node_type: memory
  type: project
  originSessionId: e7d30e63-7b0b-4ab7-986c-5c84291216e7
  hub: hub_programmes
  visibility: public
---

# nc-vue dependency install actions (2026-07-10)

✅ **MERGED**: nextcloud-vue PR #144 → beta (b66c82a3). OpenSpec change `dependency-hardsoft-install-actions` archived (`openspec/changes/archive/2026-07-10-.../`, spec `openspec/specs/dependency-install-actions/`, REQ-DIA-1..7). Full opsx cycle: ff → apply → verify (code + 3 live Playwright rounds on NC34) → archive → merge. Worktree `~/ncvue-worktrees/dependency-install`.

**What shipped**
- `useAppInstaller` composable: one-click install+enable of a missing dep via NC's own store endpoint.
- Admin-aware buttons on `CnDependencyMissing` + `CnAppRoot` or-missing guard; non-admins get "ask your administrator" copy. Reload on success; inline error + store-link fallback.
- Manifest `dependencies` entries may be `{id, required, name}`; `required:false` = SOFT → shell loads, dismissible NcNoteCard (localStorage `cn-soft-dep-dismissed:{appId}:{depId}`). Strings stay HARD/blocking. Schemas v1 1.8.0 / v2 2.18.0.
- Fixed raw `app-availability.*` keys (English defaults).

**NC34 app-enable API gotchas (evergreen)**
- NC34 REMOVED `POST /settings/apps/enable` (405). Store moved to bundled `appstore` app: `POST /ocs/v2.php/apps/appstore/api/v1/apps/enable` with SINGULAR `{appId, groups, force}`.
- That endpoint is `#[PasswordConfirmationRequired(strict: true)]`: session `confirmPassword()` NEVER satisfies it — it demands per-request `Authorization: Basic base64(login:password)`. Canonical client fix = `addPasswordConfirmationInterceptors(axios)` + request config `{confirmPassword: PwdConfirmationMode.Strict}` from `@nextcloud/password-confirmation@5` (exactly what NC34's own store UI does; works on Vue 2.7).
- useAppInstaller: OCS-first, legacy fallback ONLY on 404/405 (≤NC33); 403/500 never fall back. OCS error msg at `data.ocs.meta.message`.
- Upstream wart: strict dialog shows "Wrong password" when the wrapped request 500s (package bug, cosmetic).
- Local NC34 instance's appstore catalog can be stale → `AppNotFoundException` on download despite catalog listing; clear appvalue `settings/appstore-fetcher-lastFailure`, warm the store UI first.

**Adoption / consumers**
- Consumers webpack-aliasing `@nextcloud/dialogs` <6 fail to build (`spawnDialog` missing) — bump to ^6 (nc-vue ships 6.4.2).
- Apps get correct Install-vs-Enable labels only with the pipelinq-style `dependency_statuses` initial-state; no-signal fallback now shows "Install and enable".
- ⚠️ nc-vue npm publish CI still broken (E401, [[ncvue-semrel-publish-and-manual-fallback]]) — apps can't consume #144 until a beta is published (manual fallback documented there).

**Also in #144**: fixed 6 pre-existing beta test failures (CnEditSettingsModal default; CnEditDataModal cache isolation; user-picker — see below).

**Loose ends ALL CLOSED (same day)**
- ✅ **Published `@conduction/nextcloud-vue@1.0.0-beta.169`** (manual publish per [[ncvue-semrel-publish-and-manual-fallback]]; Codeberg runner never picked up the merge — beta.168 predates #144 and was published from #141's commit 8027b283). Git tag v1.0.0-beta.169 at 352ab4e6.
- ✅ **PR #148 merged**: rollup now BUNDLES `@nextcloud/password-confirmation` + `@nextcloud/dialogs` into dist (external→function). All 17 fleet apps force-aliasing dialogs <6 keep building unchanged — no fleet dialogs migration needed. Consumer-build proven vs a dialogs-3.2.0 app. ⚠️ local-dev `useLocalLib` source-alias builds bypass dist → still need dialogs ^6 in the app or useLocalLib=false.
- ✅ **PR #147 merged, issue #145 closed**: CnFormDialog user-picker collapsed onto the select-branch impl (−110 LOC), widget value stays `'user'`.
- ✅ Upstream bug filed: nextcloud-libraries/nextcloud-password-confirmation#1458 (strict dialog says "Wrong password" on any wrapped-request failure, e.g. 500).
- ✅ PR #149: refreshed stale CnMenuTreeNode _generated partial (#141 pushed without regen).

**⚠️ RACING-MERGE LESSON**: beta advanced (#141, 8027b283) between branching #144 and API-merging it. The merge was textually clean but semantically inconsistent (two user-picker impls + a test asserting a widget value that no longer resolved) → 1 failing test existed ONLY on the merge result, which nobody had run. Codeberg has NO PR-gating CI on this repo — after any API merge, run the full suite on the ACTUAL merged tip before publishing (that gate caught it here; fixed by #147).
