---
name: app-served-paths
description: "Apps in this dev env have two different served-path patterns depending on docker-compose mount order. Rebuilding the wrong path is silent and the fix never appears in the container — always verify with `docker exec nextcloud find /var/www/html/custom_apps -name \"<app>-main.js\"` first."
metadata:
  node_type: memory
  type: reference
  originSessionId: 72b50101-ddbe-4615-8d14-a7cac62a147b
  hub: dev-environment
  visibility: public
---

Two layouts coexist for Nextcloud app served-paths in this dev env:

**1. Top-level mounts** (explicit bind in `.github/docker-compose.yml`):
- `softwarecatalog`, `procest`, `pipelinq`, `zaakafhandelapp` → host `apps-extra/<app>/` directly maps to `/var/www/html/custom_apps/<app>/`
- Rebuild path: `apps-extra/<app>/`

**2. Catch-all mount** (apps without an explicit bind):
- `decidesk`, `scholiq`, `shillinq`, `openbuilt` → served from `apps-extra/openregister/custom_apps/...` via the trailing `- ../openregister/custom_apps:/var/www/html/custom_apps` mount
- **Sub-cases**:
  - top-level inside: `apps-extra/openregister/custom_apps/scholiq/` → `/var/www/html/custom_apps/scholiq/`
  - nested inside another app: `apps-extra/openregister/custom_apps/openbuilt/<sub>/` → `/var/www/html/custom_apps/openbuilt/<sub>/` (shillinq, openbuilt itself uses `openbuilt/openbuilt/`)

**How to find the actually-served path:**
```bash
docker exec nextcloud find /var/www/html/custom_apps -maxdepth 4 \
  -name "<app>-main.js" -not -path "*node_modules*" 2>/dev/null
```
Then translate container → host: `s|/var/www/html/custom_apps|apps-extra/openregister/custom_apps|`. If that host file exists it's catch-all; otherwise it's an explicit bind to `apps-extra/<app>/`.

**Contamination gotcha:**
`apps-extra/openregister/custom_apps/decidesk/` is *not* a real decidesk checkout — its `git remote -v` points to `openregister.git` (it's a misplaced openregister submodule), but it has stale `js/decidesk-main.js` build artifacts that the container serves anyway. The real decidesk source is at `apps-extra/openregister/custom_apps/openbuilt/decidesk/` (origin = `decidesk.git`).
When fixing decidesk, build in the nested checkout, then **copy `js/*-main.js` into the contaminated top-level path** so the container picks it up. Long-term cleanup of the misplaced files is separate.

**Webpack `useLocalLib` alias gotcha:**
Consumer apps' `webpack.config.js` typically has:
```js
const localLib = path.resolve(__dirname, '../nextcloud-vue/src')
const useLocalLib = fs.existsSync(localLib)
```
If a sibling `nextcloud-vue/` exists relative to the consumer dir, webpack **silently bypasses `node_modules/@conduction/nextcloud-vue`** and bundles from `../nextcloud-vue/src` instead. This means copying a fresh `dist/` into `node_modules` has no effect — you have to update the sibling `nextcloud-vue/src/` (rsync from the canonical `apps-extra/nextcloud-vue/src/`) before rebuilding.

Sibling resolution per app:
- `apps-extra/<app>/` → sibling = `apps-extra/nextcloud-vue/src/` (canonical, always fresh)
- `apps-extra/openregister/custom_apps/openbuilt/<sub>/` → sibling = `apps-extra/openregister/custom_apps/openbuilt/nextcloud-vue/src/` (separate stale checkout — needs explicit sync)

**Browser asset-cache gotcha:**
NC stamps bundle URLs with `?v=<app-cache-hash>` from `info.xml <version>`. After rebuilding, the hash doesn't change so the browser uses cached JS. To force a re-stamp: `occ app:disable <app> && occ app:enable <app>` + `apache2ctl graceful`. Or bump the version in `appinfo/info.xml`.

**Permission gotcha:**
Many of these dirs end up owned by `www-data` (the container's apache user touches them on requests). Webpack's CleanPlugin can't `unlink` the old build outputs, so the rebuild silently emits a corrupt or stale bundle. Always:
```bash
docker exec -u root nextcloud chown -R 1000:1000 \
  /var/www/html/custom_apps/<app>/js \
  /var/www/html/custom_apps/<app>/node_modules
```
before rebuilding.
