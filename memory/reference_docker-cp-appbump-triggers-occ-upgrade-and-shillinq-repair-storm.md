---
name: docker-cp-appbump-triggers-occ-upgrade-and-shillinq-repair-storm
description: "A docker-cp deploy with a bumped info.xml <version> puts 8080 into needsDbUpgrade (whole instance 503s at login); recovery = ONE occ upgrade, but parallel Claude sessions collide + shillinq re-imports its whole register on every update"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-07-26T22:04:45.854Z
  hub: ops-incidents
  visibility: public
---

Deploying an app by `docker cp` into `/var/www/html/custom_apps/<app>` when its `appinfo/info.xml` `<version>` is HIGHER than the DB-installed version flips the WHOLE instance to `needsDbUpgrade: true`. Symptom: `status.php` shows `needsDbUpgrade:true`, **login POST returns 503**, `occ` reports "Nextcloud or one of the apps require upgrade — only a limited number of commands are available". The instance is effectively DOWN for everyone until `occ upgrade` runs to completion. (2026-07-26: my openregister/openbuild/hermiq/shillinq/softwarecatalog cp-deploys bumped several versions at once.)

**Recovery = exactly ONE `occ upgrade`, run to completion, then `occ maintenance:mode --off`.** Then verify `occ status` → `needsDbUpgrade:false`, `curl status.php` maintenance/needsDbUpgrade both false, login 200.

Three traps that turned a 2-min upgrade into a 40-min instance-down incident:

1. 🔥🔥 **Concurrent `occ upgrade` invocations FIGHT and never converge.** Each Bash call that TIMED OUT and "moved to background" left a detached `docker exec occ upgrade` still running; a **parallel Claude Code session** (grandparent PID = another `claude` binary, different bash-snapshot id) was ALSO running its own `occ upgrade; maintenance:mode --off` recovery loop, respawning one every ~90s. 5+ concurrent upgrades each restart the slow repair from scratch (same account UUID reappears across processes) → zero net progress, all pinned at 80% CPU, **no Postgres activity** (the spin is PHP-level, not a DB lock — `pg_stat_activity` shows nothing). Fix: kill ALL of them by explicit PID (NOT `pkill -f 'docker exec.*occ upgrade'` — that pattern matches pkill's OWN command line and kills your shell), then run ONE via `run_in_background:true` so it's TaskStop-able. If a parallel session keeps respawning, stop fighting — once `needsDbUpgrade` flips false the respawns no-op ("already latest").

2. 🔥 **shillinq re-imports its ENTIRE OpenRegister register on every app update**, then a Repair step rematerialises every Account/MileageEntry object. Under occ there's no logged-in user so each object logs `Repair warning: failed to rematerialise Account <uuid>: Access to folder 'NNNN' is denied for the acting user` (non-fatal, continues) and each imported schema fires WebhookEventListener + NotificationRateLimiter. This is the SLOW part of the whole fleet upgrade (minutes), and it's where a killed upgrade always resumes. It's a design smell (register-import-via-Repair re-running wholesale) but not fatal — let it finish. Watch progress by confirming the schema/UUID names in `nextcloud.log` (debug) keep CHANGING vs looping on one.

3. 🔥🔥 **`occ upgrade` sets loglevel to DEBUG; a killed/interrupted upgrade never restores it.** Left at `loglevel 0` with the per-schema import spam, `nextcloud.log` hit **50G in minutes** (docker disk 66%). Same family as the [[nextcloud-log-163gb-filled-docker-disk-postgres-panic]] / [[one-poison-bgjob-bricks-whole-fleet-cron]] incidents. After recovery ALWAYS: `occ config:system:set loglevel --value=2 --type=integer` and truncate `cp /dev/null /var/www/html/data/nextcloud.log`.

Before upgrading, snapshot enabled apps (`occ app:list --shipped=false`) so you can re-enable any that `occ upgrade` disables (this time none of the 37 were disabled; `deck`/`timemanager` were already off). See [[no-deploy-to-shared-dev-instance]] — cp-deploying version-bumped apps to shared 8080 is exactly the hazard that warns against.

## 2026-09-11: the trigger is not only `docker cp` — a plain `git checkout` does it

Everything above held, but the cause was different and the entry above would have
sent me looking for a deploy that never happened. **A bind-mounted app checkout
takes the whole instance down when a branch switch changes its `<version>`.**

`procest/` is bind-mounted to `custom_apps/dossiq`. One agent ran `git checkout
fix/tenant-lookups-read-entities`, a branch cut before the 0.4.12 release bump.
`info.xml` went from 0.4.12 back to **0.4.11**, and 8080 began 503ing on every
app for every session. Nobody deployed anything. Twenty minutes later that agent
switched back to `development` and it broke a second time, in the other
direction.

**The two directions need DIFFERENT fixes, and this is the part worth keeping:**

- **disk NEWER than db** (the `docker cp` case above, and any forward branch
  switch) → `occ upgrade`. Normal path, works.
- **disk OLDER than db** (a branch switch backwards, a revert, a stash) →
  `occ upgrade` will NOT fix it; Nextcloud refuses to downgrade. Align the
  recorded version down to what is on disk instead:
  `occ config:app:set <app> installed_version --value "$(grep -oPm1 '(?<=<version>)[^<]+' <app>/appinfo/info.xml)"`.
  `config:app:set` still works in limited mode. No `occ upgrade` needed after —
  `needsDbUpgrade` clears the moment the two agree.

Check for orphaned migrations before aligning down: `git diff --name-only
<older>..<newer> -- lib/Migration/`. Zero changed files means the bump was
version-only and aligning down is safe. If it is not zero, do not align down.

🔑 **The one-line diagnosis, either direction:** compare
`oc_appconfig.installed_version` against the on-disk `info.xml` for EVERY app,
not just the one you suspect. One `awk` over both lists names the culprit in
seconds, and it named exactly one app out of 35 both times.

**Do not switch the branch back to fix this.** The checkout belongs to whatever
agent is working in it — see [[two-agents-in-one-checkout-corrupt-each-others-runs]].
Aligning the DB touches no checkout, which is why it is the right move when
somebody else's session is live. But expect it to be overtaken: mine lasted
seven minutes before that agent switched branches again.

Also unchanged and still worth checking after any recovery: `loglevel`. On
2026-09-11 it read **0 (DEBUG) before the upgrade ran**, so "Resetting log level"
in the upgrade output restores the PRIOR value and is not evidence it is sane.
Read it explicitly.
