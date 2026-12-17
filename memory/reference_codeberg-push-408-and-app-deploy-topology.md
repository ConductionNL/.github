---
name: codeberg-push-408-and-app-deploy-topology
description: "Codeberg git-push fails with HTTP 408 from the WSL/dev env — push over SSH instead; plus which apps are bind-mounted vs deploy-copies, and the nc-vue useLocalLib=false trap"
metadata:
  node_type: memory
  type: reference
  originSessionId: cac89e9f-23e1-435c-9c7e-4008f9279b30
  hub: dev-environment
  visibility: public
---

**Codeberg `git push` → HTTP 408 from this WSL/Docker env (2026-07-02).** The git-receive-pack **POST (pack upload) stalls ~30s then 408**, while `git` GET (info/refs), an empty POST, and the API all return 200 fast. Not throttling (no rate-limit headers), not size (a 1-file commit fails), not proxy; `http.version=HTTP/1.1` + `http.postBuffer=500MB` don't help. It's a network/MTU black hole for streamed POST bodies on the WSL NAT. **Fix: push over SSH** — SSH egress to codeberg reaches the server (`ssh -T git@codeberg.org` authenticates once the key is registered). The PAT `~/.codeberg-token` (user `rubenvdlinde`) is **non-admin and lacks `write:user`**, so it can't add an SSH key via API — the user adds `~/.ssh/id_ed25519.pub` at codeberg.org/user/settings/keys, then `git -C <repo> push git@codeberg.org:Conduction/<repo>.git <branch>:<branch>` works. The PAT **can** open PRs + merge to `development` via the Forgejo API (`POST /api/v1/repos/Conduction/<repo>/pulls` then `.../pulls/<n>/merge {"Do":"merge"}`) — but PR creation is anti-spam-limited to **2 same-title PRs/hour**, so give each PR a unique title. Dirty-tree-safe commit staging: seed a temp index from `origin/development` (`GIT_INDEX_FILE=$(mktemp); git read-tree origin/development; git add -- <my paths>; git write-tree | git commit-tree -p origin/development`), then `git branch -f` — never touches the working tree or switches branches (essential; trees here are massively dirty + some are worktrees). See [[codeberg-embedded-token-rot]], [[codeberg-ip-abuse-governor]], [[codeberg-migration]].

**App deploy topology (varies per app — check before assuming edits are live):**
- **pipelinq** IS bind-mounted (`.github/docker-compose.yml`: `../pipelinq:/var/www/html/custom_apps/pipelinq`) → repo == served copy; a `npm run build` in the repo goes live (cache-bust: bump version or CDP clear).
- **shillinq** is NOT bind-mounted — the container serves `apps-extra/openregister/custom_apps/shillinq` (a **deploy copy**, no .git), while the **repo** is `apps-extra/shillinq` (has .git, source of truth). Editing the repo does nothing until deployed. BUT shillinq's `package.json` has a **`postbuild` that auto-copies `js/` to `../openregister/custom_apps/shillinq/js/`** — so `npm run build` in the repo deploys it live, no OpenBuild needed. (Its manifest is bundled via `import bundledManifest` + `require.context('./manifest.d/')`, so edits need a build regardless.)
- Two `<app>` dirs can coexist: the repo under `apps-extra/<app>` and a served copy under `apps-extra/openregister/custom_apps/<app>`. Confirm the served path with a marker file before editing "live". See [[app-served-paths]].

**nc-vue `useLocalLib=false` trap.** pipelinq/shillinq webpack has `const useLocalLib = false // build against node_modules beta.138`, so the alias to `../nextcloud-vue/src` is OFF — apps build against the **published `@conduction/nextcloud-vue@1.0.0-beta.138`**, NOT local nc-vue src. Editing nc-vue/src + rebuilding an app does **nothing**; the fix only lands after a new nc-vue beta is published and the app bumps its pin. (nc-vue chunk `pipelinq-shared-nc-vue.js` won't change on an app rebuild — check its mtime.)

**Recurring NC maintenance/503:** a **reversed app version** (installed_version ahead of on-disk info.xml, e.g. launchpad installed=unstable.11 vs code=unstable.9) trips NC's upgrade check → auto-spawns `occ upgrade` → register-import livelock → stuck maintenance mode + 503 everywhere. Fix: align the marker in `oc_appconfig` (`UPDATE ... SET configvalue=<code version> WHERE appid=... AND configkey='installed_version'`) + `occ maintenance:mode --off`. See [[openregister-disable-cascade-500]].
