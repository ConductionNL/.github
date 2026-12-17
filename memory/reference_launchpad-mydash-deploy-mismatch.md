---
name: launchpad-mydash-deploy-mismatch
description: "launchpad repo vs installed mydash copy — full deploy transform recipe (namespace OCA\\MyDash, table prefix mydash_, bundle rename + chunk-loader rewrite); partial transforms 500 the whole instance"
metadata:
  node_type: memory
  type: reference
  originSessionId: 9444d085-7f1a-4298-8cc1-89403557cc32
  hub: hub_blast-radius
  visibility: public
---

The `launchpad` repo (apps-extra/launchpad, bind-mounted at custom_apps/launchpad; info.xml id is `mydash`) is deployed as a SEPARATE transformed copy at `custom_apps/mydash`. Deploying repo files onto mydash verbatim breaks things — a PHP file with the repo namespace **500s the entire instance** (router loads every app's attribute routes, so one bad class kills even /login).

**Full deploy transform (reverse-engineered + proven 2026-06-12):**
1. PHP: `OCA\LaunchPad` → `OCA\MyDash` AND `launchpad_` → `mydash_` (table names `mydash_dashboards`/`mydash_widget_placements`, widget id `mydash_news`). Both replacements, or the file 500s / silently queries a nonexistent table (placements API returns 0 rows).
2. JS bundles: copy `js/launchpad-X.js` → `mydash/js/mydash-X.js` (rename all, incl. chunk files) and rewrite the ONE webpack chunk-loader string `"launchpad-"+t+".js?v="` → `"mydash-"`. CSS class names `launchpad-*` inside the bundle stay untouched. Deployed PageController loads `mydash-main`.
3. Browser cache: the `?v=` hash doesn't change on redeploy — force-reload (fetch with cache:'reload' + location.reload) or users keep the old bundle.
4. chown www-data after copying.

Apache shim still redirects `/apps/launchpad/*` → `/apps/mydash/*` (302) — but that serves HTML for img paths, so frontend asset URLs must use the real app id (`generateFilePath('mydash', ...)`, NOT 'launchpad' — no appswebroots entry → URL degrades to `/img/...`).

**Committed 2026-06-12 (dev 84b93ff1):** api.js baseUrl `/apps/mydash`, SidebarFooter logos via mydash, cloneToDashboard content-column fix (forked dashboards showed "No items available" — `content` carries nc-widget `{"widgetId":...}`), share-picker empty-query suggestions, modal tablist redesign. loadInitialState reads `mydash` first with `launchpad` fallback (committed earlier). Still UNCOMMITTED in working tree: WorkspaceApp toolbar removal, WidgetWrapper chromeless list, TileWidget icon sizing, widget renderer path patches.

LaunchPad dashboard data: dashboard row id 4 in oc_mydash_dashboards (name LaunchPad, active+default); copy id 34. Tiles + nc-widget placements in oc_mydash_widget_placements (tiles need tile_type='custom' for full-bleed; nc-widget content = {"widgetId":"<nc dashboard widget id>"}). OR register `mydash` (id 338) + schema `dashboard` (1196) so /api/manifest returns 200.

**2026-06-23 re-confirmed + two new traps (cost ~1h):**
- **JS lands at `mydash/js/mydash-main.js`, NOT `launchpad-main.js`.** Source already uses the `mydash` app-id everywhere (mydash-container, loadState('mydash'), mydash_ tables), so for a JS-only fix the transform is just the FILENAME rename — `docker cp js/launchpad-main.js …/mydash/js/mydash-main.js`. Deploying to `launchpad-main.js` is a no-op (PageController loads `mydash-main`). The local webpack build is NON-minified; the previously-served mydash-main.js was minified, but non-minified works fine.
- **Never `docker cp` the source `appinfo/info.xml` verbatim.** Source has `<namespace>LaunchPad</namespace>`; the deployed copy must be `<namespace>MyDash</namespace>` (matches the 301 OCA\MyDash lib files). Clobbering it makes NC register `OCA\LaunchPad\` → ReflectionException "Class …Controller does not exist" → instance 500 / "Page not found".
- **Bumping info.xml `<version>` on the bind-mount triggers `needsDbUpgrade`** → app (and instance) 503 until `occ upgrade` + `occ maintenance:mode --off`. A timed-out `occ upgrade`/`maintenance:repair` leaves stuck php procs that block re-runs ("upgrade already in process") — `kill -9` them first. For dev hot-reload, DON'T bump version: deploy the file + `opcache_reset()` + CDP `Network.clearBrowserCache` busts the immutable cache without an upgrade cycle.
- Repair-step / Command warnings ("OCA\LaunchPad\Repair\InitializeActions is unknown", "ExportCommand unknown") during upgrade come from the transform NOT rewriting the namespace inside info.xml's `<repair-steps>`/`<commands>`/`<settings>` class references — the PHP files + `<namespace>` tag get transformed but `<step>OCA\LaunchPad\Repair\…</step>`, `<command>OCA\LaunchPad\Command\…</command>`, `<admin>OCA\LaunchPad\Settings\…</admin>` stay `LaunchPad` → "unknown". **Fix: `OCA\LaunchPad\` → `OCA\MyDash\` everywhere in the deployed info.xml** (replace_all; ~23 refs). The transform tooling should do this. (2026-06-23 — fixed in container, errors gone.) Note petstore/other transformed demo apps have the SAME gap independently.

**COMPLETE transform recipe + reproducible script (2026-06-23)** — now committed as `launchpad/tools/deploy-to-mydash.sh` (recovers the env to HTTP 200 in one command; `--js-only` for fast bundle redeploys). The FULL delta (a partial transform 500s the instance):
1. PHP+xml: `OCA\LaunchPad`→`OCA\MyDash`.
2. PHP: `launchpad_`→`mydash_` (tables → oc_mydash_*).
3. PHP: `const APP_ID = 'launchpad'`→`'mydash'` — **critical**: routes register under appName=APP_ID; if it stays 'launchpad', NC's nav requests `mydash.page.index` against `launchpad.*`-registered routes → 500.
4. PHP: hardcoded route-name literals `'launchpad.<ctrl>.<method>'`→`'mydash.…'` (Notifier, OrphanedDataCleanupService hardcode them instead of using APP_ID — match `'launchpad\.[a-zA-Z.]*'` to avoid hitting log strings).
5. PHP: script handles `'launchpad-main'`/`'launchpad-admin'`→`'mydash-…'` (PageController/LaunchPadAdmin addScript; the JS files are renamed so the handle must match, else "Could not find resource …launchpad-main.js" 500). CSS handle stays `'launchpad'` (css/launchpad.css is NOT renamed). Do NOT touch `launchpad-legacy`/`launchpad-adopt` (logic/config markers).
6. info.xml: `<namespace>LaunchPad</namespace>`→`MyDash` + the OCA\LaunchPad refs in `<repair-steps>`/`<commands>`/`<settings>`.
7. JS: `js/launchpad-<n>.js`→`mydash-<n>.js` + chunk-loader `"launchpad-"+`→`"mydash-"+`.
8. occ app:enable mydash; occ upgrade; maintenance --off.

**tmpfs gotcha**: `custom_apps` is a tmpfs mount (each real app individually bind-mounted from host; mydash is a generated dir IN the tmpfs → **lost on every container recreate**). `docker cp` INTO the tmpfs **silently no-ops** — ship a tarball to the container's `/tmp` (normal overlay) and extract in-container. Durable fix would be a host bind-mount for mydash in docker-compose.

**mydash is NOT OpenRegister-based** (2026-06-23 audit). It is a full DB-backed dashboard engine: ~285 lib PHP files, own tables `oc_mydash_*` (dashboards, widget_placements, versions, views, shares, locks, reactions, roles, role_feature_perms, role_layout_defaults, tiles, metadata, feeds, admin_settings). Live data present (dashboards id 4/34, 42 placements, 34 versions). lib/ is overwhelmingly USED — do NOT mass-delete "because OR-based"; that premise is wrong. OR is consumed only at runtime by the analytics widgets ([[launchpad-openbuild-widget-parity]]), not for dashboard storage ([[mydash-no-or-dependency]]).

Related: [[launchpad-app-id]] · [[nc-immutable-cache-bust]] · [[nc34-inplace-upgrade-8080-2026-06-16]]
