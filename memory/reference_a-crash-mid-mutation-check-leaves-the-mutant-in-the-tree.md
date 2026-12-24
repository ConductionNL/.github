---
name: a-crash-mid-mutation-check-leaves-the-mutant-in-the-tree
description: "A WSL crash or session kill during a mutation check leaves the deliberate break in the working tree, and a resumed lane can commit it; restore every mutation from a backup and diff against HEAD before committing"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  harvested_from: 55a83829-5d57-4ef5-a70c-b3bf17e916df.md
  visibility: public
---

2026-10-02, portaliq form-polish lane (single-option preselect, later portaliq#1080). WSL crashed in the middle of the lane's mutation check. On recovery, portaliq's form code still carried the planted break: both "is this field required?" checks had been replaced by `false`. The committed version was correct, so the file was restored from HEAD; nothing broken was pushed. Had the lane been resumed with "review and commit your uncommitted work", that review would have seen a plausible one-line change and committed the mutant.

Before merging the lane's PR the coordinator also checked that no mutation had reached the PR diff.

**How to apply:**
- Mutation helpers copy the file to a backup before planting and restore it in a `trap`/`finally`, so a kill still restores.
- After any crash or session limit, a lane that was mid-mutation compares every dirty file against HEAD and against its own task list before committing; an unexplained `false`, `return`, or deleted guard is the mutant.
- Put this in the resume brief, next to the rule that an emptied file is a truncated write.

Related: [[a-mutation-that-reddens-the-setup-line-proves-nothing]] [[a-rate-limit-kills-subagents-mid-task]]
