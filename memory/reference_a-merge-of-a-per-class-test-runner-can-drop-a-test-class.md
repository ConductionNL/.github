---
name: a-merge-of-a-per-class-test-runner-can-drop-a-test-class
description: Merging two lanes that both edit an e2e runner script that lists test classes one by one silently dropped one lane's class; the job stayed green
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

keepiq 2026-10-05: lane C1 rewrote `mobile/e2e/ios-run.sh` to run XCUITest classes one at a time (`run_class PairUnlockUITests`, `run_class VaultFlowsUITests`). Lane C2 had `AutofillUITests`, which the old script picked up by running the whole target. When C2 merged development (C1's script won the conflict), `AutofillUITests` was no longer listed. The "Mobile e2e / ios" job went green and I merged #1164 on it: the green proved nothing about iOS autofill, whose last fix had never passed. Lane E1 found it two PRs later (#1170).

**How to apply:** after merging two branches that both touch a test runner that ENUMERATES classes (or files, or targets), compare the list of test cases in the job LOG before and after (`grep "Test Case .* passed"`), not the job status. Before merging on a green e2e job, check that the test the PR is about appears in the log by name. Same family as [[hub_ci-lies]]: a check that did not run looks exactly like one that passed.

Same shape with a scripted resolver (nextcloud-vue #1731, Oct 2026): the lane's conflict-resolution script took its own side of the schema version-test hunk plus only development's comment lines, silently deleting the test "accepts nav.searchPlaceholder as a non-empty string" that #1713 had added in that hunk. A reviewer lane noticed it; restored in #1754 (compare test titles per commit against the current spec). Rule adopted: a resolver must stop and ask for hand resolution whenever the other side adds a test inside the conflicted hunk. Also, PR #1683's body wrongly claimed its e2e control failed on the override; its harness widget root was a plain div, so only jest proved the override. Check what a control actually failed on.
