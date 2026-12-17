---
name: dot-git-is-a-file-in-worktrees-so-d-test-skips-fetch
description: "`[ -d $repo/.git ]` is FALSE in a git worktree (.git is a FILE) — my fleet loop silently skipped fetch --prune in 5 of 8 repos and I analysed STALE refs; the giveaway was 'remote ref does not exist' on delete"
metadata:
  node_type: memory
  type: reference
  originSessionId: 0cbd7478-2474-48c0-9420-2f7069574481
  modified: 2026-08-05T17:47:10.026Z
  hub: hub_git-safety
  visibility: public
---

Hit 2026-08-05 auditing which branches still pinned an unpublished nc-vue version across 8 apps.

```bash
for a in ...; do [ -d "$a/.git" ] && git -C $a fetch origin --prune --quiet; done
```

In a **git worktree** (and in a submodule) `.git` is a **FILE** containing `gitdir: /path/...`,
not a directory. 5 of 8 checkouts here are worktrees, so the guard was false and **those repos
were never fetched or pruned**. Every subsequent conclusion for them came from remote-tracking
refs that were up to a day stale.

**Use `git -C "$a" rev-parse --git-dir` (or just drop the guard and check the exit code).**
`[ -e .git ]` also works; `[ -d .git ]` does not.

## 🔑🔥 A skipped step and a passing step produce the SAME output

`&&` on a false test yields no output, no error, and a zero exit for the loop — identical to a
successful quiet fetch. Same shape as [[dead-gates]]: *the absence of a check looks exactly like
its success*. The stale data then flowed into a branch-classification table that looked complete
and authoritative — 65 rows, every column populated.

**What exposed it was a DIFFERENT command failing:** `git push origin --delete` returned

```
error: unable to delete 'X': remote ref does not exist
```

for 31 of 54 branches. A local ref that the remote does not have is proof of a missed prune —
treat that error as "my refs are stale", never as "the deletion failed".

## Second cause stacked on top: `delete_branch_on_merge`

4 of the 8 repos (openregister, opencatalogi, procest, docudesk; also pipelinq) set
`delete_branch_on_merge: true`, so GitHub had **already** deleted those branches at merge time.
Check it before planning any branch cleanup:

```bash
gh api repos/<org>/<repo> --jq .delete_branch_on_merge
```

After a correct `fetch --prune`, the real count of branches still pinned to the dead version fell
from **65 to 4** — the other 61 either no longer existed or were already handled. Re-derive the
work-list after fixing the instrument; do not fix up the list you built with the broken one.

## Deleting branches safely (the rule that survived)

Post-merge deletion is fine ([[no-destructive-git]] carve-out), but MERGED-PR state alone
is not sufficient — commits can be pushed to a branch *after* its PR merged. Require both:
PR state `MERGED` **and** branch tip commit date ≤ `mergedAt`. Record `repo/branch/sha` to a file
first; a deleted branch is recoverable from its SHA for as long as GitHub keeps the object.
Never delete on `CLOSED` — closed is unmerged.
