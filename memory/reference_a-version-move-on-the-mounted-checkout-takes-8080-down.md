---
name: a-version-move-on-the-mounted-checkout-takes-8080-down
description: Committing an appinfo <version> bump on a branch that is checked out in a mounted app dir makes the instance demand occ upgrade (503); keep version moves off the mount.
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---
11 Oct 2026, lane R: a shillinq schema PR moved `<version>` in appinfo/info.xml (register fragment change, RegisterVersionMovesAppVersion guard). The branch was checked out in the mounted `apps-extra/shillinq`, so :8080 went to 503 with needsDbUpgrade=true. The shillinq upgrade step had crashed WSL three times that day, so nobody could just run `occ upgrade`.

Fix: switch the mount to a branch whose info.xml version equals the installed one, then check `occ status` shows needsDbUpgrade: false.

Rule: do version-moving PRs (schema / register changes) in a separate clone or worktree, never on the mounted checkout. Base the mounted design branch on development without the version move. Related: [occ-upgrade-wipes-src](reference_occ-upgrade-on-a-mounted-clone-can-wipe-src.md).
