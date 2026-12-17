---
name: one-poison-bgjob-bricks-whole-fleet-cron
description: "One app's background job type-hinting a non-existent OCP class (doriath PurgeAuditLogJob → OCP\\AppConfig\\IAppConfig) aborts the ENTIRE cron run, silently killing background jobs fleet-wide"
metadata:
  node_type: memory
  type: reference
  originSessionId: d6df20e9-3327-4925-a5a8-43ba620899f1
  modified: 2026-07-26T08:18:40.943Z
  hub: ops-incidents
  visibility: public
---

# 🔥🔥 One poison background job bricks the WHOLE fleet's cron (2026-07-25)

**Symptom:** `cron.php` exits 0 but processes NO jobs and renders an HTML
exception page instead of running silently. Every app's background jobs
(retention, log rotation, text extraction, sync…) silently stop fleet-wide.
`occ status`/web requests stay HEALTHY (200) — only the CLI cron path dies.

**Root cause:** `docker exec -u www-data nextcloud php -f /var/www/html/cron.php`
threw `Could not resolve OCP\AppConfig\IAppConfig! Class "OCP\AppConfig\IAppConfig"
does not exist`. That class exists **nowhere** — NC 34 core provides
`OCP\IAppConfig` (top-level, `lib/public/IAppConfig.php`, modern typed API with
`getValueInt`/`getValueString`), NOT `OCP\AppConfig\IAppConfig`.

The single culprit (grep `OCP\\AppConfig\\IAppConfig` across all
`custom_apps/*/lib`): **`doriath/lib/BackgroundJob/PurgeAuditLogJob.php`** —
`use OCP\AppConfig\IAppConfig;` + `private IAppConfig $appConfig` +
`$this->appConfig->getValueInt(...)`. When cron reaches this queued+due job, the
DI container can't build it → throws → **aborts the whole cron run**, so every
OTHER job behind it never runs. Fix = one line: `use OCP\IAppConfig;` (core's
`OCP\IAppConfig` has the exact `getValueInt` the code calls — verified NC34
`lib/public/IAppConfig.php:200`).

🔑 **A cron run is all-or-nothing for FATAL/construction errors: one job that
throws a PHP `Error` (not a caught `Exception`) — a missing type-hinted class, or
an unknown named parameter — escapes cron's per-job try/catch and aborts the
whole pass.** Normal `Exception`s thrown inside `run()` ARE caught and cron
continues; it's the construction-time / fatal ones that poison everything behind
them. So "cron works" ≠ "cron keeps working" — a newly-due poison job silently
freezes the scheduler. This is how the
[[nextcloud-log-163gb-filled-docker-disk-postgres-panic]] outage's
dead-scheduler happened (log rotation is itself a background job).

## 🔥 It's a CASCADE — agent-generated jobs with wrong NC-API usage (2026-07-25)
Fixing one poison surfaced the next. Two distinct bug shapes seen, both fatal at
construct/run:
1. **Wrong OCP class**: doriath `PurgeAuditLogJob` → `OCP\AppConfig\IAppConfig`
   (fixed, PR ConductionNL/doriath#119).
2. **Wrong named parameter**: `openregister/lib/Cron/FlowRunWorker.php:90`
   `$this->setInterval(interval: 60)` — `TimedJob::setInterval`'s param is
   `$seconds`, so `Unknown named parameter $interval` fatals. This one sits early
   in the queue and blocks EVERYTHING (cron drained 1034→543 past the doriath fix,
   then froze here; 3 passes stayed 543, no self-heal).
   FIXED (openregister PR#2122). ⚠️ FlowRunWorker.php was ` M` in another agent's
   openregister WIP, BUT the buggy `setInterval` line was **committed code they
   hadn't touched** (`git diff HEAD -- <file>` showed 0 for that line) — so it was
   a real canonical bug, fixable via PR, and the served-file live-patch was one
   separable line that left their 69 WIP lines intact. **Check `git diff HEAD`
   per-line before assuming a dirty file's bug belongs to the active agent.**

**RESOLUTION (both fixed, full sweep done):** doriath PR#119 + openregister PR#2122
merged; served copies live-patched; the whole 543-job backlog then drained to 0,
`OC\Log\Rotate` ran autonomously, log stable ~34M, disk 36%. Fleet sweep
(`grep -rln 'setInterval(interval:\|__construct(interval:\|OCP\\AppConfig\\IAppConfig'
custom_apps/*/lib`) found ONLY these two — cascade was length 2, not N. (SWEEP-3
probe for other bad OCP classes hit stock NC apps calendar/cospend/spreed using
`OCP\BackgroundJob\IJob` legitimately — false positives, ignore stock apps.)

🔑 **Disk-fill safety does NOT depend on unblocking the queue.** Setting
`loglevel 2` alone dropped the log to ~1.4M stable — so even with cron blocked,
the 163GB-outage risk is gone. Log ROTATION (a bg job) only matters as a second
line of defence; the first line is not logging at DEBUG on a shared box.

## How to detect / triage
- Run cron.php with output visible (not `>/dev/null`): HTML output = it threw.
  `docker exec -u www-data nextcloud php -f /var/www/html/cron.php 2>&1 | grep -i "does not exist\|DOCTYPE"`
- Find the poison: `grep -rln "<BadClass>" custom_apps/*/lib`.
- The web SAPI survives (lazy app-load) while cron (loads ALL apps + builds
  every due job's service graph) dies — so a green web instance can hide a
  fully-dead scheduler.

## Cron system setup on THIS instance (done 07-25)
- **No cron existed** (no cron container, `backgroundjobs_mode` unset, no host
  crontab). Host HAS systemd + active `cron.service`, and this user is in the
  `docker` group.
- Installed a **host crontab** (least-invasive; no shared-compose edit), with
  `flock -n` so overlapping ticks can't pile up during a large backlog catch-up
  (observed 4 concurrent cron.php @ 525% CPU before adding it — enough to flake
  Playwright e2e login under `waitUntil:'load'`):
  `*/5 * * * * /usr/bin/flock -n /tmp/nc-cron.lock docker exec -u www-data nextcloud php -f /var/www/html/cron.php >/dev/null 2>&1`
  (appended, preserving the existing fleet-safety-snapshot entry). Journal-proven
  to fire autonomously (`(rubenlinde) CMD (docker exec … cron.php)`). Set
  `occ background:cron` (mode=cron, confirmed in `oc_appconfig`). Survives
  container restarts (host-side) and host reboots (cron.service enabled).
- ⚠️ Custom apps are BIND-MOUNTED, so a naive NC cron sidecar sharing only the
  `nextcloud` volume would NOT see app code → jobs fail to load. The host-exec-
  into-the-running-container approach sidesteps that entirely.
- ⚠️ The cron fires but processes nothing until the doriath poison job is fixed.

See [[ocp-stubs-autoloaded-brick-the-instance]] (all 23 apps ship an
OCP stub missing IAppConfig — a red herring here; the real bug is doriath's code
referencing a class that exists in neither the stub nor core).
