---
name: read-tree-with-a-stale-ref-silently-reverts-every-untouched-file
description: "Building a commit with `git read-tree <ref>` + `commit-tree -p <ref>` reverted another PR entirely, because the ref moved between the two calls; the branch diff and 3 green CI runs all looked clean."
metadata:
  node_type: memory
  type: reference
  originSessionId: b3c9d1a2-a675-46ac-9a2d-3c69d51795c7
  modified: 2026-09-03T11:46:41.994Z
  hub: hub_git-safety
  visibility: public
---

**`git read-tree origin/development` + `git commit-tree -p origin/development` is NOT atomic. If the ref moves between them, the commit's TREE is an old snapshot while its PARENT is the new tip, and git reads every file you did not touch as a deletion.**

2026-09-03, nextcloud-vue. A docs-only PR (#945) merged to `development` and silently reverted PR #944 in full: a 448-line spec, 3 openspec artefacts, 117 lines of `CnDetailPage.md`, 118 lines of `CnDetailPage.vue`, and a generated partial. Restored by #953.

I used plumbing deliberately and for a good reason: a parallel session had uncommitted work in the same shared checkout, so I could not switch branches or stage from the working tree. The technique is right. The bug is using a **ref name** twice and assuming it resolves identically.

**Why nothing caught it. All three instruments were reassuring and all three were blind:**

1. **`git diff <parent> <branch>` showed only my intended files.** It cannot show the problem: the parent IS the stale tree's recorded parent, so the branch is internally consistent with it. The diff that exposes it is **`git diff <merge>^1 <merge>`**, the merge's delta against the base, which only exists after merging.
2. **CI was green 3 times, including 116/116 Playwright.** CI tests the branch. The branch is simply an older tree plus docs, which builds and passes perfectly.
3. **`gh pr view --json mergeable` said MERGEABLE.** There is no conflict. Git is doing exactly what it was told.

🔑 **Pin the SHA, never the ref name:**

```sh
BASE=$(git rev-parse origin/development)   # resolve ONCE
git read-tree "$BASE"
git commit-tree $TREE -p "$BASE"
```

🔑 **Before merging any plumbing-built branch, diff it against the base, not against its parent:**

```sh
git fetch origin development
git diff --name-status $(git merge-base origin/development HEAD)..origin/development   # what base gained
git diff --name-status origin/development HEAD | grep '^D'                             # what you would delete
```

A deletion you did not intend means a stale tree. Cheap to run, and it is the only check that sees this.

⚠️ **The blast radius is every file in the repo**, not just the ones near your change. Scope your review to deletions across the WHOLE tree; my filter for "not docs/, not workflows" nearly missed a 7th reverted file (`docs/components/_generated/CnDetailPage.md`) because it happened to sit under `docs/`.

⚠️ **A second-order symptom:** the stale `CnDetailPage.vue` also made an unrelated e2e spec (`flow-ports-and-lines`) fail in the shared Vite harness, and it passed again after the restore. An old file next to newer siblings breaks things far from itself, so do not assume a failing test in another area is unrelated.

Related: [[a-worktree-that-never-checked-out-commits-deletions]] is the same class of defect (a tree that is silently missing content commits deletions), reached by a different route. See also [[would-the-instrument-say-the-same-thing-if-it-were-broken]] and [[check-for-a-parallel-fix-before-building-one]].
