---
name: git-stash-pop-without-index-unstages-your-adds
description: "git stash then git stash pop without --index brings staged changes back unstaged, so the next commit silently carries only part of the change"
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

`git stash` followed by `git stash pop` (no `--index`) restores staged edits as unstaged. A `git commit` right after takes only what is still in the index.

**Why:** QF3, 2 Nov 2026 (versioniq): files were `git add`ed, a quick `git stash; tsc; git stash pop` compared typecheck counts, then `git commit` stored only the new `errorMessage.ts`. The full suite and gate 122 measurement ran green on the WORKING TREE, so nothing looked wrong; the gate 122 ratchet (which reads the committed diff) reported "1 changed unit" for a six-unit refactor, which is what exposed it.

**How to apply:** use `git stash pop --index`, or re-stage after any stash round; before pushing read `git show --stat HEAD` (and `git status --short` must be empty). A ratchet or diff check whose changed-unit count is far below your change is this trap.

Related: [[git-commit-takes-the-whole-index-not-your-paths]] [[a-wip-save-with-git-add-u-drops-new-files]]
