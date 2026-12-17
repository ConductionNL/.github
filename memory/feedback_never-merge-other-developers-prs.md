---
name: never-merge-other-developers-prs
description: "Ruben 8+10 Dec 2026: never merge another developer's PRs and never close an issue opened by anyone but rubenvdlinde (use Refs #n, not Fixes #n; reopen if closed)"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 8 Dec 2026: "We dont merge prs of other developers." Asked whether a lane should land SudoThijn's 16 thematiq PRs (#2694-#2715, fixing 86 of 97 review issues, 265 commits behind), he chose to leave them.

**Why:** a colleague's PR is his to land; merging it (or rebasing/updating its branch) takes the decision away from him.

**How to apply:** merge queues and sweeps skip any PR whose author is not rubenvdlinde (the sweep's author check already does this); never update, merge development into, or close another developer's PR branch; don't build competing fixes for issues his open PRs already fix. Report such PRs to Ruben instead. Closing issues (even colleagues' QA reports) needs Ruben's explicit yes per batch (he gave it for launchpad on 8 Dec).

Related: [[local-verify-then-admin-merge]]

**Extended 2026-12-10 (Ruben): never CLOSE an issue opened by someone other than rubenvdlinde either**, and reopen any we closed. Fleet runs had closed 93 such issues on 8-10 Dec (launchpad 43, openregister 40, integriq 6, dossiq 3, thematiq 1; mostly SudoThijn, WilcoLouwerse, rjzondervan); the laptop reopened them with a comment. 🔑 The trap is `Fixes #n` in a lane's PR body: it auto-closes on merge whoever opened the issue. For other people's issues lanes write `Refs #n`, comment when the fix lands, and the author closes. Rule is in APP-LANE.md (top), LANES.md rule 7 and every issues/*-FIXES.md on sig-pipeline/state. Bots' issues (github-actions, dependabot) are not covered (914 bot issues were closed on Ruben's word, 8 Dec).
