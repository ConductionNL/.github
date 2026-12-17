---
name: occ-upgrade-killed-leaves-maintenance-mode-on
description: "Bumping an app version puts the whole shared instance into \"requires upgrade\"; a killed occ upgrade strands it in maintenance mode and occ itself goes read-only"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-07-30T18:36:51.515Z
  hub: dev-environment
  visibility: public
---

Bumping `appinfo/info.xml` `<version>` (needed for a migration to run) flips the
WHOLE Nextcloud instance to `needsDbUpgrade: true`. Until `occ upgrade` finishes:

- every app is unavailable to every user, and
- **`occ` is limited** — `migrations:migrate` is not even defined ("only a
  limited number of commands are available"), so you cannot run just one app's
  migrations to get out.

`occ upgrade` on this instance takes **many minutes**. Do not wrap it in a short
timeout: my 120s Bash timeout killed it mid-flight, and the partial run had
already created my index AND recorded the migration version — so the retry hit
`SQLSTATE[42P07] Duplicate table: relation "..." already exists`, failed, and
**"Maintenance mode is kept active"**.

Recovery: re-run `occ upgrade` to completion (it skips the recorded migration),
then **`occ maintenance:mode --off` explicitly** — NC leaves maintenance on after
an upgrade that previously failed, so "Update successful" is not the end state.

🔑 Run `occ upgrade` with `run_in_background: true` and poll
`curl -s localhost:8080/status.php` for `"maintenance":false`; never a foreground
timeout.

⚠️ Side effect worth knowing: finishing the upgrade + adding the missing index
took the instance from **status.php 8.0s / app root 9.5s** back to
**0.56s / 2.0s**. Playwright e2e had been failing with `page.goto` >90s timeouts
purely from that saturation — the specs were fine. 🔑 Measure
`curl -w '%{time_total}'` on status.php before believing an e2e timeout is a
test defect. See [[api-green-is-not-ui-green]].
