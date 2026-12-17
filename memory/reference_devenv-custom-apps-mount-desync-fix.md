---
name: devenv-custom-apps-mount-desync-fix
description: Dev instance lost ~24 apps + went 503 on every docker restart — root cause (recursive base custom_apps bind mount on Docker Desktop/WSL2) and the permanent fix (flat per-app mounts + dev-up.sh)
metadata:
  node_type: memory
  type: reference
  originSessionId: 353ace22-7bf3-4c5f-b15b-1a2b640480cf
  hub: dev-environment
  visibility: public
---

**Symptom:** every `docker stop/start` of the `nextcloud` container dropped a lot of apps and left the instance "all apps disabled" / 503. Container saw **16/40 apps**; openbuild, openconnector, decidesk, doriath, petstore, … vanished → `Could not find path for X` 404s + `needsDbUpgrade`/503.

**Root cause:** `.github/docker-compose.yml` mounted `custom_apps` as a single **recursive base mount** `../openregister/custom_apps:/var/www/html/custom_apps` — whose source is nested under the `../openregister` mount source AND which is the **parent** of the 16 individual `../<app>:/…/custom_apps/<app>` mounts. On **Docker Desktop / WSL2** that overlapping base mount comes up **partial** on restart, so only the 16 individually-mounted apps survive; the ~23 base-only apps disappear. The named volume's `custom_apps` is **empty** — the base mount was their sole source.

**Permanent fix (all merged — .github PR #64 → main):**
1. **Flat mounts** — replaced the base mount with explicit `../openregister/custom_apps/<app>:/…/custom_apps/<app>` lines for all ~23 base-only apps (dropped junk `shillinq-test-debt` with no appinfo). Result: 39 flat sibling mounts, no parent/child overlap. **Verified 39/39 survive repeated stop/start** (flat mounts always survived; only the base mount was flaky).
2. **`.github/dev-up.sh`** — self-healing start: `compose up -d` → wait until all mounts visible (derives expected count from the RUNNING container's `docker inspect` mounts, restarts once if a mount raced) → `occ maintenance:mode --off` → `occ upgrade` only if `needsDbUpgrade` → re-enable disabled Conduction apps. **Use this instead of a bare `docker compose up`.** (It caught & re-enabled `nldesign` on first run.)
3. Still TODO (low pri): the inactive `nextcloud-mariadb` profile service (~line 322) still has the old base mount — fix if that profile is ever used.

**🔥 dev-up.sh's health check was LYING (2026-07-12, fixed in .github#67).** After a Docker-daemon blip, EVERY `custom_apps/*` mount came up **empty** (dirs present, zero contents) and the whole instance 503'd — while `dev-up.sh` cheerfully printed **"all 39/39 app dirs visible"**. `visible_apps()` counted `ls /var/www/html/custom_apps/ | wc -l`, but a bind mount that fails to attach still leaves Docker's **mount-point directory** behind, so an empty dir counted as a healthy app — and the restart-once self-heal therefore never fired. It now requires each app's `appinfo/info.xml` to be **readable inside the container** (proves content arrived, not just the mountpoint). Manual recovery if you hit this on an older checkout: `docker restart nextcloud` re-attaches the mounts (`/var/www/html` is a named volume — `openregister_nextcloud` — so config.php and data survive a restart *and* a recreate). Then `occ maintenance:mode --off`. Diagnose with `docker exec nextcloud ls /var/www/html/custom_apps/openregister | wc -l` — **0 means broken even though the dir exists**.

**Recurring `needsDbUpgrade`/503 (orthogonal):** many pre-installed apps carry WIP `info.xml` versions > their DB `installed_version` (procest, pipelinq, shillinq, softwarecatalog…). Any time the full app set is (re)exposed, NC wants an upgrade → 503. `occ upgrade` reconciles them (slow: runs repair steps across all apps + OR magic-table repairs). dev-up.sh runs it only when needed.

**Root-owned custom_apps → /settings/apps 500 (seen 2026-07-10):** when Docker (re)creates the `custom_apps` mount-parent dir it's owned `root:root`, so www-data has no writable apps path and the appstore app 500s (`Cannot write into "apps" directory`, Installer.php:142). Fix: `docker exec nextcloud chown www-data:www-data /var/www/html/custom_apps` (NON-recursive — per-app bind mounts keep host ownership). ✅ Permanently healed by dev-up.sh since .github PR #66 (chown step runs after mounts settle).

**Two-disk gotcha:** `/dev/sdd` (WSL2 Ubuntu distro rootfs, 93% full) holds the app checkouts + ~17 GB node_modules — separate from the **Docker volume VHDX** that holds `/var/www/html`. Truncating `nextcloud.log` (was **44 GB** — DEBUG-loglevel balloon, see [[nc-debug-loglevel-disk-blowout]]) frees the Docker VHDX, NOT `/dev/sdd`. Set `occ log:manage --level warning` to stop recurrence. Compose project name = **`openregister`**; recreate with `docker compose -p openregister -f .github/docker-compose.yml up -d`.
