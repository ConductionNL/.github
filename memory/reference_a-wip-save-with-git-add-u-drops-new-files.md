---
name: a-wip-save-with-git-add-u-drops-new-files
description: Saving a killed lane's worktree with `git add -u` commits modified files but not NEW untracked ones; the pushed branch then calls classes it does not contain
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---
On 9 Oct 2026 I saved nine stopped lanes' worktrees with `git add -u && git commit -m "wip: saved by the coordinator..."` and pushed. `-u` stages only tracked files: dossiq lane 4's two NEW classes (TermCaseTypeResolver, TermOutcome) were left behind, so the pushed branch referenced classes that did not exist. The lane caught it on resume.

**How to apply:** a coordinator wip save is `git add -u` PLUS `git ls-files --others --exclude-standard -z | xargs -0 git add --` (respects .gitignore, so node_modules/vendor/logs stay out), after checking `git rev-parse --show-toplevel`, then read `git status --short` before committing. Related: [[hub_git-safety]], [[two-agents-in-one-checkout-corrupt-each-others-runs]].

**Related trap, 3 Dec 2026 (workspace-demo#26):** `git merge ... ; sed ...; git commit -am` committed a FAILED merge with conflict markers in demos/kvk/apps.env and pushed it ("Automatic merge failed" scrolled past in a chained command). Check `git status` / `git diff --check` after every merge before any commit; never chain a merge and a commit with `;`.
