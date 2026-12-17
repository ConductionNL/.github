---
name: the-merged-pr-head-sha-settles-a-squash-merged-branch
description: "A squash-merged branch looks permanently unmerged to `git cherry`, so patch-equivalence UNDER-reports safety. The cheap decisive test is the merged PR's headRefOid vs the local tip — it settled 200 of 254 ambiguous branches in one pass."
metadata:
  node_type: memory
  type: reference
  originSessionId: 665d8963-ec5e-441c-a3cd-88ca88920f25
  modified: 2026-08-29T09:27:03.507Z
  hub: hub_ci-stale-world
  visibility: public
---

⚠️🔥 **`git cherry` cannot see a squash merge, so it reports a fully-merged
branch as having N new commits — forever.** A squash collapses N commits into
one with a different patch-id; none of the N ever matches.

That makes patch-equivalence a ONE-WAY instrument: `cherry` saying *zero new
commits* proves merged, but `cherry` saying *N new* proves nothing at all.

**The decisive second test is the PR's own head SHA:**

```bash
gh pr list --repo "$slug" --state merged --limit 3000 \
   --json headRefName,number,headRefOid > prs.json
# branch is safe iff its local tip still equals the merged PR's headRefOid
```

If the local tip equals `headRefOid`, nothing was committed locally after the
PR was merged — safe regardless of what `cherry` claims. If it differs, there
are genuine local-only commits.

**Measured 2026-08-29** over 1,084 orphan local branches (no remote
counterpart) across 30 fleet repos:

| test | verdict |
|---|---|
| `cherry` == 0 | 777 provably merged |
| tip == merged PR `headRefOid` | +200 more, of 254 `cherry` called ambiguous |
| tip diverged | 54 with real local-only commits |

So `cherry` alone would have left 254 branches unresolved; the head-SHA test
resolved 200 of them (79%) with one API call per repo. This is cheaper and
sharper than the per-file `git log -1 --format=%cs` tree comparison recorded in
[[fleet-branch-consolidation-2026-07-10]].

**How to apply:** when culling stale local branches, run cherry FIRST (free,
local, proves the majority), then the head-SHA test on whatever it leaves
ambiguous, and only hand-review the remainder. Before deleting anything, push
survivors to `backup/<date>/<branch>` on origin and record `repo<TAB>branch<TAB>sha`
to a file — deletion then costs nothing even if the classification was wrong.

Related: [[check-for-a-parallel-fix-before-building-one]] — the
local-only commits on diverged branches are usually another session's work.
