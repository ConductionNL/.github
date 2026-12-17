---
name: a-crashed-occ-upgrade-leaves-custom-apps-disabled
description: "After occ upgrade runs that crashed mid-way, :8080 reported needsDbUpgrade false and every installed_version matched info.xml, yet only 50 of 76 apps were enabled; count the enabled app list, not status.php"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 8db13154-ba3f-4618-9f72-4f083b089fd8.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

On 2026-10-11 three `occ upgrade` runs on :8080 died with WSL (stuck at the shillinq repair step). Afterwards:
- maintenance mode was still on from the crashed run, and a new `occ upgrade` refused to start until `occ maintenance:mode --off`;
- `status.php` said `needsDbUpgrade: false`, and every custom app's `installed_version` matched its `info.xml`;
- but only 50 apps were enabled, where there had been 76. The crashed runs had switched custom apps off.

The mounts were fine (35 sources with info.xml), so this is a different failure from the empty-mount one.

**How to apply:** after any crashed or killed upgrade, verify against the enabled app list (`occ app:list`, compare the enabled count with the last known good, 76 on 2026-10-11) and re-enable what is missing; `.github/dev-up.sh` has a re-enable step. Only call :8080 healthy when maintenance is off, no upgrade is pending AND the enabled count is back.

Related: [[occ-upgrade-killed-leaves-maintenance-mode-on]], [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]], [[devenv-custom-apps-mount-desync-fix]], [[parallel-du-over-home-crashed-wsl]]

**23 Oct 2026, during an update window that pulled 14+ apps to development:** :8080 flipped to "update required" mid-window because one app's version had already moved while the window's own `occ upgrade` waited behind a slow build; it was fine after `occ upgrade` with appstoreenabled=false. Later keepiq crashed `occ upgrade` and left maintenance mode on. The cause was not keepiq's code: its files were half old and half new while the pull was still writing them, and the upgrade read that mix. **How to apply:** in a multi-app pull window, run `occ upgrade` straight after each app moves (shortest outage, no half-written app read), turn maintenance off after a crashed upgrade, and switch off only the app that crashes until it is checked.
