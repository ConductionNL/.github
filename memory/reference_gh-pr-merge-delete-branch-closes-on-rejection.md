---
name: gh-pr-merge-delete-branch-closes-on-rejection
description: "A rejected `gh pr merge --delete-branch` still deletes the branch, closing the PR unmerged and making it unreopenable — recover via the git refs API from the orphaned head SHA."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-08-11T09:47:20.697Z
  hub: hub_git-safety
  visibility: public
---

`gh pr merge <n> --squash --delete-branch --admin` is **not atomic**. When the merge
is rejected (e.g. `GraphQL: Base branch was modified. Review and try the merge again`)
the CLI still runs the branch deletion. Result: the PR closes **unmerged**, its head
branch is gone, and `gh pr reopen` fails with
`Could not open the pull request` — GitHub refuses to reopen a PR whose head ref no
longer exists. I did this to hermiq #58 (a dependabot npm/audit bump) on 2026-07-30
and destroyed the PR while intending to merge it.

🔑🔥 **The failure reads like a no-op but is destructive.** The only visible output was
the "Base branch was modified" error, which sounds like "nothing happened, try again".
Always re-check `gh pr view <n> --json state,mergedAt` after a merge command — a
`CLOSED` with `mergedAt=null` means the change was *lost*, not deferred.

**Recovery (worked):** the commit object survives branch deletion, so
1. `gh pr view <n> --json headRefOid` — still returns the head SHA on a closed PR.
2. `gh api -X POST repos/<owner>/<repo>/git/refs -f ref="refs/heads/<new>" -f sha="<sha>"`
   recreates a branch pointing at the identical tree (not a re-resolution — for a
   dependabot lockfile bump, re-running the resolver could pick different versions).
3. Open a fresh PR from that branch, crediting the original.

**Avoid:** drop `--delete-branch` from the merge call and delete the branch separately
after confirming `state=MERGED`. Costs one command; cannot eat a PR.

## 2026-08-11 — the mirror trap: a FAILED `--delete-branch` over a MERGE THAT LANDED

On conduction-website #170, `gh pr merge 170 --squash --admin --delete-branch` printed
only:

```
failed to run git: fatal: 'development' is already used by worktree at '…/cw-subtle'
```

That reads as "the merge failed". **It did not** — the squash merge landed on
`development`; only the local post-merge branch cleanup died, because `--delete-branch`
tries to check out the base branch locally and another worktree (a dead session's,
under the scratchpad) already held `development`.

🔑 **`gh pr merge`'s exit status covers the local cleanup too, so a git-side error can
mask a server-side success.** Same lesson from the other direction as the 2026-07-30
case: confirm with `git fetch origin <base> && git log --oneline origin/<base> -1`
(or `gh pr view <n> --json state,mergedAt`) before concluding anything. Retrying the
merge here would have been harmless but re-pushing the branch would not.

⚠️ A leftover worktree from a crashed session keeps holding its branch indefinitely —
`git worktree list` is worth a look when a branch is mysteriously "already used".

Related: [[pr-merge-authority]], [[gh-pr-merge-output-false-green]] —
that one is the mirror image (merge output *claims* success when it failed); together
they mean **never trust `gh pr merge`'s own output in either direction, always confirm
with `gh pr view --json state`**.
