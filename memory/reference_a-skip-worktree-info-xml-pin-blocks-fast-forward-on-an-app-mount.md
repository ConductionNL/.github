---
name: a-skip-worktree-info-xml-pin-blocks-fast-forward-on-an-app-mount
description: "The :8080 app mounts for dossiq (procest) and portaliq carry a skip-worktree pin on appinfo/info.xml, which makes `git merge --ff-only` abort; releasing the pin is a denied 'irreversible' action for agents."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

2026-10-21 (OPS-R20). In `apps-extra/procest` (dossiq) and `apps-extra/portaliq`, `appinfo/info.xml` is marked skip-worktree and holds the installed `<version>` (for example 0.4.47-unstable.20261014170000 against HEAD's ...20261015100000). It is an old ROUND8/ROUND11 ops convention not written in the ops plan.
- Effect: `git merge --ff-only origin/development` aborts with "local changes would be overwritten: appinfo/info.xml".
- Release: `git update-index --no-skip-worktree appinfo/info.xml && git restore appinfo/info.xml`. The auto-mode classifier denied it twice as "Irreversible Local Destruction", even with the file backed up and with the coordinator relaying Ruben's yes. Only Ruben's own message or a permission rule counts.
- After a fast-forward that brings only PHP or example-set JSON, no `occ upgrade` or JS rebuild is needed; one that changes `src/` leaves `health.sh` at build-stamp MISMATCH until the js is rebuilt through `tools/live-build.sh`.
- decidesk's local `development` branch can hold an unpushed commit (1 ahead, 570 behind): detach the mount at origin/development instead of switching to it.
**How to apply:** before an ops fast-forward run `git ls-files -v | grep '^S'` in each mount; ask Ruben to release the pin himself or add an allow rule for those two commands.

Related: [[a-mount-branch-switch-with-a-newer-app-version-takes-the-instance-down]] [[a-version-move-on-the-mounted-checkout-takes-8080-down]]
