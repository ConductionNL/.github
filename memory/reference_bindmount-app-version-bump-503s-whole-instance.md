---
name: bindmount-app-version-bump-503s-whole-instance
description: "A bind-mounted app whose info.xml version outruns the DB puts the WHOLE 8080 instance into needsDbUpgrade -> 503 on EVERY route, incl. Nextcloud core; the fix is occ upgrade"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-04T07:54:57.037Z
  hub: dev-environment
  visibility: public
---

Editing an app's `<version>` in `appinfo/info.xml` inside a **bind-mounted** checkout makes
Nextcloud see an app newer than what `oc_appconfig` records. NC then flags the entire instance
`needsDbUpgrade: true` and answers **HTTP 503 on every route** until `occ upgrade` runs.

**Fix:** `docker exec -u www-data nextcloud php occ upgrade` (then maintenance mode clears itself).

## 🔑🔥 Why it gets misdiagnosed as an APP bug

The symptom presents as "**app X renders an empty shell**", so the app under test looks guilty.
It is not. Hit it twice now — openregister `.22`→`.23`, then **softwarecatalog `.21`→`.22` while
I was investigating openregister**, which is why the openregister lead went nowhere for hours.

🔑🔥 **The discriminator is one glance at the browser console: are NEXTCLOUD CORE endpoints also
503?** If `/ocs/v2.php/apps/user_status/...`, `/contactsmenu/teams`, `/avatar/<uid>/64` or
`/apps/theming/favicon/...` are red, the app is innocent and the instance is down. An app-only
fault cannot take out core's own OCS routes.

🔑 The 503 body is **HTML**, so every JSON caller reports
`SyntaxError: Unexpected token '<', "<!DOCTYPE "... is not valid JSON` — a parse error that
reads like a broken API contract. It is a status-code problem wearing a serialisation costume.
See [[a-403-body-parsed-as-empty-success]]: **print the STATUS CODE in every probe.**

⚠️ **`occ status` flip-flops** — it reported `needsDbUpgrade: false` moments after I cleared
maintenance mode, then `true` again once NC re-scanned app versions. A single clean `occ status`
is not proof; the authority is `occ upgrade`'s own output plus a real HTTP round-trip.

🔑 Name the culprit straight from the log rather than guessing:
`docker exec nextcloud tail -c 60000 /var/www/html/data/nextcloud.log` → look for
`<app> needs and upgrade from X to Y` (sic — NC's own typo).

⚠️ The app lives at **`/var/www/html/custom_apps/<app>`**, not `apps-extra/`. Confirm the bind
mount by comparing inode numbers (`stat -c %i`) on both sides — identical inode = live mount, so
edits land instantly and no `docker cp` is needed. Contrast
[[api-green-is-not-ui-green]]: `docker cp`-ing JS does NOT move NC's `?v=` cache-buster.

Verified recovered **through the UI, not the API** ([[test-through-ui-not-api]]):
openregister went 54 console errors / empty shell → **0 errors**, 246 registers, 2,342 schemas,
94 chart nodes.

See also [[dev-container-topology]] · [[bind-mount-app-for-testing]] ·
[[ops-incidents]].

**Oct 2026 lane practice (screens round):** putting a shared mounted checkout on a branch or on development whose `appinfo/info.xml` version differs from the installed one sent :8080 to 503 for minutes (shillinq, openregister, portaliq, dossiq, larpinq all hit it). Lanes never ran `occ upgrade` (the coordinator decides); they kept the mount working with `git update-index --skip-worktree appinfo/info.xml` and the installed version written locally, never committed, and put the mount back on development when the PR merged. Reverse trap: after another session bumped development's versions and ran `occ upgrade` (portaliq/pipelinq 14 Oct), a feature branch with the older info.xml looks like a downgrade, so merge origin/development into the branch before switching the mount to it. Once `status.php` said `needsDbUpgrade:true` over the web while `occ status` said false, so check both.
