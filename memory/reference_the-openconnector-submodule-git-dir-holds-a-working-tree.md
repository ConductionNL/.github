---
name: the-openconnector-submodule-git-dir-holds-a-working-tree
description: apps-extra/.git/modules/openconnector already has a checked-out tree inside it, the submodule-worktree trap, already sprung.
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

`apps-extra/.git/modules/openconnector` contains a full working tree: `src/`,
`lib/`, `tests/`, `CLAUDE.md`, `package.json`, `.claude/`. That is
[[a-git-worktree-of-a-submodule-destroys-the-submodules-git-dir]]
already sprung, on this machine, before 2026-09-03. `refs/` and `objects/` are
intact so the repo still works, but never run `git worktree add` from that
submodule again.

**How to tell before acting.** `git -C <app> rev-parse --git-dir`:

- `.git` means an ordinary repo, `git worktree add` is safe (launchpad, hrmq,
  planix, openbuild, hermiq, shillinq all answer this)
- `…/.git/modules/<n>` means a submodule (openconnector, zaakafhandelapp, hydra,
  .github). `git worktree list` there prints the GIT DIR as the main worktree,
  which is the tell.

⚠️ `rev-parse --show-toplevel` answers the CORRECT path even for the broken
ones, so it is not the test.

**How to apply:** for a submodule, either reuse a worktree that already exists,
or `git clone --branch development https://github.com/ConductionNL/<repo>.git`
into a scratch dir. A clone is fully independent and costs seconds.
