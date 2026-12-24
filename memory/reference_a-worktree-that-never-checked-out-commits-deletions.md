---
name: a-worktree-that-never-checked-out-commits-deletions
description: "git worktree add -q can produce an EMPTY working tree silently; committing a path there records every other file as deleted, and merging that deletes them for real."
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-27T19:16:27.381Z
  hub: hub_git-safety
  visibility: public
---

`git worktree add -q -b <branch> <dir> <ref>` printed **nothing** and exited 0.
The working tree it produced held **1 of 2502 tracked files** — the only file
present was the one I wrote into it afterwards.

Committing a single path in that tree recorded the rest of the branch as
deleted. The commit read **"222 deletions"** for a file that was sitting on
disk at 14016 bytes. I then admin-merged the PR, and it **deleted ADR-111 from
`hydra` development outright**.

## The two checks that would have caught it, both one command

1. **`git status` in a fresh worktree**, before doing anything. 2501 lines of
   ` D` is not subtle. `git ls-files | wc -l` against a count of files actually
   on disk says the same thing.
2. **Read the file STATUS in the PR, not just the path.** I checked that the PR
   touched one file and that the path was right, and merged. `gh pr view <n>
   --json files --jq '.files[].path'` prints paths and hides `status`. The API
   does not: `gh api repos/<o>/<r>/commits/<sha> --jq '.files[]|"\(.status) \(.filename)"'`.

## Why the deletion was invisible at every stage

- `worktree add -q` says nothing on success AND nothing in this failure.
- The file I cared about WAS on disk and WAS correct, so every check I ran on
  *my* change passed.
- `git commit -- <path>` scopes to the path, which I had trusted to make the
  broken tree irrelevant. It did limit the blast radius to one file — but that
  one file was recorded as removed rather than modified.
- The PR showed `files: 1`, which read as "small and safe".

## Recovery, for next time

The merge commit names exactly what it did:

    gh api repos/<owner>/<repo>/commits/<mergeSha> --jq '.files[]|"\(.status)  \(.filename)"'

Rebuild from a **clean clone**, never from the same worktree. Compare the
restored file against the pre-merge blob line by line and state what differs
and why — here 13 lines differed and all 13 were the claim the PR existed to
retract, which is what made the restoration provably complete. Confirm with the
tracked-file count either side of the merge: 2502 before, 2502 after.

Related: [[hub_git-safety]] · [[git-commit-takes-the-whole-index-not-your-paths]] ·
[[dev-environment]] (the submodule-worktree traps — `--show-toplevel` returning
the gitdir is a *different* broken-worktree symptom seen the same day).

## The submodule variant, and why `-c core.worktree` will not save you

2026-08-29, twice in one session, in `apps-extra` submodules (openregister,
nextcloud-vue).

`git worktree add` from a **submodule's** git dir (`.git/modules/<name>`)
inherits that module's shared `core.worktree`, which points at the ORIGINAL
checkout. Inside the new worktree git then compares HEAD against a path that is
not the worktree, and reports enormous spurious diffs:

    openregister    2231 spurious changes, whole `.github/` files shown DELETED
                    while sitting on disk
    nextcloud-vue   172 phantom modified/deleted files

A commit made there records those deletions for real. This is the same trap as
the empty-worktree case above, reached by a different route.

🔑 **`git -c core.worktree=<path> …` does NOT override it.** Only the
environment variable does:

    GIT_WORK_TREE=<abs-path-to-worktree> git status     # 2231 -> 1

Simplest avoidance: for a submodule, do not `git worktree add` at all — take a
plain `git clone` (`--filter=blob:none` keeps it cheap) of the repo instead.

⚠️ **Do not generalise from one bad worktree to the others.** When an agent
reported this, I checked the three existing worktrees it named
(`gate19-worktrees/ncv-sync`, `~/ncv-chat-redesign`, `apps-extra/nv-flowobj`)
before relaying the alarm: all three resolved their own toplevel correctly and
showed 0 dirty files. The breakage is per-worktree — it belongs to how that one
was created, not to the repo. Verify the specific worktree before telling anyone
their tree is unsafe.

Whatever the route, the check before committing is the same: `git status` should
show the files you touched and NO deletions you did not make.
