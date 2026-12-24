---
name: a-pending-app-upgrade-fails-e2e-at-the-login-selector
description: "After merging version-bumping PRs the dev instance 503s, and Playwright's globalSetup fails on input[name=\"user\"] as if the login form changed"
metadata:
  node_type: memory
  type: reference
  originSessionId: c87985f6-fc3c-4c6e-a61f-2104225cda68
  modified: 2026-08-31T15:03:42.985Z
  hub: dev-environment
  visibility: public
---

Merging PRs that bump `appinfo/info.xml` leaves the dev instance's installed
version behind the bind-mounted source. Nextcloud then serves **HTTP 503 with an
upgrade-required page on every URL, including `/index.php/login`**.

Playwright's `global-setup.ts` navigates to the login page and fills
`input[name="user"]`. That input is not on the 503 page, so **every spec in the
run fails at globalSetup pointing at line 135**, and the failure reads as "the
login form changed" or "the selector is stale". It is neither. I re-ran it once
blaming a build/e2e race (a real trap, but not this one) and it failed
identically.

🔑 **The tell is that it fails before any test starts, and identically twice.**
`curl -s -o /dev/null -w "%{http_code}" http://localhost:8080/index.php/login`
answers `503`, and the page has no `name="user"` in it.

Diagnose by comparing the two versions, which must match:

```bash
docker exec -u www-data nextcloud php occ config:app:get pipelinq installed_version
grep -oP "(?<=<version>)[^<]+" pipelinq/appinfo/info.xml
```

`occ maintenance:mode` also prints *"You may use your browser or the occ upgrade
command to do the upgrade"* while simultaneously reporting maintenance mode is
**disabled** — the upgrade notice is the signal, not the mode line.

Fix is `docker exec -u www-data nextcloud php occ upgrade`.

⚠️ **Check `appstoreenabled` is `false` FIRST** — see
[[occ-upgrade-overwrites-bind-mounted-app-source]]: `occ upgrade` will otherwise overwrite bind-mounted
app source with the App Store release. Verified after upgrading that
`custom_apps/pipelinq/src/` still held the un-released working-tree files.

## The inverse: installed NEWER than source

Bumping the version locally to trigger a repair step, then reverting the source
so CI keeps ownership of the version string, leaves the DB recording the higher
number. Nextcloud compares the two and 503s just the same, so the e2e fails at
`input[name="user"]` for the OPPOSITE reason. The check is the same, but the
fix is not `occ upgrade` — that will not downgrade. Reset the DB instead:

```bash
docker exec -u www-data nextcloud php occ config:app:set pipelinq \
  installed_version --value "$(grep -oP '(?<=<version>)[^<]+' appinfo/info.xml)"
```

⚠️ So a local bump has a matching cleanup, and reverting `info.xml` alone is
only half of it.

Related: [[running-builds-during-e2e-fakes-failures]] (a build running during e2e fakes failures — the
other reason a clean re-run is the first move), [[nextcloud-serves-its-login-page-with-http-200]] (the inverse:
the login page served with 200 makes a status assertion pass on the wrong page).

## Confirmed again 2026-09-02, and the trigger was my own deploy

dossiq proof instance. After `docker cp`ing a freshly built app in and running
`occ maintenance:repair`, `status.php` reported `needsDbUpgrade: true` and every
URL answered **503** — including `/login`. The Playwright run died in
`global-setup.ts` waiting on `input[name="user"]`, which reads as a stale
selector and is nothing of the kind.

🔑 **`curl -s <base>/status.php` before blaming a selector.** `needsDbUpgrade`
and `maintenance` answer the question in one line, and the endpoint keeps
working while everything else 503s.

Fix is `occ upgrade`. The memory that `occ upgrade` OVERWRITES bind-mounted app
source did NOT bite here: the app lived in a docker VOLUME with source copied
in, and `StoreController.php` plus the newly registered repair steps all
survived. Check afterwards regardless — one `ls` of a file only your branch has.

Bonus: the upgrade output is a free live test of any repair step you just
added. Mine ran clean among a page of PRE-EXISTING warnings from other seeds,
which is worth reading carefully — a wall of warnings is exactly where a new
step's failure hides.
