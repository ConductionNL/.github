---
name: a-lane-refused-by-the-classifier-stacks-or-records-and-continues
description: "When the auto-mode classifier refuses a lane's admin merge or long compound git command, the lane does not retry or stop: it stacks the next PR on the previous head, or records branch-head evidence, and continues"
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

28-29 Sep 2026: lanes on integriq, filinq, shillinq and humaniq were refused `gh pr merge --admin`; stacks grew to 35/19/10/7 PRs with the merge order in STATE.md. portaliq lane 7 and decidiq lane 6 were refused a compound "fetch + tree compare + detach" and the post-merge suite.

Brief addendum: the branch-head suite counts as post-merge evidence when the PR's base was the tip of development (proved with `git diff`); short single-purpose git commands pass.

**Why:** retrying or rewording a refused action is a bypass, and a stopped lane idles its slot.
**How to apply:** put both rules in every lane brief. A tall stack slows every check and lets one red PR block the rest, so tell Ruben the merge order early; only his word naming the stack lets the coordinator land it.

Related: [[a-refusal-given-to-a-lane-binds-the-coordinator-too]], [[build-all-programme]]
