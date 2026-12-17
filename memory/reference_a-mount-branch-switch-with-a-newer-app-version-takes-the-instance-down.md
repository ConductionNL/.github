---
name: a-mount-branch-switch-with-a-newer-app-version-takes-the-instance-down
description: Checking out a branch on a :8080 app mount whose info.xml version differs from installed_version makes Nextcloud answer 503 to every session until upgraded or reverted
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

05 Oct 2026, Zuiddrecht programme. I checked out a one-file CSS PR branch on the `nldesign` (thematiq) mount to live-check it. The branch was cut from a newer development, so `appinfo/info.xml` read 1.2.21 while the instance had 1.2.19 installed. Nextcloud set `needsDbUpgrade: true` and answered 503 on every page for about 15 minutes, for every session sharing :8080. My own browser check timing out on the login field was the only signal; `status.php` still said `maintenance: false`.

**Why:** Nextcloud compares each enabled app's info.xml version with `installed_version` on every request; any mismatch blocks the whole instance, not only that app.

**How to apply:** before switching a mount's branch, compare `grep -m1 '<version>' appinfo/info.xml` on the target with `occ config:app:get <id> installed_version`. Same version: switch freely. Different: either swap only the changed files (`git checkout <branch> -- <file>`, restore with `git checkout HEAD -- <file>`), or plan an `occ upgrade` (see [[occ-upgrade-on-a-mounted-clone-can-wipe-src]]). After any switch, read `needsDbUpgrade` in status.php, not just the HTTP code. Related: [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]].
