---
name: empty-credential-helper-silent-push-failure
description: "nextcloud-vue's LOCAL git config sets credential.helper to an EMPTY value, which per git semantics RESETS the helper list and wipes the global `store` helper — every push fails, and a push that never happened looks like a push that did until you re-fetch."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-04T12:14:06.749Z
  hub: hub_git-safety
  visibility: public
---

2026-08-04, bringing 21 stale PRs up to date across 38 repos.

🔑 **`nextcloud-vue`'s LOCAL `.git/config` sets `credential.helper` to an EMPTY
value.** Per git semantics an empty `credential.helper` **resets the helper
list**, discarding the global `store` helper. Every push to that repo fails with
`could not read Username`.

**Why it cost time rather than merely failing:** the first push *silently did not
happen*. It was caught only by **re-fetching and seeing `behind` still at 576** —
not by the push command's own output. A push that never happened and a push that
succeeded are the same shape to anything that does not re-read the remote.

**How to apply:** after any push you depend on, **verify against the remote**
(`git fetch` then compare, or `gh pr view --json headRefOid`). "The command did
not error" is not evidence a push landed — same rule as
[[gh-pr-merge-delete-branch-closes-on-rejection]] and
[[admin-merge-skips-ci-breaks-tests]]. Fix at source by removing the
empty local `credential.helper`; do **not** silently rewrite another repo's
config mid-task — use a one-shot credential and report it.

⚠️ **Same session, a second instrument-is-broken finding:** `git merge-tree
--write-tree` **does not exist in git 2.25.1**. The usage error made a
conflict-probe report `CONFLICT` **uniformly for every repo**. It was caught only
because the output was *implausibly identical* across repos, then rewritten
against old-form `merge-tree` and validated with a positive **and** negative
control (2 hunks on a known-conflicting case, 0 on a known-clean one) before any
result was trusted.

🔑 **A tool that is absent or misused fails into a CONSTANT answer, and a constant
answer looks like a finding.** Uniformity across independent inputs is the tell —
if every repo returns the same verdict, suspect the instrument before the
subject. Same family as
[[phpmd-baseline-autodiscovered-self-comparing-test]].

Related: [[no-destructive-git]], [[judging-whether-a-branch-is-really-unmerged]].
