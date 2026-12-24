---
name: admin-merge-when-every-red-is-inherited
description: Ruben 9 Oct 2026 (decision 125): the coordinator may admin-merge a PR whose every red check is also red on development, with local checks green
metadata:
  type: feedback
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---
The coordinator may `gh pr merge --admin` a PR when every red CI check is also red on development's own latest push run (inherited) and the local checks are green. Name the inherited reds in the merge log. Lanes and CI agents still never merge.

**Why:** on 9 Oct the classifier refused my admin merge of four test-only dossiq PRs whose only reds (gate-23, debt ratchet) were red on development too; Ruben answered "You may admin-merge" through AskUserQuestion.

**How to apply:** verify the inherited claim yourself first (compare the failing job names with development's push run; diff touches only files that cannot cause the red). Related: [[local-verify-then-admin-merge]], [[classifier-blocks-unreviewed-admin-merge]].

- 2026-11-04 harvest (session 2c393fa6, 26 Oct 2026): comparing job names is not enough for Hydra Gates, because one red job holds many gates. On launchpad #885 every failing job was also red on development, yet gate-16 (spec coverage) was new and six methods really lacked `@spec`; only gate-23 was inherited. Compare the failing GATES between both runs, and test names for test jobs.

- 29 Oct 2026: a red "Security (npm)" or CodeQL check is never just "inherited". I had merged past pipelinq's failing Security (npm) for days as development-red; Ruben then asked whether the advisory on #2673 was fixed. It was not: CodeQL alert #48 (prototype pollution in a test helper copied into 10 files) and two critical DOMPurify Dependabot advisories were open. A dedicated SEC lane per repo fixed them (pipelinq #2758, dossiq #4748). **How to apply:** an inherited security red still means live alerts; open a security lane for it the first time you see it, instead of merging past it again.
