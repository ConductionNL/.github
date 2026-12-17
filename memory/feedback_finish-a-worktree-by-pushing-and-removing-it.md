---
name: finish-a-worktree-by-pushing-and-removing-it
description: "A worktree is not done when the work is done — it is done when the branch is PUSHED and the worktree is REMOVED. Letting them accumulate cost a full session: 186 stale worktrees + 163 orphaned dirs, ~20GB, and a cleanup that itself risked destroying work."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-19T20:28:13.578Z
  hub: hub_git-safety
  visibility: public
---

**Every worktree must be closed out the moment its work is finished: push the
branch to GitHub, then `git worktree remove` it.** Never leave one lying around
"in case".

**Why:** measured 2026-08-19 — the backlog had grown to **186 registered
worktrees older than 24h across 23 repos, plus 163 orphaned directories**
(~20 GB). Reclaiming it took an entire session, and the cleanup was itself
dangerous:

- 36 worktrees held **uncommitted** work and 79 branches had **unpushed
  commits** — real work one `rm -rf` away from gone.
- 24 unpushed branches were invisible to a HEAD-only check because they were on
  *other* local branches of the same repo.
- 6 worktrees had **detached-HEAD commits on no branch at all** — deletion
  would have destroyed them outright; they needed rescue branches.
- Deleting a submodule's `.git/modules/<name>` **broke 6 sibling worktrees**
  that still pointed at it.
- ~90 dirs were blocked by root-owned `vendor/`, `node_modules/` and
  `.phpunit.cache` left by Docker, needing a container `chown` to remove.

None of that risk exists if the worktree is pushed and removed on completion.

✅ **How to apply — the close-out is part of the task, not follow-up:**

```bash
git -C "$WT" --work-tree="$WT" status --porcelain   # nothing uncommitted?
git -C "$WT" rev-list --count HEAD --not --remotes=origin   # nothing unpushed?
git -C "$WT" push -u origin HEAD:refs/heads/<branch>
git --git-dir="$(git -C "$WT" rev-parse --git-common-dir)" worktree remove --force "$WT"
```

🔑 **Check ALL local branches, not just HEAD** — `for-each-ref refs/heads` then
`rev-list --count <b> --not --remotes=origin`. A HEAD-only check reported "all
safe" while 24 branches still held unpushed commits.

🔑 **A detached HEAD has no branch to push** — `git checkout -b rescue/<name>-<date>`
first, or the commits die with the directory.

⚠️ **Orphaned directories are invisible to `git worktree list`.** Once the admin
entry is pruned the folder remains, holding gigabytes and sometimes source not
on GitHub. Sweep the container dirs (`fleet-worktrees/`, `gate19-worktrees/`,
`three-apps/`, `sa-*/`) by path, not only via git.

⚠️ **Never delete a container dir that *holds* registered worktrees** —
`gate19-worktrees/green` was 2.6 GB and contained five live worktrees; deleting
it as a single "orphan" would have destroyed them.

Related: [[parallel-agent-worktrees]] ·
[[submodule-worktrees-inherit-core-worktree]] ·
[[submodule-worktree-phantom-deletions]] ·
[[ifs-dollar-double-quote-mangles-every-path]] ·
[[no-destructive-git]]
