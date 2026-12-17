---
name: nc-app-rename-checklist
description: Renaming an installed Nextcloud app id requires DB + config.php cleanup or occ fatals at bootstrap
metadata:
  node_type: memory
  type: reference
  originSessionId: 958c898b-a2e5-4569-9bce-a8c9971dd797
  hub: hub_blast-radius
  visibility: public
---

Renaming an installed NC app's id (e.g. openbuilt→openbuild) — removing the old dir while NC still has stale references makes EVERY `occ` command fatal at bootstrap with `App directory "/var/www/html/custom_apps/<old>" not found!`. `occ app:disable` alone is NOT enough (it leaves `installed_version`). Clean ALL of these (and you can't use occ once the dir is gone — recreate a stub dir to unblock occ, or edit DB/config directly):

1. `oc_appconfig` rows: `DELETE FROM oc_appconfig WHERE appid='<old>';` (installed_version, enabled, types, etc.).
2. `oc_jobs` background jobs: `DELETE FROM oc_jobs WHERE class LIKE 'OCA\\<Old>\\%';` — registered BackgroundJobs load the class at bootstrap → dir-not-found fatal.
3. OpenRegister import marker: `DELETE FROM oc_appconfig WHERE appid='openregister' AND configkey='imported_config_<old>_version';` so the renamed app re-imports.
4. **config.php** (the real bootstrap blocker): remove the stray `apps_paths` entry pointing at `custom_apps/<old>`, and rename `<old>` → `<new>` in `app_install_overwrite`. config.php lives in the container volume — cp out, Edit, cp back, chown www-data.

**DANGER — never `rm -rf` a container path that is bind-mounted to the host.** `docker exec nextcloud rm -rf /var/www/html/custom_apps/<app>` when that path is a live bind mount deletes the HOST working tree *through the mount* (the mountpoint itself fails "device busy" but the CONTENTS are already gone). This wiped host `mydash/` during the launchpad rename. To remove a stale bind mount, recreate the container (compose) — don't rm it. Recovery if it happens: the git object store under `.git/modules/<app>` survives; re-link `<app>/.git` → `gitdir: ../.git/modules/<app>`, fix `worktree` in that config, `git reset --hard HEAD`, then re-apply uncommitted work. COMMIT rename work promptly so it's not lost as uncommitted tree.

**Table/index name 30-char limit:** a longer new prefix (mydash→launchpad = +3) can push `oc_<app>_<...>` table/index names over NC's 30-char cap → `occ app:enable` aborts the migration with "Table name … is too long" and the app 404s. Find them: `grep -rhoE "<app>_[a-z0-9_]+" lib/Migration | while read t; do f=oc_$t; [ ${#f} -gt 30 ] && echo $f; done`. Shorten each full identifier (e.g. dashboard→dash, feature→feat, drop redundant words) consistently across migrations + mappers + tests, then disable+enable to re-run.

Then `occ upgrade` if it reports needsDbUpgrade (often pre-existing), then `occ app:enable <new>`. Deploy real app into the container's custom_apps (tar excluding node_modules/.git/docs/openspec/tests/src; keep vendor + built js/) to avoid a disruptive compose recreate — also add a `../<new>` bind mount to the compose for future. See [[dev-container-topology]] [[app-served-paths]].
