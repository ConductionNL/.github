---
name: closing-keywords-do-not-close-issues-on-a-merge-into-development
description: "GitHub only auto-closes issues named by `Fixes #N` / `Closes #N` when the PR merges into the repo's DEFAULT branch, so fleet PRs merged into development leave every linked issue open."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  harvested_from: 04fa8868-461a-4079-b45e-0ed8f9674db5.md
  visibility: public
---

2026-10-02/04, keepiq "fix every issue" programme (~60 PRs into `development`): after each merge the issues named in the PR body stayed open. The fleet's default branch is `main`, and closing keywords only fire on a merge into the default branch. Every issue was closed by hand with `gh issue close <n> --comment "<what landed, PR, sha>"`.

**How to apply:** after merging a fleet PR into `development`, close its issues yourself, with a comment naming the PR and what is still owed. Do not count an issue as closed because the PR body said `Fixes`. When an issue is only partly done, write `Refs #N` and comment what remains.

Related: [[build-means-implement-not-file-issues]] [[local-verify-then-admin-merge]]
