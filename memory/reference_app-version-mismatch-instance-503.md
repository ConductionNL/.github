---
name: app-version-mismatch-instance-503
description: Any custom_app whose deployed info.xml version > its DB installed_version puts the WHOLE Nextcloud instance into upgrade-required 503 mode
metadata:
  node_type: memory
  type: reference
  originSessionId: 353ace22-7bf3-4c5f-b15b-1a2b640480cf
  hub: ops-incidents
  visibility: public
---

If ANY app under `custom_apps/` has a `<version>` in `appinfo/info.xml` that is **higher** than its `oc_appconfig` `installed_version`, Nextcloud flags `needsDbUpgrade: true` and serves **503 Service Unavailable** for nearly every request instance-wide (notifications, heartbeat, app APIs, manifest saves) — not just that app. `occ status` shows `Nextcloud or one of the apps require upgrade`.

Seen 2026-07-10: a WIP bump of **procest** (info.xml `0.3.0` vs DB `0.2.47`, from an unrelated bind-mounted checkout) took the whole dev instance down; unrelated to the apps I was deploying (their versions matched).

**Diagnose** — scan every app for DB-vs-info.xml mismatch:
```
for d in $(docker exec nextcloud sh -c "ls /var/www/html/custom_apps"); do
  xml=$(docker exec nextcloud sh -c "grep -oPm1 '(?<=<version>)[^<]+' /var/www/html/custom_apps/$d/appinfo/info.xml")
  db=$(docker exec conduction-postgres psql -U oc_admin -d nextcloud -tA -c "SELECT configvalue FROM oc_appconfig WHERE appid='$d' AND configkey='installed_version';")
  [ -n "$db" ] && [ "$db" != "$xml" ] && echo "MISMATCH $d: DB=$db info.xml=$xml"
done
```

**Fix** — `docker exec -u www-data nextcloud php occ upgrade` (runs only the mismatched app's pending migration + NC34 repair steps across all apps; slow, multi-minute, buffered output; ends "Update successful / Turned off maintenance mode"). Repair warnings like "VTH catalog … not found" / "Unknown named parameter $register" are pre-existing procest/OR seed noise — benign. Alternatively (least-invasive, no migration) revert the app's info.xml to match the DB version.

`maintenance: true` is normal DURING `occ upgrade`; it clears itself at the end. Related: [[dev-instance-unversioned-js-stale-bundle]], [[nc34-fleet-compat-sweep-2026-06-16]].
