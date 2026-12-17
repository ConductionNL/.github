---
name: two-prs-that-merge-cleanly-can-still-break-together
description: "A clean git merge of two sibling PRs proves nothing about their tests: run the touched tests on the siblings merged together, and read the no-op control before trusting any killed mutant"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

6 Nov 2026, lane RV-G: openregister #6010 and #6015 both stack on #5946 and `git merge-tree` showed no conflict. #6010's new test built `SchemaGenerator` with two arguments, #6015 made a third required, so 6 tests died with ArgumentCountError on the combined tree only. Each PR was green alone.

The same round showed the second trap: with that red baseline every mutant read KILLED, and the no-op control died too. Those results were void and had to be rerun on a green baseline.

Rule: for sibling PRs on one base, run the touched tests on the siblings merged together before listing them. Run the baseline first, and read the control line before any KILLED line.

Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]]
