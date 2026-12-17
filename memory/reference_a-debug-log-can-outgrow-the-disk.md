---
name: a-debug-log-can-outgrow-the-disk
description: "A 37GB nextcloud.log grew unbounded because cron died on a stale composer autoloader left by an app rename - rotation is a background job"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

🔴🔥 **THE BIGGEST OBJECT ON THE MACHINE WAS ONE FILE.** `openregister_nextcloud` volume = 45.5 GB, of which **`data/nextcloud.log` was 37 GB**, measured still growing at **15.4 MB/min = 21.7 GB/day** (2026-08-24).

**The chain, and note where I got it wrong:**
1. `loglevel=0` + `debug=true` → every entry serialises a **full stack trace with arguments**. The payload was routine chatter (`dirty table reads`, `[MagicMapper]`, `[BATCH_PRELOAD]`), **not errors**.
2. `log_rotate_size` **was set correctly** (100 MB). That is the trap — it looks configured.
3. Rotation is the **`OC\Log\Rotate` background job**, and `lastcron` was frozen **48 h** — exactly matching the date on `nextcloud.log.1`.

🔴🔥 **I FIRST BLAMED THE "requires upgrade" BANNER. WRONG.** That banner cleared on its own and `needsDbUpgrade` was already `false`. **Running `cron.php` by hand was what produced the real cause** — a hard PHP fatal:
`Cannot redeclare class OCA\Keepiq\BackgroundJob\EphemeralSendPurgeJob` — **the same file, the same line 35, and `get_included_files()` showed only ONE copy.**

**Real cause: the doriath→keepiq rename never regenerated `vendor/`.** `vendor/composer/autoload_psr4.php` still carried `'OCA\\Doriath\\' => $baseDir.'/lib'` plus **158 stale `OCA\Doriath\` classmap entries**, while `composer.json` had moved to `OCA\Keepiq\`. `lib/AppInfo/Application.php:79` does `include_once __DIR__.'/../../vendor/autoload.php'`, registering that stale loader alongside NC's own. **`composer dump-autoload` fixed it** (`vendor/` is gitignored, so no tracked file changed) and cron then ran to completion — `lastcron` 2921 min → 0.

🔑 **ONE DEAD BACKGROUND JOB TOOK DOWN EVERY JOB ON THE INSTANCE.** A fatal in *any* app's job class kills the whole `cron.php` process, so log rotation, previews and cleanup all stop together. The disk symptom was three apps away from its cause.
🔑 **A correct `log_rotate_size` proves nothing — the thing that ACTS on it is a job that may not be running.** The tell is a `.log.1` frozen at a plausible size next to a live `.log` orders of magnitude bigger.
🔑 **A rename is not done when the source is clean.** `grep` over `lib/` and `appinfo/` found **zero** old-namespace references; the whole defect lived in generated `vendor/` output that no gate reads. See [[a-working-remote-url-is-not-the-current-repo-name]], [[the-app-id-channel-inventory]].
🔴🔥 **I SAID "THERE IS NO CRON CALLER" AFTER LOOKING ONLY INSIDE THE CONTAINER. WRONG — it was in the HOST crontab all along**, added 2026-07-25, firing reliably every 5 min. The container has no `cron` binary at all, so "absent inside" proved nothing. 🔑 **Ask WHERE the scheduler lives before concluding it is missing.**
🔴🔥 **THE CALLER WAS FINE; EVERY RUN DIED IN ~1 SECOND AND THE CRONTAB THREW THE ERROR AWAY** (`>/dev/null 2>&1`). `journalctl -u cron` showed session opened/closed 1 s apart for 48 h — **a healthy-looking schedule of instant failures.** A real run takes ~10 min. 🔑 **The tell was the DURATION, not the presence, of the cron sessions.** Fixed by logging to `~/.nc-cron.log` instead of `/dev/null`.
⚠️ **`flock -n` skips silently: exit 1, no output.** While a legitimate 10-min run holds the lock, every 5-min tick exits instantly — indistinguishable from the fatal above without checking who holds the lock (`lsof /tmp/nc-cron.lock`).
⚠️ **Check WHICH disk before computing runway.** This log sat in a Docker *volume* → `docker_data.vhdx` on `C:`, **not** the WSL `/dev/sdd`. See [[the-wsl-disk-is-not-the-windows-disk]].
