---
name: submodule-worktree-cross-wire
description: "git worktree add on apps-extra submodules can check out the WRONG repo's content (LarpingApp); clone fresh to /tmp instead"
metadata:
  node_type: memory
  type: reference
  originSessionId: 2008973d-9be7-4c02-8354-0a8ea3c55e67
  hub: hub_git-safety
  visibility: public
---

`git worktree add` run inside an `apps-extra/<app>` **submodule** (e.g. openregister) can produce a worktree containing a DIFFERENT repo's content — observed 2026-05-26 yielding LarpingApp files with a `ConductionNL/LarpingNextApp.git` remote (and an embedded `gho_` token). The submodule's own main checkout and its `.git/modules/<app>/config` remote are correct; only the worktree machinery is cross-wired (likely entangled with the superproject worktree [[project_fleet-merge-sweep-2026-05]] / stray LarpingNextApp clones).

**Rule for sub-agents doing isolated work on a submodule app:** do NOT `git worktree add` on the submodule — `git clone https://github.com/ConductionNL/<app>.git /tmp/<app>-<task>` fresh and verify with `grep '<id>' appinfo/info.xml` before working. Worktrees are fine for PLAIN (non-submodule) app repos. See [[parallel-agent-worktrees]].
