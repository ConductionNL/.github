---
name: isolated-nc-container-live-verify-recipe
description: Live-verify an app on a throwaway nextcloud:34 container instead of the shared 8080 instance — full recipe incl. custom_apps wiring
metadata:
  node_type: memory
  type: reference
  originSessionId: 2ea3af86-c541-4be0-b92f-4cd9176f521b
  modified: 2026-07-25T07:17:02.457Z
  hub: dev-environment
  visibility: public
---

When [[no-deploy-to-shared-dev-instance]] blocks deploying to 8080 (and
on 8080 many apps are bind-mounted from *other* checkouts — `app_versions` maps to
`openregister/custom_apps/app_versions`, an unrelated older tree), spin a
disposable instance instead. This is what finally caught a crash 485 green unit
tests missed ([[nc-l10n-placeholder-params-and-fake-drift]]).

```bash
docker run -d --name av-live -e SQLITE_DATABASE=nc.db \
  -e NEXTCLOUD_ADMIN_USER=admin -e NEXTCLOUD_ADMIN_PASSWORD=adminadmin123 \
  -e NEXTCLOUD_TRUSTED_DOMAINS=localhost nextcloud:34.0.0-apache
# wait (install takes ~1 min):
until docker exec av-live php occ status 2>/dev/null | grep -q 'installed: true'; do sleep 5; done

# build a PRODUCTION tree in a worktree, then copy it in
composer install --no-dev  # via `docker run --rm -v $PWD:/app -w /app composer:2`
npm run build
docker cp <worktree>/. av-live:/var/www/html/custom_apps/<app_id>
docker exec av-live rm -rf /var/www/html/custom_apps/<app_id>/{node_modules,.git}
docker exec av-live chown -R www-data:www-data /var/www/html/custom_apps/<app_id>
docker exec av-live php occ config:system:set apps_paths 1 path --value=/var/www/html/custom_apps
docker exec av-live php occ config:system:set apps_paths 1 url --value=/custom_apps
docker exec av-live php occ config:system:set apps_paths 1 writable --value=true --type=boolean
docker exec -u www-data av-live php occ app:enable <app_id>   # ⚠️ -u www-data or occ refuses
```

🔥 **OpenRegister needs Postgres/MySQL — NOT SQLite.** On SQLite the app *enables* but every magic-table create fails with `no such table: information_schema.columns`, so no objects can exist. For OR, run the disposable container `--network conduction-network` against **`conduction-postgres`** with a FRESH isolated DB (non-destructive to the shared `nextcloud` DB): `docker exec conduction-postgres psql -U oc_admin -d postgres -c "CREATE DATABASE nc_verify OWNER oc_admin;"` then `docker run ... -e POSTGRES_HOST=conduction-postgres -e POSTGRES_DB=nc_verify -e POSTGRES_USER=oc_admin -e POSTGRES_PASSWORD=<oc_admin pw> ...`. 🔑 The oc_admin **TCP** password is NOT `oc_admin` — read it from the running instance: `docker exec nextcloud php occ config:system:get dbpassword`. Drop the DB + `docker rm -f` after. Map a host port (`-p 8099:80`) for a browser render.

🔑 **Live-verify a store-driven render (no route param) by injecting through Pinia.** When the surface renders off store state (e.g. OR SearchIndex dispatches on `viewsStore.activeView.presentation.viewType`, not a URL), drive it from `browser_evaluate`: walk the Vue-2 tree (`node.__vue__.$root`, recurse `$children`) to the component that owns the computed, grab its store from `vm.$data.<store>`, `fetch()` the entity, and call the store action — `vs.setActiveView(body.view || body)`, then `await vm.$nextTick()`. ⚠️ OR single-GET wraps the entity: `/api/views/{id}` returns `{view:{…presentation…}}` (the LIST endpoint returns it flat) — unwrap `.view` or `presentation` reads undefined and the dispatch silently falls back to the default. Reaching `pinia._s.get('<id>')` also works but must be the SAME pinia the component reads. Proved CnObjectKanban/CnObjectCalendar (beta.220) render with zero component console errors — the "published dist crashes at runtime" hazard, checked by RUNNING not grepping.

Then verify for real: `occ list | grep <app>`, run each new command and check
**exit codes** (`cmd >/dev/null 2>&1; echo $?`), inspect migration output via
`PDO("sqlite:/var/www/html/data/nc.db.db")` — note the doubled `.db` suffix when
`SQLITE_DATABASE=nc.db` — `occ background-job:list | grep <Namespace>`, and hit
OCS endpoints with curl from inside the container (`OCS-APIRequest: true`).

🔑 Iterate fast: `docker cp <worktree>/lib av-live:/var/www/html/custom_apps/<app>/`
re-copies just the code (chown again after).
⚠️ No outbound App Store/forge access in the sandbox — appstore fetches fail and
advisory endpoints hang. Verify error handling, not happy-path downloads.

Bonus check this exposes: the stack traces show which copy of a shared library is
loaded — seeing `/var/www/html/3rdparty/symfony/console` proved the app was using
**core's** Symfony rather than a bundled duplicate
([[ocp-stubs-autoloaded-brick-the-instance]] hazard class; NC 34 ships
symfony/console v6.4.32, so app commands must declare it `require-dev` only).
