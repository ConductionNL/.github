---
name: a-revert-on-one-branch-silently-drops-the-commit-from-another
description: "A lane that reverts a commit it picked up through a merge (e.g. an integration branch it was based on) will silently undo that commit when both branches are merged into the same batch: git sees the original as already applied and keeps the revert, with no conflict (dossiq batch 6, 18 Oct 2026)"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-18T14:21:24.524Z
  visibility: public
---

Screens round 14, 18 Oct 2026. F's side-cards branch was based on integration/dq-batch-5 at 600daad5e, which still contained H's my-team commit ff513c839, later dropped from batch 5 for a failing test. To keep that commit out of its diff, F merged development and added a commit reverting ff513c839. H's fixed my-team branch (5cc961962) also contains ff513c839. Merging both into batch 6 would keep F's revert: ff513c839 is in the merge base, so only the revert counts as a change. That would silently drop my-team's manifest and spec changes, with no conflict.

**How to apply:**
- Never base a builder branch on an unmerged integration branch. Base it on development, or wait until the batch merges.
- If a lane had to revert a foreign commit, tell the integrator. After merging both branches, diff the touched files against the other branch's head. If its changes are missing, revert the revert in one commit that says why.
- "Merged cleanly" is no evidence that both sides survived.

Related: [[union-merge-register-drops-modifications]], [[two-agents-in-one-checkout-corrupt-each-others-runs]].
