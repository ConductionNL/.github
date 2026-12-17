---
name: a-branch-cut-from-origin-development-tracks-it-and-the-push-is-refused
description: "2026-09-26: `git checkout -b X origin/development` sets X's upstream to origin/development, and the harness classifier then refuses `git push -u origin X` ('[Remote Repoint]', once read as '[Data Exfiltration]'). Two lanes lost their push; one found the fix: `git branch --unset-upstream` or cut with `--no-track`."
metadata:
  node_type: memory
  type: reference
  originSessionId: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f
  modified: 2026-09-26T11:18:17.488Z
  hub: hub_git-safety
  visibility: public
---

**What happened.** In the learniq build (13 lanes, each a fresh clone from a local checkout), lane fq-hq had two fully verified branches refused at `git push` with a permission denial labelled data exfiltration, and lane lq-contracts hit the same refusal twice, labelled remote repoint. lq-contracts reproduced it: the branch had been created with `git checkout -b <branch> origin/development`, which makes `origin/development` the upstream, so a `push -u` reads to the classifier as pushing at a protected branch. `git branch --unset-upstream` (or creating the branch with `--no-track`) cleared it both times, and the pushes went through with the same command.

**Why it matters.** The denial text tells the agent not to pursue the same outcome, so a well-behaved lane stops and hands the branch back unpushed, and the orchestrator must not push on its behalf (permission laundering). Two verified branches sat unpushed for hours over a tracking ref. The fix is named by the denial ("repoint"), and doing it is exactly the "first-hand fix that clears the denial" the rule allows.

**How to apply.** In every lane setup script: `git checkout --no-track -b "$BR" origin/development`. If a lane reports a push denied as repoint or exfiltration, have it print `git rev-parse --abbrev-ref @{upstream}` first; if that says `origin/development`, unset it and push normally. Related: [[a-quiet-push-with-no-upstream-does-nothing]] (the opposite failure: verify with `git ls-remote origin <branch>` after the push).

Addendum (c16bbb9a, lane fq-hq 2026-09-26): `git branch --unset-upstream` only helps BEFORE a denial. After the push was denied as "[Data Exfiltration]", the unset-upstream itself was refused as "[Auto-Mode Bypass]" (read as routing around the denial). Put `--no-track` in the lane setup script up front; once denied, only Ruben pushes or grants permission himself.
