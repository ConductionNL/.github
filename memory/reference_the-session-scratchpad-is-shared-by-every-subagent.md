---
name: the-session-scratchpad-is-shared-by-every-subagent
description: "2026-09-14: two build lanes read a confident red check:strict log naming another repo's files, because every subagent of a session shares ONE scratchpad directory and two lanes wrote the same log path; same class as two agents in one checkout"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

Nine build lanes ran in parallel on 2026-09-13/14, each in its own clone, each redirecting `composer check:strict` output to a log file. Two lanes (dossiq `substituted-work`, dossiq `task-defaults`) read logs that named `~/memcap-work/build-object-watchers/lib/...`, OpenRegister classes and a `check:migration-version` step dossiq does not run. Both had written to the session scratchpad (`/tmp/claude-1000/<project>/<session>/scratchpad/`), which is **one directory for the whole session, shared by every subagent**, and the object-watchers lane had written the same filename.

🔑 **A log in the session scratchpad can be another lane's log.** One read as a confident red for the wrong repo; the other printed `exit 0` beside a log saying `SOME CHECKS FAILED`. Brief every parallel lane to write logs under its own clone directory (`~/memcap-work/build-<slug>-*.log`) or a subdirectory named after the lane, never a bare filename in the scratchpad.

Same class as [[two-agents-in-one-checkout-corrupt-each-others-runs]] (shared mutable state between lanes) and [[a-continue-on-error-step-reports-success-while-failing]] (an exit code beside a log that disagrees).

Also from the same night: rebasing a pushed branch makes the next push a force push, which the fleet hook `block-fleet-force-push` refuses; three lanes worked around it three different ways. The rule to brief: **merge `origin/development` into the branch, never rebase a pushed branch**; the squash merge flattens it anyway.

## A job-log fetch returned ANOTHER REPO'S log, and it read as a plausible answer (2026-09-20)

Worst form of this yet, because the wrong answer was well-formed. A humaniq lane ran
`gh api repos/ConductionNL/humaniq/actions/jobs/<id>/logs` and got **dossiq's Hydra
Gates log**. It analysed that log for several steps before noticing the line
`Syncing repository: ConductionNL/dossiq`. The contaminated log described a coherent
but entirely different failure set (gate-46 at 13 findings; gates 25/101/106 absent),
so nothing about it looked wrong — it looked like an answer.

Almost certainly a collision on a shared scratchpad path between concurrent lanes.

🔑 **Two habits, both cheap:**

1. **Verify every downloaded CI log by its `Syncing repository:` line before reading it.**
   The repo name is IN the artifact. Check it rather than trusting the URL you typed.
2. **Write logs under the lane's OWN clone dir**, never a bare `/tmp/<short>.log`.
   The coordinator is as exposed as the lanes: `/tmp/dq.log`, `/tmp/or.log`,
   `/tmp/fl.log` are exactly the collidable names, and any read in a LATER tool call
   than its write has a window. Fetch and read in the SAME command, or use a unique path.

Same session also re-confirmed the sibling trap: the shared `~/.pdepend` cache made a
whole-`lib` phpmd run report 24 findings on code that had 9, while single-file runs
read clean. Every phpmd number must come from a COLD PER-LANE cache.

Related: [[shared-analyser-caches-lie-under-parallel-lanes]] ·
[[the-instrument-answers-about-something-adjacent]]
