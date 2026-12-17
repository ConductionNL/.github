---
name: land-many-prs-with-a-merge-train
description: Landing 20+ PRs that bump shared version files one by one makes every remaining PR conflict; build one integration train instead (11 Oct 2026, dossiq#3718)
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

Serial admin-merging of ~25 dossiq PRs failed: after each merge the rest went CONFLICTING again (register version, schema digests, info.xml repair steps, debt baseline, catch ceiling). Two rounds landed only 7 and 9.

What worked: one branch `train/<date>` from development, `git merge --no-ff origin/<head>` of each READY PR's REAL head (never squash or cherry-pick), resolve the shared files once (register = highest+1, regenerate digests once, keep every repair step without duplicates, ceiling = entry count, let the debt ratchet tighten), run the full suite once, open ONE PR, admin-merge it. GitHub marked all 22 included PRs MERGED automatically because their heads became ancestors of development.

Gotchas seen: the train's CI found risky tests (missing `@uses`) and a now-lower debt baseline that individual PR runs had masked; development moving during the build needs one more merge; don't let two agents (or agent + coordinator) work the train worktree at once (see [[a-lane-notification-saying-no-live-children-does-not-mean-its-helpers-are-dead]]). Related: [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]].

- Trap (12 Oct 2026, dossiq train 3 #3809): a PR merged into the train and then reverted with `git revert -m 1` inside the same train still shows MERGED, but its content is not on development. Comment on the PR, and bring it back with a revert-of-the-revert PR (#3829 for #3774).
- A PR whose head has nothing ahead of development can show "open" for a while after landing.
- Set `pcov.directory` to the app's lib/, or local runs miss the risky tests CI flags.
