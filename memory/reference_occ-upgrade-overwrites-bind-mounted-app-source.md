---
name: occ-upgrade-overwrites-bind-mounted-app-source
description: occ upgrade installs App Store releases over bind-mounted app checkouts — nesting <app>/<app>/, deleting tracked files and the submodule .git pointer. 14 mounted apps were exposed.
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

Caught in the act 2026-08-27 22:49:42, after three unattributed recurrences
that day. Fixed in `.github` PR #608.

🔴🔥**`occ upgrade` OVERWRITES BIND-MOUNTED APP SOURCE WITH THE APP STORE
RELEASE.** Every app on the dev instance is mounted from a git checkout.
Nextcloud does not know that: it compares the mounted `<version>` against the
store, offers an update, and `occ upgrade` takes it. The store tarball's root
entry is `<appid>/`, so extracting it into the app directory produces:

- a nested `<app>/<app>/` holding the PUBLISHED release
- the working tree's tracked files gone (65 on opencatalogi)
- **the submodule's `.git` POINTER FILE removed with them**

🔑 **Losing the `.git` pointer is the dangerous half.** Without it every git
command in that directory silently answers as the **superproject** — wrong
remote, wrong branch, thousands of unrelated dirty files. Measurements taken in
that state describe a different repository; several of mine did before I
noticed. See [[a-submodule-with-no-git-file-answers-as-its-parent]].

🔑 **The blast radius is every mounted app, not the one you noticed.**
`occ app:update --showonly` listed a pending store update for **14** mounted
apps, `openregister` among them.

🔑 **The fix is one setting:**
`occ config:system:set appstoreenabled --value false --type boolean`.
The store has no job on an instance whose apps all come from source. After it,
`app:update --showonly` returns "All apps are up-to-date". Now set by
`.github/dev-up.sh` on every start.

⚠️**MY OWN `dev-up.sh` RAN `occ upgrade`,** so the script written to heal the
environment was also one of the triggers. The corruption looked unattributable
precisely because the tool doing it was the one I trusted.

🔑 **How it was finally caught:** a polling monitor watching for `.git`
disappearing / the nested dir appearing, capturing `docker exec <c> ps` at that
instant. It printed two `php occ upgrade` processes running as www-data at
22:49:42. Three earlier occurrences produced no attribution at all because
nothing was watching when they happened.

## The same activity installed a SECOND copy of an app

At 22:44, five minutes earlier, the store dropped an unmounted `versioniq` into
the volume beside the bind-mounted `app_versions`. **Both enabled**, same app,
two ids. `oc_jobs` held five `OCA\Versioniq\...` rows and no
`OCA\AppVersions\...` ones — so the UNMOUNTED copy was doing the real work and
the mounted source contributed nothing. Fixed by moving the mount to the app's
current `<id>` (`.github` PR #613).

🔑 **Two enabled ids for one app is not always visible as duplication:** no
duplicate cron rows, no route conflict, both paths 404 by design. The tell was
`apps visible: 36/35` — one more app directory than there were mounts.
