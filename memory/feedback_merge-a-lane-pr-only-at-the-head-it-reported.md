---
name: merge-a-lane-pr-only-at-the-head-it-reported
description: "Three times in the 26-28 Oct 2026 screens run I merged a lane's PR while the lane was still pushing to it, so its later commits never reached development; merge pinned to the head SHA the lane reported and let later commits go in a new PR."
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- portaliq #1718: squash-merged, then the lane's coordinate fix landed on the branch and sat unmerged (needed #1721).
- design-system #528: merged before its second commit was pushed; the Statussen facts never reached main (re-landed as #538).
- pipelinq #2594: the data lane added the cash-register audit rows after I merged; they needed #2597.
- Stacked data PRs built on a squash-merged base conflicted every time; data lanes now branch each PR directly from development.
**Why:** a "ready" report and a merge can cross while the lane keeps working; GitHub merges whatever head is there, and a squash hides the gap.
**How to apply:** merge with `gh pr merge --match-head-commit <sha-from-the-lane-report>` (or the API with `sha`); if the head moved, ask the lane before merging. Tell lanes: after reporting ready, new commits go to a new branch and PR.

Related: [[the-merged-pr-head-sha-settles-a-squash-merged-branch]] [[a-users-permission-to-the-coordinator-does-not-transfer-to-a-lane]]
