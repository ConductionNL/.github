---
name: merging-branches-across-a-wholesale-reformat
description: "After the Nextcloud coding-standard adoption reformatted every PHP file, branches opened earlier conflict on brace placement alone. The triage that works: per conflicted file, ask whether development touched it OUTSIDE the adoption commit. Format-then-merge does NOT help — it doubles the conflicts."
metadata:
  node_type: memory
  type: reference
  originSessionId: d9e7a3e6-8f7c-40da-8dda-fa5cf8460afe
  modified: 2026-08-12T21:31:08.053Z
  hub: hub_git-safety
  visibility: public
---

The 2026-08-12 coding-standard adoption moved every PHP class brace onto the
declaration line, so git reports **whole-class conflicts** for any branch opened
earlier. Applied to 4 PRs (openbuild#175/#156, opencatalogi#821/#775) — all
unblocked.

## The triage that works — one command per conflicted file

```
mb=$(git merge-base HEAD origin/development)
adopt=$(git log origin/development --grep="adopt Nextcloud's coding standard" -1 --format=%H)
git log --format=%H $mb..origin/development -- "$FILE" | grep -vc "^$adopt$"
```
- **0 non-adoption commits → FORMAT-ONLY.** `git checkout --ours -- $FILE`, then
  re-run the repo's **OWN** `php-cs-fixer` on just that file. Nothing of
  development's is lost, because it only reformatted it.
- **>0 → REAL.** Read both sides. Usually the right move is `--theirs` (keep
  development's newer work) and re-apply the branch's change on top — it is
  often tiny (opencatalogi#821: development had a SECURITY fix in the same file;
  the branch's whole contribution was 8 lines).

✅ **Verify each resolved file with `git diff -w origin/development -- $FILE`:**
identical counts with and without `-w` ⇒ what remains is the branch's real work.
⚠️ `-w` also hides **re-nesting** — a line moved into a conditional shows as a
difference under plain diff and vanishes under `-w`. That is a real change, not
residue.

## 🔴 Format-then-merge is a TRAP — do not use it
Reformatting the whole branch before merging **doubles** the conflicts, because
it rewrites files the branch never touched:
`openbuild#156: plain merge = 3 conflicts · format-then-merge = 6.`
I proposed it as the fleet recipe and it failed on first validation.

## 🔑 Two measurement traps that cost me most of this sub-task
1. **My own experiment polluted the branch.** I committed a trial reformat to the
   LOCAL branch ref inside a worktree; removing and re-adding the worktree checked
   out that same polluted ref, so "3 conflicts" became "24" and I reported the
   24 twice. Fixed only by `git branch -D` and re-creating from origin.
   ⚠️ **A worktree does not isolate you from your own commits to the branch.**
2. **A commit SUBJECT can invert its content.** opencatalogi's `e22d91ab` reads
   "cover the **reachable** page components, waive the unreachable ones" — and the
   branch deleted those files as dead. It looked head-on. The diff showed
   e22d91ab actually ADDED *"UNREACHABLE COMPONENT — superseded migration debris"*
   to each. Both sides agreed; only the subject line disagreed.
   🔑 **Read the diff, not the subject, before calling two commits contradictory.**

## Also
- Other apps' vendor is the WRONG toolchain — a different php-cs-fixer produces
  different output and manufactures conflicts. Install the app's own
  (`COMPOSER_CACHE_DIR=~/.cache/composer-claude composer install`; the shared
  composer cache has root-owned residue that fails the install).
- ⚠️ `--no-scripts` skips autoloader generation → every test errors identically
  with "Class ... does not exist". Uniform failure across all tests = harness.
  opencatalogi's suite additionally needs the NC server root; the same tests fail
  on an UNMERGED development tree, which is the control that proves it.
- Bot PRs: **close, don't fix.** dependabot recreates against current
  `development`, already formatted. `Release: merge development into beta` PRs
  conflict because BETA has not adopted — a different problem.
- Check the PR's BASE first: openregister#1434 targets `main`, which has no
  `.php-cs-fixer` at all — reformatting it would inject a style its base rejects.
