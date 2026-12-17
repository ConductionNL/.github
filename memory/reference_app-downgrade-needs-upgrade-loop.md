---
name: app-downgrade-needs-upgrade-loop
description: Perpetual "Update required" screen = a bind-mounted app whose code version is BELOW its DB installed_version (downgrade); occ upgrade can't fix it
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

If localhost:8080 shows **"Update vereist / Update required"** and `occ upgrade` keeps "completing" but `needsDbUpgrade` flips back to true on the next request, the cause is an app whose **deployed code version is LOWER than its DB `installed_version`** (a downgrade — a bind-mounted repo got checked out/reverted to an older tag than what was last installed). `occ upgrade` refuses to downgrade, so it loops.

**Diagnose** — compare each app's `info.xml` `<version>` to the DB:
```bash
docker exec openregister-postgres psql -U nextcloud -d nextcloud -t -A -F'|' \
  -c "SELECT appid, configvalue FROM oc_appconfig WHERE configkey='installed_version';"
# vs the deployed/bind-mounted appinfo/info.xml <version> for each app
```
Mismatch where DB > code = the culprit (observed 2026-06-25: `procest` code 0.2.18 < DB 0.2.26; procest is bind-mounted from apps-extra/procest, the source of truth at 0.2.18).

**Fix** — align the DB marker DOWN to the running (bind-mounted) code. `occ config:app:set` is locked during needs-upgrade, so write `oc_appconfig` directly:
```bash
docker exec openregister-postgres psql -U nextcloud -d nextcloud \
  -c "UPDATE oc_appconfig SET configvalue='<code-version>' WHERE appid='<app>' AND configkey='installed_version';"
docker exec -u www-data nextcloud php occ maintenance:mode --off
```
needsDbUpgrade clears immediately (code==db, no mismatch). The bind-mounted repo is the source of truth; the DB marker was stale.

Distinct from the [[opcache-graceful-override-fatal]] loop (that one is a 500 on every request, not the update screen). occ-upgrade slowness/kills: the OpenRegister/shillinq repair steps are heavy — run `docker exec -d` (detached, survives the command runtime cap) rather than a foreground/background exec that gets SIGKILL'd (137) mid-migration.
