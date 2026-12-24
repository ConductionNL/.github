---
name: a-failed-cd-runs-the-rest-in-the-wrong-repo
description: A cd to a deleted clone failed, and the rest of the command merged development into ANOTHER session's shared checkout; `set -e` did not stop it either
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

2026-09-25. `cd ~/memcap-work/portaliq-kpi-cards && [guard] && git status; git fetch && git merge origin/development`. The clone had been deleted in a disk cleanup two days earlier, so `cd` failed, the `&&` part was skipped, and everything after the `;` ran in my CURRENT directory: the shared `apps-extra/portaliq` checkout, on another session's branch (#663). The merge stopped on a conflict, so `git merge --abort` restored it (HEAD = remote, clean, no stash). A clean merge would have committed onto another session's branch.

Then, same day: a command with `set -e` at the top still ran its later steps after a failed `cd` (the harness wraps commands in `eval`, where `set -e` does not reliably apply). Harmless only because the cwd was not a repo.

🔑 **Chain EVERY step with `&&`. One `;` after a guard throws the guard away.** Never rely on `set -e` in this shell.
🔑 **Clones in `~/memcap-work` do not survive: check `ls -d` before reusing one across days.**
🔑 A shared checkout must never be the shell's cwd while you run git in other clones: `cd` somewhere neutral first.

Related: [[git-add--a-committed-the-workspace-superrepo]] (same class: the command ran in a directory other than the one intended), [[two-agents-in-one-checkout-corrupt-each-others-runs]].
