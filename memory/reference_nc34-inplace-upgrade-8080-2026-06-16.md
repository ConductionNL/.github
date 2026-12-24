---
name: nc34-inplace-upgrade-8080-2026-06-16
description: How the main :8080 dev env was upgraded in-place NC32→33→34 + the OCP-stub-shadowing gotcha and its symlink fix
metadata:
  node_type: memory
  type: reference
  originSessionId: fa0463a9-b28c-46b2-be0f-0e58d1b67ae3
  hub: dev-environment
  visibility: public
---

In-place upgraded the main :8080 dev env from NC32.0.5→34.0.0 on 2026-06-16 (whole fleet bind-mounted, seeded data kept).

**Env wiring:** :8080 `nextcloud` container is managed by `openregister/docker-compose.yml` (compose project "openregister"), NOT `.github/docker-compose.yml`. Image was `nextcloud:fed32` (stock NC32 retag), `image:` line ~599. DB = `openregister-postgres` container (network alias `openregister-db-restored`, db `nextcloud`, owner `nextcloud`, user `oc_admin` also works). PHP 8.4.22.

**Upgrade method:** NC can't skip majors → hop 32→33→34. Per hop: edit `image:` in openregister/docker-compose.yml to `nextcloud:33-apache` then `nextcloud:34.0.0-apache`, `docker compose -f openregister/docker-compose.yml up -d --no-deps nextcloud` (entrypoint rsyncs core into the `nextcloud:` volume), then `occ upgrade`. Snapshot first: `pg_dump -Fc` + config.php (apps are bind-mounted so safe). Left compose pinned at 34.0.0-apache + restart:always so it persists.

**BIG GOTCHA — stale OCP stub shadowing (breaks NC33/34 at RUNTIME, not just upgrade):** 18+ fleet apps bundle an outdated `vendor/nextcloud/ocp` dev stub. Each app's `vendor/autoload.php` prepend-registers its ClassLoader → shadows core `OCP\*` with the stale stub. NC32 core never referenced newer OCP symbols so it was latent; NC33+ `AppManager`/core does (`OCP\Settings\IManager::SETTINGS_DELEGATION`, then `OCP\BackgroundJob\IJobList::add` signature, then `OCP\Template`). Symptom during `occ upgrade`: `Undefined constant ...SETTINGS_DELEGATION` at AppManager.php loadApp('settings'); core's own IManager HAS it → proves a stub is winning. **DON'T fix by copying core lib/public over the stubs** — core `OCP/Template.php` does a relative `require_once __DIR__.'/../private/Template/functions.php'` that only resolves from the real `lib/public` location; copied into the vendor path it fatals (`Failed to open stream`) → that was the mydash authenticated-500. **CORRECT FIX:** symlink each `vendor/nextcloud/ocp/OCP` → `/var/www/html/lib/public` (PHP resolves `__DIR__` to realpath so relative includes work, and all symbols are current). One-liner inside container: `find /var/www/html/custom_apps -path "*/openregister/custom_apps" -prune -o \( -type d -o -type l \) -path "*nextcloud/ocp/OCP" -print | while read d; do rm -rf "$d"; ln -s /var/www/html/lib/public "$d"; done` (prune the openregister/custom_apps self-loop). Persists via bind mounts. CAVEAT: an app `composer install` restores the stale stub → reintroduces the bug; real fix = each app bumps nextcloud/ocp to NC34 line.

**Other NC34 fixes:** nldesign `lib/AppInfo/Application.php:107` `$serverContainer->getConfig()` → `->get(\OCP\IConfig::class)` (OC\Server::getConfig removed in NC34, see [[nc34-fleet-compat-sweep-2026-06-16]]). opencatalogi info.xml max-version 33→34.

**Pre-existing drift surfaced (NOT NC34):** openregister checkout was on branch `feature/web-push-toggle-layout`, behind the AppHost deep-link engine the fleet expects → `Could not boot openregister: ...AppHost\Listener\GenericDeepLinkRegistrationListener not found` (pipelinq registerAppHost references it) + openconnector `openregister/api/graphql` 400s. Non-fatal (apps render). Fix = update OR checkout to development.

**launchpad/mydash duplicate app-id:** `custom_apps/launchpad` (raw repo, namespace OCA\LaunchPad) AND `custom_apps/mydash` (OCA\MyDash, deployed) BOTH declare `<id>mydash</id>`. `occ app:enable launchpad` fails "appinfo cannot be read"; NC resolves app id mydash → custom_apps/mydash. Real dashboard app = mydash (enabled). See [[launchpad-mydash-deploy-mismatch]].

Backup of pre-upgrade DB+config: `~/nc34-upgrade-backup-2026-06-16/` (nc-pre34.dump 39M + config.php.bak).
