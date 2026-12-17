---
name: a-commit-pushed-to-an-already-merged-pr-branch-lands-nowhere
description: "A lane pushed a defect fix to a PR branch after the coordinator had merged that PR; GitHub shows the PR MERGED and the fix is on no base branch. Check `compare development...<sha>` after every late push."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

2026-10-04, build-all programme, openregister #4298. The lane marked the PR READY at head 19111b0a; I landed it. Through a later PR's Newman run the lane then found a real defect in it (kept unique constraints made a soft DELETE of a duplicate-key record answer 500), fixed it in ec61ea64 and pushed that to the SAME branch. The PR page still read MERGED, the lane's hand-back listed the PR as "not ready: CI on this head is unread", and `development` carried the defect with no fix.

🔑 **A merged PR's branch is dead.** A push to it changes nothing on the base. After a hand-back, for every PR I already landed whose head in the report differs from the head I merged: `gh api repos/<o>/<r>/compare/development...<sha> --jq .ahead_by`; anything above 0 is a fix that landed nowhere and needs its own PR.
🔑 **Tell lanes in the brief:** when the coordinator says a PR has landed, never push to its branch again; cut a new branch from origin/development.
🔑 A READY line means "the lane believes it is done". A later PR's integration run can still find a defect in it, so a stack's lower PR is only proven when the PR above it has run Newman.

Related: [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]], [[a-bug-that-lives-between-two-components-passes-both-unit-tests]].
