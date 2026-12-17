---
name: gitignore-references-pattern-swallows-preferences
description: "A `**/*references*` line in hermiq/decidiq/openregister/planninq .gitignore silently skips any file or folder named *preferences*; hermiq change personal-preferences never reached development (30 Oct 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

hermiq's `.gitignore` has `**/*references*`, which also matches "p**references**". On 30 Oct 2026 PR #1199 pointed row op-preferences at `openspec/changes/personal-preferences`, but `git add` skipped the whole folder without a word, so the PR merged without the change; it was force-added later in hermiq #1214. The same line is in decidiq, openregister and planninq.

**How to apply:** after committing a new file or folder whose name contains "references" or "preferences", check `git status --ignored` or `git check-ignore -v <path>`; a WIP save or commit that "succeeded" may have dropped it (same family as [[a-wip-save-with-git-add-u-drops-new-files]]). Fix: narrow the pattern to the files it was meant to keep out.
