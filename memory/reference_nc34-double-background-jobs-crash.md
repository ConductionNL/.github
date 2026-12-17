---
name: nc34-double-background-jobs-crash
description: "NC34 occ upgrade crashes if an app's info.xml has two <background-jobs> blocks; also recreate can drop individual app mounts"
metadata:
  node_type: memory
  type: reference
  originSessionId: a213238a-e723-4325-ade6-9f5c5c737264
  hub: ops-incidents
  visibility: public
---

Two separate `<background-jobs>` elements in one `appinfo/info.xml` crash NC34 `occ upgrade` (and app-enable) with `TypeError: JobList::add(): Argument #1 must be IJob|string, array given` at `AppManager::upgradeApp`. Root cause: `InfoParser::xmlToArray` treats sibling same-name root elements as an indexed list, so `background-jobs` becomes `[0=>['job'=>[...]], 1=>['job'=>[...]]]`; the normalizer at InfoParser.php:156 only flattens `['background-jobs']['job']`, so the nested array survives and `foreach` passes an array to `JobList::add()`. This aborts the WHOLE upgrade → instance stuck 503 `needsDbUpgrade=true`. **Fix:** merge into ONE `<background-jobs>` block (a `<repair-steps>` block between two job blocks is the usual cause of the split). Recovery when it blocks the instance: `occ app:disable <app>` → `occ maintenance:mode --off` → `occ upgrade`, then fix info.xml and re-enable.

Observed 2026-07-01 on shillinq. Canonical repo `apps-extra/shillinq` (0.9.9) was already fixed (single block); the running container executed the OLD `openregister/custom_apps/shillinq` (0.7.5) copy — see caveat below. RESOLVED same day: rsynced canonical 0.9.9 (excl .git/node_modules/.claude) into `openregister/custom_apps/shillinq` + `occ upgrade` → served copy now **0.9.9**, app loads 200, 20 jobs registered. NOTE: shillinq is NOT in `.github/docker-compose.yml`'s individual bind-mount list (15 other apps are), so it is served ONLY from the catch-all `openregister/custom_apps` — that's why it drifted. Future shillinq updates must redeploy into that catch-all path (or add `../shillinq:/var/www/html/custom_apps/shillinq` to the compose). shillinq 0.9.9 upgrade seed warnings (non-blocking): Anonymous-RBAC create denials + `CostCenter`/`CP-TEMPLATE-*` seeds fail `required property (dataType) is missing` (real seed-JSON bug).

**Mount caveat (self-inflicted):** `docker compose -p openregister up -d --force-recreate --no-deps nextcloud` run from the WRONG project dir (not `.github/`) (a) detached nextcloud from `openregister-network` → `could not translate host name "openregister-postgres"` 500 (reconnect: `docker network connect openregister-network nextcloud`), and (b) DROPPED some individual app bind mounts (e.g. shillinq), so those apps fall through to the stale catch-all copy in `openregister/custom_apps/<app>` instead of their canonical `apps-extra/<app>` repo. Sentinel test to detect: write a file into `apps-extra/<app>/` and check if it appears at container `/var/www/html/custom_apps/<app>/`. To run canonical code again, recreate from `.github/docker-compose.yml` with correct `-p openregister`. Related: [[wsl-docker-bindmount-postgres-crash]], [[openbuild-deploy-path-and-cachebust]], [[nc34-fleet-compat-sweep-2026-06-16]].
