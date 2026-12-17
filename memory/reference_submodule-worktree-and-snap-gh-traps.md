---
name: submodule-worktree-and-snap-gh-traps
description: Two tooling traps in apps-extra — git worktree inside a submodule reports phantom deletions, and snap gh cannot read /tmp
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  visibility: public
---

Two traps hit on 2026-08-22 during the Codeberg cleanup. Both look like data loss or auth failure and are neither.

## 🔴 `git worktree add` inside a SUBMODULE produces a broken worktree

Every app in `apps-extra` is a **git submodule** of the umbrella repo. Its real
gitdir is `apps-extra/.git/modules/<app>/`, and that shared config carries
`core.worktree = ../../../<app>` pointing at the MAIN checkout. A new worktree
**inherits that setting**, so git resolves the worktree root to the main
checkout instead of the new directory.

Symptom: `git status` in the fresh worktree reports **the entire tree as deleted**
(2498 ` D` entries in hydra) while the files are demonstrably on disk with
content, and `git ls-files` lists them. `git rev-parse --show-toplevel` returns
the *gitdir path*, which is the tell.

**Do not commit in that state** — it stages against the wrong tree.

Fix: don't use worktrees for submodules. Branch in the main checkout instead.
Committed work on the previous branch survives a `git checkout -b`; only
uncommitted changes follow you, so `git restore` them first. Clean up a broken
one with `git worktree remove --force <path>` + `git worktree prune`.

## ⚠️ snap `gh` cannot read `/tmp`

`gh` is installed as a snap here (`/home/rubenlinde/snap/gh/...`). Snap
confinement blocks `/tmp`, so any `gh` command run from a scratchpad directory
fails with a misleading message:

```
failed to run git: fatal: not a git repository (or any parent up to mount point /var/lib)
```

That is **not** a git problem and not an auth problem — it is the sandbox.
Work from a path under `$HOME`, or avoid needing the cwd at all:
`gh pr create --repo <O>/<R> --head <branch> --base <base> --body-file ~/body.md`.

Also: snap `gh` prints `WARNING: cannot start document portal: dial unix
/run/user/1000/bus` to **stderr on every invocation**. Harmless, but it corrupts
`$(gh …)` capture when stderr is merged — always `2>/dev/null` when capturing,
and never parse stderr for success.

See [[github-primary-codeberg-mirror]] for what this session was doing.
