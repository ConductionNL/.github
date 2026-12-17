---
name: a-pr-can-merge-while-your-fixes-are-still-on-its-branch
description: "A fleet PR was merged by another actor at an older head, taking the feature WITHOUT the four commits fixing its red checks — and closing the PR stopped `synchronize`, so no further CI ran and the branch looked idle"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-run-state
  visibility: public
---

Measured 2026-08-28 on portaliq#281. CI was red (coverage ratchet, gate-16 spec-coverage, gate-101 l10n). I pushed four commits fixing exactly those, then watched `gh pr checks` report the SAME three failures for half an hour.

**Two things were true at once and neither was visible from the check list:**

1. **The PR had already been merged** — by another actor, at head `69d402d`, which was four commits behind my branch. `development` therefore took the feature *and* its red checks, and its own Code Quality run failed on gate-101 from then on.
2. **Closing a PR stops `pull_request: synchronize`.** Every push after the merge produced only the `push`-triggered workflows (Merge Hygiene). No Code Quality run was ever created, so `gh pr checks` kept replaying the last completed run — the failing one. It reads exactly like "CI has not caught up yet".

🔑 **The tell is the run list, not the check list.** `gh api .../actions/workflows/<id>/runs?branch=<b>` shows one run per SHA; if your newest SHAs are missing from it, no CI is coming and something upstream changed.
🔑 **Check `state` before diagnosing a stuck PR** — `gh pr view <n> --json state,headRefOid`. A MERGED state with a head behind your branch is the whole explanation.
🔑 **The recovery is a follow-up PR off `development`**, not more pushes to the dead branch: the squash merge means your remaining commits are not ancestors of anything, so `git diff <merged-sha>..<your-head> | git apply` onto a fresh branch is the clean way to carry them over.

Related: [[a-merge-sweep-can-outrun-its-own-ci]], [[gh-pr-checks-says-settled-before-a-workflow-registers]], [[open-the-pr-once-at-the-end]].
