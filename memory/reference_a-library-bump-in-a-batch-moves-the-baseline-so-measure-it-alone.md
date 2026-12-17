---
name: a-library-bump-in-a-batch-moves-the-baseline-so-measure-it-alone
description: "When a combined batch that also bumps a dependency measures slightly worse on several boards, measure development plus only the dependency bump as a control; on 18 Oct 2026 nextcloud-vue 2.99 alone moved six of seven dossiq boards, and each branch kept exactly its own improvement."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Dossiq batch 3 (#4079, 18 Oct 2026) carried 22 builder branches plus the move to nextcloud-vue 2.99. Seven boards measured slightly worse on the combined branch than on their own branches, and the PR was held.
- **Control:** the measuring lane built development with only the 2.99 update and measured those seven boards. On six, the update alone moved development's number by the same amount; each branch kept exactly the improvement it showed alone. The batch was merged.
- **Rule after a bump:** the old baselines no longer count; take a fresh development baseline on the new version before judging the next batch. Measurements taken on the previous version still count for boards the bump does not change; re-shoot only the boards that change.
**How to apply:** before blaming branches for a drift inside a batch, separate the dependency bump from the branches with a base-plus-bump control.

Related: [[the-instrument-answers-about-something-adjacent]] [[screens-match-count-reads-only-the-newest-row]]
