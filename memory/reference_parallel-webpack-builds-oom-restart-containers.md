---
name: parallel-webpack-builds-oom-restart-containers
description: "Concurrent fleet webpack builds at 8GB heap each exhaust WSL memory, restarting every container — postgres crashes and Docker Desktop bind-mounts come up partial"
metadata:
  node_type: memory
  type: reference
  originSessionId: 0636a502-1c54-4b60-a79a-4e1d23324e7e
  hub: dev-environment
  visibility: public
---

**Concurrent fleet builds can take down the shared dev instance.**

On 2026-07-12 I ran `NODE_OPTIONS=--max-old-space-size=8192 npm run build` on openbuild while another agent was building the same app (and pipelinq). Several webpack processes at 8 GB heap each blew the WSL 22 GB budget. Result:

1. **Every container restarted** (`nextcloud`, `conduction-postgres`, the fed/demo instances).
2. Postgres came back mid-recovery → `occ` threw *"the database system is starting up"* → app pages 500.
3. **Docker Desktop bind-mounts came up PARTIAL.** `custom_apps/openbuild` showed only `js/` — no `appinfo/`, no `lib/` — while the host dir was complete and pipelinq's mount was fine. NC therefore couldn't see the app at all: absent from `occ app:list` (though `oc_appconfig` still said `enabled=yes`), and the route 404'd.

**Recovery:** `bash .github/dev-up.sh` from `apps-extra/` (NOT `nextcloud-docker-dev/`, the script lives in the apps-extra `.github/`). It waits for all 39 mounts, chowns custom_apps, clears maintenance, runs `occ upgrade` only if needed, re-enables Conduction apps. Restored 39/39 mounts, no DB upgrade needed. See [[devenv-custom-apps-mount-desync-fix]].

**Also: a killed build leaves `js/` WIPED.** Webpack cleans the output dir first, so killing a build mid-flight (e.g. a background task timing out) leaves the app with only `*.LICENSE.txt` files and NO `main.js` → the served app is blank until a build completes. Don't kill a fleet build; let it finish.

**How to apply:** before a heavy fleet build, check `pgrep -fc 'webpack --config'` — if another agent is already building, wait rather than stacking. Don't raise `--max-old-space-size` past what's needed (pipelinq's esbuild minifier keeps peak RAM low; the 8 GB was cargo-culted). And expect that a shared-checkout app may have another session's uncommitted work in it — openbuild's nc-vue pin was overwritten under me mid-task.

See [[wsl-memory-budget-browser-pool]], [[wsl-docker-bindmount-postgres-crash]], [[no-deploy-to-shared-dev-instance]].
