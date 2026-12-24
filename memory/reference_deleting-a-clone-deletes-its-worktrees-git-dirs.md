---
name: deleting-a-clone-deletes-its-worktrees-git-dirs
description: A lane dir that looks like several clones can be one clone plus worktrees; rm -rf of the "unused" main clone left the live dirs with a .git FILE pointing at nothing (ORB2, 3 Nov 2026)
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  visibility: public
---
**What happened (3 Nov 2026, ORB2 taking over ORB's lane).** `~/sig-lanes/orb-openregister/` held `openregister/`, `or-batch/` and `or-newman/`. I deleted `openregister/` as an unused 1.5 GB clone to free disk. `or-batch` and `or-newman` were WORKTREES of it: their `.git` is a file (`gitdir: .../openregister/.git/worktrees/<name>`), so both lost their repository at once. Uncommitted work survived only because it was still in the working tree files.

**Rule.** Before deleting any clone, check that no other directory points into it:
`grep -l "gitdir: $(realpath <clone>)" <lane>/*/.git 2>/dev/null` (or `git -C <clone> worktree list`). Treat every `.git` that is a FILE as a worktree whose repository lives elsewhere.

**Recovery that worked.** In the orphaned dir: `rm .git && git init && git remote add origin <url> && git fetch --depth 300 origin <branch> development && git reset origin/<branch> && git checkout -b <branch>` keeps the working tree and its uncommitted changes. Do NOT use `--filter=blob:none` for this: `git reset` then lazily fetches blobs one by one and runs for many minutes.

Related: [[finish-a-worktree-by-pushing-and-removing-it]], [[dot-git-is-a-file-in-worktrees-so-d-test-skips-fetch]].
