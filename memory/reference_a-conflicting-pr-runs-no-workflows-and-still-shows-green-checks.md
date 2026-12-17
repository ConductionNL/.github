---
name: a-conflicting-pr-runs-no-workflows-and-still-shows-green-checks
description: "A PR whose base moved becomes CONFLICTING, GitHub then runs ZERO pull_request workflows, and the 4 push/dynamic checks still pass so it reads as green"
metadata:
  node_type: memory
  type: reference
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T04:47:12.101Z
  hub: hub_ci-run-state
  visibility: public
---

**GitHub runs NO `pull_request` workflows while a PR is `CONFLICTING`**, because it
cannot compute the merge commit they run against. It reports this nowhere. The
checks that DO run come from other events and pass regardless.

Measured on dossiq#1791, 2026-09-03. Four checks green, zero red:

```
Analyze (actions)              pass   <- CodeQL, `dynamic` event
Analyze (javascript-typescript) pass
CodeQL                          pass
Conflict markers and PHP syntax pass   <- Merge Hygiene, `push` event
```

The full suite is **49 checks**. Forty-five never started. On any dashboard, and
to `gh pr checks`, this is indistinguishable from a pass.

**This fired twice on the same PR in one evening**, because `development` was
merged into four times while the PR was open. Each merge silently reverted the PR
to CONFLICTING, so a push that looked verified had run nothing.

🔑 **Never read "no failing checks" as "checks passed". Count them.** A dossiq PR
has 49; anything near 4 means the quality workflow never ran.

```
gh pr view <n> --json mergeable,mergeStateStatus     # MERGEABLE / CONFLICTING
gh pr checks <n> | wc -l                             # 49 vs 4
```

`mergeStateStatus: BLOCKED` with `mergeable: MERGEABLE` is fine, that is only
awaiting review. `DIRTY` + `CONFLICTING` is the dead state.

The fix is to merge the base in and push; the workflows then fire on their own.

This matters MORE under admin-merge (see [[local-testing-and-admin-merge]]):
a green-looking PR may have run nothing at all, and `--admin` will merge it anyway.

Related: [[a-green-development-may-simply-not-have-run]],
[[hub_ci-lies]], [[check-for-a-parallel-fix-before-building-one]].

## Third occurrence, 2026-09-05 (decidiq #1174)

4 checks against the usual 42+7. Caught by COUNTING, before merging on the green.

🔑 **Resolving it: re-apply, do not hand-merge.** One conflict was a 220-line seed
block against nothing, because `development` had re-sorted the same file's keys in
a parallel rename. Taking `origin/development`'s copy of the file and re-running
the branch's own transformation on it is exact by construction; hand-merging 220
lines is not, and a wrong line there is invisible.

🔑 Where both sides ADD at one anchor (a repair step, a menu relocation), both are
usually real and independent work. Keep both; the merge only lost the separator.

🔑 `mergeable` stays `CONFLICTING` for a while after the fix is pushed. Wait for it
to flip rather than concluding the fix failed — and confirm locally first with
`git merge-tree $(git merge-base HEAD origin/development) HEAD origin/development`.

