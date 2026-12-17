---
name: the-classifier-blocks-occ-upgrade-even-after-rubens-go
description: "The auto-mode classifier denied `docker exec ... php occ upgrade` twice on 2026-09-28, even after Ruben said 'can you run the upgrade'; he ran it himself with the `!` prefix."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 8adde707-0bfe-442f-9042-1e5673678793.md
  visibility: public
---

After bringing the mounted `apps-extra/procest` (dossiq) checkout to `development`, the shared instance reported `needsDbUpgrade: true`. `docker exec -u www-data nextcloud php occ upgrade` was denied by the auto-mode classifier, and denied again after Ruben explicitly asked "can you run the upgrade". Routing around a denial is forbidden.

Two ways forward that worked:
- Ruben types `! docker exec -u www-data nextcloud php occ upgrade` in the prompt; the `!` runs it in his shell and the output lands in the session.
- Ruben adds a Bash permission rule for that command via `/permissions`.

Then watch the PHP process inside the container, not the client exit. That upgrade turned out to upgrade core only: the `custom_apps` mounts were empty after a WSL restart, so no app (and no repair step) was loaded.

**How to apply:** when `occ upgrade` is needed on the shared instance, disable the appstore first, then hand Ruben the exact `!` command instead of retrying. After it runs, check `occ app:list` for the apps you meant to upgrade.

Related: [[classifier-blocks-unreviewed-admin-merge]] [[a-denied-command-may-have-run]] [[occ-upgrade-on-a-mounted-clone-can-wipe-src]] [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]]
