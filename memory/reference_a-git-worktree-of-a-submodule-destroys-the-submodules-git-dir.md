---
name: a-git-worktree-of-a-submodule-destroys-the-submodules-git-dir
description: "git worktree add inside a submodule makes --show-toplevel resolve to .git/modules/<name>, so a later git checkout writes the working tree INTO the git dir and wipes HEAD/objects/refs."
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-08-30T19:47:43.558Z
  hub: hub_git-safety
  visibility: public
---

**NEVER `git worktree add` from inside a submodule.** `nextcloud-vue`, `hydra`,
`opencatalogi`, `larpingapp`, `launchpad`, `docudesk`, `design-system`,
`conduction-theme`, `concurrentie-analyse`, `nextcloud-app-template` and
`SovereignWorkplace` are all submodules of `apps-extra` — their `.git` is a
FILE (`gitdir: ../.git/modules/<name>`), not a directory.

In a worktree created that way, `git rev-parse --show-toplevel` answers
`apps-extra/.git/modules/<name>` instead of the worktree path. Git then treats
the **git directory itself as the work tree**, so the next `git checkout <ref>`
checks the whole repository out on top of it and deletes `HEAD`, `objects`,
`refs`, `config`, `logs`, `index` and `worktrees`. Measured 2026-08-30: the git
dir came back holding `CHANGELOG.md`, `LICENSES/`, `babel.config.js` … and no
git internals at all. Both the worktree AND the original checkout then say
*fatal: not a git repository*.

🔑 **The tell, BEFORE any checkout:** in the new worktree run
`git rev-parse --show-toplevel`. If it names a path under `.git/modules/`,
stop — every write from there is aimed at the git dir.

⚠️ A `git status` run from that state is not describing your branch. It reported
17 files as **deleted** that were present on disk (`LICENSES/*`, `REUSE.toml`),
because it was diffing against the wrong root. Do not act on that diff.

**Instead**, to test a branch in isolation while another session holds the
checkout: `git clone <url> <scratch-dir>` (a plain clone, no submodule
machinery), then `cp -al <main>/node_modules <scratch>/node_modules` — hardlinks
copy ~1GB in about 7 seconds. This also puts the tree OUTSIDE
`workspace/server/`, which is the only way `npm run lint` and
`check:dist-sideeffects` run at all (see [[hydras-default-branch-main-is-721-commits-stale]]
for the sibling "measured the wrong tree" family).

**Recovery is lossless if the commits were pushed**, because only the git dir
dies — the working tree files are untouched:
1. `mv .git/modules/<name> .git/modules/<name>.broken-<date>`
2. `git clone --no-checkout <url> /tmp/x` then `mv /tmp/x/.git .git/modules/<name>`
3. `git --git-dir=<gd> config core.worktree ../../../<name>` and `core.bare false`
4. `git --git-dir=<gd> branch <their-branch> origin/<their-branch>` then
   `symbolic-ref HEAD refs/heads/<their-branch>`
5. `git reset --mixed` in the working tree — **mixed, never hard**: it rebuilds
   the index from HEAD without touching a single file, so another session's
   uncommitted edits survive as ordinary diffs.

Related: [[check-for-a-parallel-fix-before-building-one]] — the reason a second
session was holding the checkout at all, and [[a-worktree-that-never-checked-out-commits-deletions]].

## The documented tell did not fire (2026-08-31, procest/dossiq)

`git rev-parse --show-toplevel` answered the ordinary working path
(`.../apps-extra/procest`), NOT `.git/modules/procest` — so the tell recorded
here missed a real submodule. What was definitive:

```bash
ls -ld .git        # a FILE, not a directory
cat .git           # gitdir: ../.git/modules/procest
```

⚠️ Check that `.git` is a file before any `worktree add`. `--show-toplevel`
alone is not sufficient, and `.gitmodules` did not list it either.
