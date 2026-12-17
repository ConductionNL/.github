---
name: occ-upgrade-on-a-mounted-clone-can-wipe-src
description: "Switching branches in a mounted clone makes the instance demand occ upgrade, and running it with the appstore enabled refetches the released package over your working tree"
metadata:
  node_type: memory
  type: project
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-12T14:11:46.422Z
  hub: dev-environment
  visibility: public
---

Found 2026-09-12 on a dossiq clone mounted into a Nextcloud container.

**Switching branches in a mounted clone leaves the instance demanding
`occ upgrade`**, because `appinfo/info.xml`'s version no longer matches what
the database recorded. That much is expected, and it is the same mismatch that
took the shared instance to a 503 earlier the same day.

🔴 **The trap is the remedy.** Running `occ upgrade` with the app store enabled
makes Nextcloud **refetch the released package for that app and write it over
the mounted directory**, so `src/` and everything else uncommitted goes with
it. The command you run to fix a version mismatch is the one that can destroy
the work that caused it.

**Set `appstoreenabled=false` before running `occ upgrade` on any instance with
a mounted working clone**, then verify `src/` survived before continuing.

Cheap belt and braces, given what is at stake: commit or push before the
upgrade rather than after. An uncommitted tree is the only thing this can take.

Related: [[hub_git-safety]], [[dev-environment]].

## Finding WHICH app demands it, and what the upgrade actually costs (2026-09-22)

`needsDbUpgrade: true` while `version`/`versionstring` are **unchanged** means an
**app** moved, not core. The screen says only "update required", so diff the
recorded version against the disk one and the culprit names itself:

```bash
docker exec conduction-postgres psql -U nextcloud -d nextcloud -tAF'|' \
  -c "SELECT appid, configvalue FROM oc_appconfig WHERE configkey='installed_version';"
docker exec nextcloud sh -c 'for d in /var/www/html/custom_apps/*/; do
  echo "$(basename $d)|$(sed -n "s:.*<version>\(.*\)</version>.*:\1:p" "$d/appinfo/info.xml" | head -1)"; done'
```

Rows with **no** `installed_version` are merely not installed — ignore them. Here
exactly one real mismatch fell out: openregister db=`2.1.23` vs disk=`2.1.32`,
because the mounted clone sat on a feature branch.

**✅ Preconditions that made it safe, all three checked first:**
`appstoreenabled` already `false`; `git status --porcelain` empty (nothing
uncommitted to lose); and no other agent cwd'd into the clone
(`readlink /proc/*/cwd`, never `pgrep -f`, per [[clean-and-pushed-does-not-mean-idle]]).
Afterwards `src/` was intact and the branch unmoved — the wipe needs the
appstore ON, so with it off the upgrade is boring.

**⏱️ Budget more than ten minutes.** On a 1.7 GB database it blew a 600 s
timeout and finished in the background. It sits on `Updating <openregister> ...`
the whole time with no progress output; that is not a hang. The instance is in
**maintenance mode** meanwhile, so :8080 serves the maintenance page, not the
update prompt.

**🔑 Make it reversible first, and stream the dump — never `docker cp` it**
(see [[docker-desktop-died-when-c-ran-out-under-a-dump-copy]]): `docker exec conduction-postgres pg_dump -U nextcloud
-d nextcloud -Fc > ~/memcap-work/backups/<name>.dump` gave 124 MB from 1.7 GB.
Then **verify the archive reads**, or you have a comfort blanket rather than a
backup: `pg_restore --list <dump>` should report its TOC entries and table count.

**⚠️ `occ upgrade` succeeds while silently skipping work.** Exit 0 and "Update
successful" still carried `Repair warning: TOOI vocabulary fixture seed skipped
... column t._archived does not exist`. Measuring it afterwards: **46 of 1,389**
`oc_openregister_table_*` lacked `_archived`. Read the repair warnings; the exit
code does not cover them.
