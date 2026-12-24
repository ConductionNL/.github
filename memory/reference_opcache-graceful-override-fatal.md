---
name: opcache-graceful-override-fatal
description: "Instance-wide 500 with \"#[\\Override] no matching parent method\" after many deploy+graceful cycles = stale opcache; fix is docker restart"
metadata:
  node_type: memory
  type: reference
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: ops-incidents
  visibility: public
---

After many rapid deploy cycles (docker cp bundle → `apachectl -k graceful`, repeated), the whole NC instance can start returning **500 on every request** (page, APIs, notifications/heartbeat) with an Apache PHP fatal like:

```
OC\Settings\Manager::getAdminDelegatedSettings() has #[\Override] attribute,
but no matching parent method exists in .../lib/private/Settings/Manager.php
```

**Cause:** opcache holds a STALE cached copy of a core interface (e.g. `IManager` without the method) while the current class (`Manager.php`, with `#[\Override]`) is loaded → PHP 8.3 compile-time fatal. On disk both files are consistent (verify: `grep getAdminDelegatedSettings lib/public/Settings/IManager.php lib/private/Settings/Manager.php` — both present). `apachectl -k graceful` reloads workers but does **NOT** reset apache's opcache; `php -r 'opcache_reset()'` on CLI is a different SAPI and won't help.

**Fix:** `docker restart nextcloud` (clears apache opcache). The restart usually re-flags needsDbUpgrade/maintenance (from earlier info.xml `<version>` bumps), so follow with `occ upgrade` + `occ maintenance:mode --off` → page 200.

This is environment churn, NOT an app/feature bug — a JS bundle deploy can't cause a core PHP fatal. The error being instance-wide (heartbeat/notifications 500 too) is the tell. Related: [[openregister-duplicate-import-opcache-500]] (different trigger: duplicate `use` 500s whole instance; same opcache family).
