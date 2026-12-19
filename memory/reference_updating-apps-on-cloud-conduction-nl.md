---
name: updating-apps-on-cloud-conduction-nl
description: "cloud.conduction.nl is Nextcloud AIO 34; apps update through the appstore OCS POST with strict password, and a big version jump can leave it in maintenance needing occ upgrade (server only)"
metadata:
  node_type: memory
  type: reference
  originSessionId: a2e60d1a-3f96-4267-9c36-db609fd6c69e
  modified: 2026-10-08T10:32:52.341Z
  hub: ops-incidents
  visibility: public
---

cloud.conduction.nl (2026-10-08): Nextcloud 34.0.4 All-in-One, title "POC (not persistent)". The admin account is spelled **`cluade`** (not `claude`), which is why every earlier login failed. Ruben switched its release channel to beta on 08 Oct.

- **Updating an app from outside:** NC 34 moved app management into the `appstore` app. The action is `POST /ocs/v2.php/apps/appstore/api/v1/apps/update` with `appId=<id>`, header `OCS-APIRequest: true`, and basic auth with the account password (the route has `PasswordConfirmationRequired(strict: true)`). `/settings/apps/update/<id>` is only the page route and returns HTML with a 200, which looks like success. The browser tool's 5-minute idle limit kills a UI-driven update; curl from the shell does not.
- **Maintenance DURING an update is normal while the request is still open:** the OpenRegister update (2.1.33 to 2.1.36-beta, 08 Oct) showed `maintenance:true, needsDbUpgrade:true` for its migrations and came back on its own when the POST returned 200 after 108 s. Wait for the request to return before calling it an outage.
- **A large version jump can take the instance down:** dossiq 0.4.0 to 0.4.48-beta answered 500 after 10 s and left the instance `maintenance:true, needsDbUpgrade:true` (503 for everyone) until Ruben ran `occ upgrade` in the AIO container. The web UI offers no way out. Update one app at a time, check `status.php` after each, and warn Ruben before a big jump.
- **OpenRegister's store certificate was fixed on 08 Oct** (a maintainer updated NEXTCLOUD_SIGNING_KEY/CERT at 10:07 UTC; see [[openregister-and-opencatalogi-store-certificates-revoked]]). A dispatched beta release then uploaded fine and cloud offered it within about 30 minutes.

**How to apply:** before deploying to cloud, ask Ruben, then update per app via the OCS POST, read the version back via `/ocs/v2.php/cloud/apps/<id>`, and keep the `occ upgrade` command ready for him.

- **Is an app installed there? Probe with a control** (2026-09-19): `curl -o /dev/null -w '%{http_code}' https://cloud.conduction.nl/apps/<app>/`. An installed app answers 401 (needs auth), a missing one 404. Always probe `/apps/files/` or `/apps/dashboard/` beside it as the 401 control, because a missing route and a missing app look the same. A public endpoint of the app (pipelinq `POST /apps/pipelinq/api/enquiry` with an empty body answering 400) also proves the installed version carries it.

## Second outage, 2026-10-15: a big jump leaves it stuck and ONLY the container can free it
dossiq 0.4.52 → 0.4.53-beta (906 commits accumulated) answered **HTTP 500 after 3.8 s** and left the instance `maintenance:true, needsDbUpgrade:true`. Nine hours later it had not recovered on its own. Same shape as the 0.4.0 → 0.4.48 outage above, so this is the pattern, not bad luck: **update cloud per app in SMALL steps; do not let hundreds of commits accumulate.**

**There is no HTTP way out, and I checked all of them:** `status.php` answers, everything else 503s, including `/login`, every OCS route, and `/index.php/core/ajax/update.php` (the web updater appears only when maintenance is OFF and an upgrade is pending). No workflow in `ConductionNL/.github` or the app repos can run `occ` against that host either. Recovery is `occ upgrade` in the AIO container, then `occ maintenance:mode --off`, and only Ruben can do it.

**Diagnose before handing it over, so the retry is informed.** Here: `git diff --name-only <oldtag>..<newtag> -- lib/Migration` was **0 files**, so it was not a migration. 12 new repair steps, 5 newly registered. Reproducing the same upgrade on the mounted clone at :8099 (`git switch --detach <tag>` then `occ upgrade`, appstore off) **succeeded**, warnings only. A 4-second failure points at the download/verify/extract phase rather than the upgrade work.

🔑 **Measure a config value's LENGTH, not a command's truthiness.** `[ -n "$(occ config:app:get <app> <key>)" ]` read as set while the container was still booting, because `occ` printed an error to stdout; `| wc -c` gave 0. I nearly reported a secret as configured when it was empty.

## Third outage, 2026-12-18: OpenRegister 2.2.0-beta.1 → beta.3 (1,181 commits)
To clear completed tasks from Launchpad (fixed in openregister#15891, after beta.1), Ruben approved updating cloud during the day. The OCS update answered 996 "Internal Server Error" and left `maintenance:true, needsDbUpgrade:true`, the same shape as the two dossiq outages. I had not reread this note first. Also learned: the App Store's per-version listing (`/api/v1/platform/35.0.3/apps.json`) lags the general one by about an hour after a publish, and until it lists the release the update fails with 500 "could not update app" WITHOUT touching anything.

🔑 **Before any cloud app update, count the commits** (`gh api repos/ConductionNL/<app>/compare/<installed-tag>...<new-tag> -q .total_commits`). Over ~100: tell Ruben it will very likely need `occ upgrade` in the AIO container and have him ready at the console, or do it in the evening.

## 18 Dec 2026: deploy by script, and one wrong password locks out the whole office
- `~/memcap-work/environments/deploy-1218.sh check|<app>…` updates one app at a time through the appstore OCS POST and checks status.php, /login and both mijn portals after each; it stops on maintenance and prints the `occ upgrade` lines. The password of `cluade` lives in `~/.cloud-conduction-cluade` (chmod 600), never in a memory.
- 🔴 **Test a new password with ONE request first.** The `check` mode made ~10 authenticated calls with a wrong password, the brute-force protection answered 429 "Reached maximum delay", and that blocked **84.30.210.119, which is both the laptop's and the AIO box's own home IP**, so Ruben's own new logins from home were blocked too. Only the box clears it: `occ security:bruteforce:reset 84.30.210.119`.
- A beta "uploaded successfully" by the release run reached the store's NC 35 catalogue in ~1-2 h; the instance's own catalogue copy refreshes about hourly on top of that, so the Updates page lags the upload.
- Since ADR-141 a beta starts from a PUBLISHED GitHub release; a synced caller that only listens to `workflow_dispatch` builds nothing (fixed by hand in openregister/portaliq/pipelinq/stackiq on 18 Dec; other apps may still have it until the sync token gets the `workflow` scope).
- 🔴 **Do not poll the App Store catalogue.** On 18 Dec a watcher fetched `apps.nextcloud.com/api/v1/platform/35.0.3/apps.json` (18 MB) every 50 s; after about an hour the store answered **429** for this IP, and the watcher's python swallowed the non-JSON and stayed silent (silence looked like "not listed yet"). The laptop shares 84.30.210.119 with the AIO box, so a 429 can also stall cloud's own catalogue refresh. Check the store at most every 15 minutes, use the small per-app endpoint `api/v1/apps/<id>/releases` when it answers, and make the watcher print the HTTP code on anything but 200.
