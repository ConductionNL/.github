---
name: git-commit-takes-the-whole-index-not-your-paths
description: In a shared checkout, `git add <file>` then `git commit` swept 19 of another session's staged renames into my commit
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

# `git commit` commits the INDEX, not the paths you just added

**Happened 2026-08-22** in shillinq, during the ADR-098 notification sweep.

I ran `git add tests/Unit/.../RechtmatigheidWorkflowTest.php` then `git commit -F msg.txt`, expecting a one-file commit. The commit contained **20 files**: my test change plus **19 file renames another session had already staged** in the same shared checkout. Their in-progress `refactor(commitment)!` work then built on my commit, the branch went red on tests that had nothing to do with me (`CompositionRootArgumentsTest`, `RequisitionServiceTest`), and the PR had to be closed and re-cut.

## The rule

- `git add <paths>` **adds** to the index. `git commit` then commits **everything in the index**, including anything someone else staged.
- In a shared checkout, ALWAYS either:
  - `git commit -- <paths>` (commits only those paths, ignoring the rest of the index), or
  - `git diff --cached --stat` **before** committing and confirm the file list is exactly yours.
- `git show --stat --oneline HEAD` immediately after committing is the cheap catch — a file count larger than you staged is the tell.

## Recovering without destroying their work

Do NOT force-push or rebase a branch that now carries someone else's commits (force-push is hook-blocked fleet-wide anyway).
Instead: clone fresh from `development`, copy out **only your own files** with `git -C <shared> show <sha>:<path> > <path>`, commit those, push a new branch, repoint the PR, and **close the old PR explaining what happened** — leaving the entangled branch intact so their commits survive.

## Related shared-checkout hazards seen the same day

- Another session **switched the branch** under me twice (openregister → `l10n-work`, procest → `feat/ai-oversight-to-hermiq`). Untracked files survive a switch; committed work is safe on its remote branch. `git branch --show-current` before every git action.
- To commit onto a branch **without touching a shared worktree at all**: `GIT_INDEX_FILE=/tmp/idx git read-tree <branch>` → `git add` → `git write-tree` → `git commit-tree` → `git update-ref`. HEAD and the working tree stay put. This worked cleanly for the 10 openspec changes.

Related: [[hub_git-safety]], [[the-accepted-grammar-must-be-the-executable-one]]

## The MIRROR of this trap, and it bit three times on 2026-09-02

Same command, opposite loss. In dossiq I ran `git add <one new file>` then
`git commit -F -`, and the commit contained **only that file** — the fifteen
MODIFIED files the message described were never staged, so they stayed in the
working tree and never reached the branch. The commit message was accurate
about the work; the commit was not.

It happened three times in one session, and each time the message read as
complete work:

1. the store commit captured 10 new files and none of its wiring (routes,
   manifest, icons, customComponents, phpstan.neon, bootstrap, l10n);
2. the enforcement commit captured 1 file of 16;
3. a formatting commit captured **nothing at all** — `git commit` with an empty
   index and no paths exits 0 and says "no changes added to commit", which
   scrolls past exactly like a success.

**Both directions have one check.** `git show --stat --oneline HEAD` straight
after committing, and read the FILE COUNT against what you meant to commit. Too
many is someone else's work; too few is your own, silently left behind. Only
`git status --short` afterwards catches the third case.

⚠️ When the branch is shared, the fix for a short commit is NOT `--amend`: a
fleet hook blocks force-push. Push the remainder forward as a follow-up commit
instead, and say in the message why it is separate.

## A pathspec matches at directory boundaries, not by string prefix (2026-09-19)

`git add -A src/components/CnNewsWidget` staged that directory and **not**
`src/components/CnNewsWidgetForm`, which shares its first 13 characters. The
lint fixes for the second file stayed in the working tree, local `npm run lint`
passed against a file CI never received, and CI failed on hyphenated bindings
at lines my commit did not contain.

🔑 The tell was the instrument disagreeing with the artefact: CI's annotation
said `:model-value` at line 53 while the file at that SHA said `:modelValue`.
When CI and your working tree describe the same line differently, suspect what
was committed before you suspect the checker. `git status` after the commit
would have shown it in one line.

## Fourth instance of the short-commit mirror (2026-09-20, pipelinq)

`git add <4 new files>` then `git commit -q -m "..."` on a SOLE-OWNER clone.
The commit took the four new files and **none of the twelve modified ones** the
message described, so the pushed branch carried two new classes that nothing
consumed and two services still calling the private helpers those classes had
replaced. A branch in that state builds, and `composer check:strict` on the
WORKING TREE is green, because the working tree is correct and only the commit
is not.

🔑 The habit that catches it is the one already written above, and I did not
run it: `git show --stat --oneline HEAD` immediately after every commit. A
sole-owner clone removes the "someone else's work" direction of this trap and
removes none of the "my own work, left behind" direction.
