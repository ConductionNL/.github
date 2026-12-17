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
