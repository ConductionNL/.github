---
name: eslint-fix-on-the-whole-tree-rewrites-unrelated-files
description: `eslint --fix src tests scripts` autofixed 86 files outside the change and pruned 369 lines of eslint-suppressions.json; the tell is `npm run lint` exiting 2 on "suppressions left that do not occur anymore"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

Running the repo's own lint target with `--fix` to clear findings in the two files you touched applies every autofixable rule to **every** file it is pointed at. On dossiq 2026-09-09 that was `@nextcloud/no-deprecated-library-props` and `@nextcloud/l10n-enforce-ellipsis` across 86 untouched components, plus 369 deleted lines of `eslint-suppressions.json` once the suppressed violations no longer occurred.

**None of it was reported as a change.** The autofix is silent; `git status` was the only witness, and the change had 33 legitimate files so the count did not look absurd at a glance.

**The tell is an exit code, not a message.** `npm run lint` then exits **2** with *"There are suppressions left that do not occur anymore… re-run with `--prune-suppressions`"*. That reads like a chore. It is the alarm that `--fix` just rewrote work that is not yours.

**How to apply.** Scope `--fix` to the paths you actually changed: `npx eslint --fix path/a path/b`, never the lint script's whole argument list. Then read `git diff --name-only` against the file list you intended and revert the rest:

```
git diff --name-only | grep -vxFf /tmp/keep.txt > /tmp/revert.txt
xargs -a /tmp/revert.txt git checkout --
```

Same family as [[a-writer-that-reserialises-reformats-the-whole-file]]: a tool that touches more than you asked and reports nothing. Measure the blast radius before writing, and read the diff rather than the command's exit code.
