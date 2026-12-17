---
name: judging-whether-a-branch-is-really-unmerged
description: "Four ways a branch LOOKS like unmerged orphan WIP and isn't — squash merges, wrong base, local-only branches, closed PRs; 198 of 252 were false positives"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-04T08:35:03.351Z
  hub: hub_git-safety
  visibility: public
---

Triaging "unmerged WIP" across the fleet on 2026-08-04, **252 worktree branches looked
outstanding. 198 were not.** Every failure mode was mine, and each is silent.

## 1. 🔑🔥 A SQUASH-merged branch tip is NEVER an ancestor of its base

`git merge-base --is-ancestor $tip origin/development` is the obvious test and it is **wrong for
this fleet**, which squash-merges everything. The squash commit is a *new* sha with no parent
link to the branch. **198 of 252 "unmerged" branches were already merged.**

✅ The reliable test is the **merged PR head branch**:
```
gh pr list --repo <o>/<r> --state merged --limit 400 --json headRefName --jq '.[].headRefName'
```
and match the branch name against that set.

## 2. ⚠️ "ahead of X" measures MERGE-BASE PROXIMITY, not where the branch was CREATED

I read `fix/setup-wizard-respects-completed` as *"141 ahead of development but only 1 ahead of
`feat/vue-3`, therefore based on feat/vue-3"*. **False** — it was created from `origin/beta`.
A low ahead-count only means the two share a recent merge base.

✅ The actual creation point is in the **branch reflog**: `git reflog show <branch> | tail -1`
→ `branch: Created from origin/beta`.

## 3. ⚠️ A local branch may not exist on origin at all

**3 of 5** nc-vue "orphans" were local-only, never pushed — so there was nothing to land and
nothing at risk. Check `git ls-remote --heads origin <branch>` first, **positive-controlling the
call** with a branch you know exists (otherwise an empty result is indistinguishable from a
broken invocation).

## 4. ⚠️ "No open PR" ≠ "no PR ever"

Two branches I called orphans had **closed** PRs — one explicitly commented *"Superseded by
#579, which landed the identical fix."* Querying only `--state open` manufactures orphans.
Query `--state all`, and **read the closing comment** — it usually names the replacement.

## What to do instead

Diff against the **merge base**, not the tip, and ask *what content here is absent from the
target* — not *is this sha reachable*. Nearly every one of these branches was already landed,
obsolete, or superseded; the honest outcome of a WIP sweep is mostly **deletions and no-ops**,
not merges. Reporting "36 orphans" without these four checks would have been a fabricated
backlog — and acting on it would have re-landed dead code.

⚠️ A branch can also be **correctly unmergeable to `development`**: nc-vue's `feat/vue-3` is a
long-lived lineage branch, and deliberate throwaway probes (`ci/*-diagnostic`,
`*-truncation-control`, `DO NOT MERGE` negative controls) exist to be run, not merged. Read the
title before assuming a branch wants landing.

See also [[spec-wording-a-noop-satisfies]] (absence claims) ·
[[parallel-agent-worktrees]] · [[ncvue-vue3-lineage-and-new-component-gates]].
