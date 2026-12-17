---
name: a-chained-git-command-that-did-not-stop-committed-conflict-markers
description: "A chained merge-then-commit command kept going after the merge failed and committed schema JSON with conflict markers; chain with && and grep for markers before pushing."
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Two cases in the 13 Oct 2026 lanes: (1) L7 committed a merge with conflict markers in the manifest schema JSON locally because "my chained command did not stop on a failed step"; caught before push. (2) G1's intermediate merge commit 8a5a5c9 had invalid schema JSON (a missing `},`) and a later commit repaired it; a squash merge hides it. (3) L12 left a describe block cut open after a conflict resolution; lint exit 1 and the spec failing to parse caught it.
**Why:** a merge that stops on conflicts leaves markers in the tree, and a following `git add -A && git commit` or `;` chain commits them.
**How to apply:** chain merge, add and commit with `&&` (or `set -e`), run `git diff --check` or `grep -rn '^<<<<<<<'` on the touched files and parse generated JSON before committing; after resolving a conflict, run lint and the touched specs once before push.

Related: [[git-stash-pop-without-index-unstages-your-adds]]

**Again 6 Dec 2026 (workspace-demo movies):** `git merge ... 2>&1 | tail -1; ...; git commit -qam` — the `;` after the merge let the chain continue, `commit -a` took demos/kvk/apps.env with markers, and it was pushed. Caught by reading the merge output. 🔑 after any merge: `git diff --name-only --diff-filter=U` must be empty before the next commit; never `;` after a merge.
