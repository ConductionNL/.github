---
name: a-new-file-under-a-gitignored-build-dir-never-reaches-the-pr
description: "thematiq ignores /js/* (build output), so a hand-written js/admin-config-source.js was never committed and prettier skipped it; local vitest passed against a file the PR did not contain."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  harvested_from: 80911cbc-f0f9-49ab-b078-6d4eee5993dc.md
  visibility: public
---

2026-10-02, thematiq #680 (theme as code, PR #786). The lane's full gate was green, but
`js/admin-config-source.js` was a new SOURCE file in a directory the repo ignores (`/js/*` in
`.gitignore`, with explicit exceptions for hand-written files). `git status` never listed it, so it
was not committed, and prettier (which honours ignore files) never checked it. Every local check
passed because the file existed on disk. Fixed by adding it to the tracked exceptions; format then ran
on it and its vitest passed 4/4.

**How to apply:** after adding a file under a build/output directory (`js/`, `dist/`, `build/`), run
`git check-ignore -v <file>`; if it is ignored, add a `!` exception in `.gitignore`. Before opening the
PR compare `git ls-files --others` (with and without `--exclude-standard`) against what you created.
Same family as [[a-wip-save-with-git-add-u-drops-new-files]] and [[git-commit-takes-the-whole-index-not-your-paths]]:
the commit is the evidence, not the working tree.

Related: [[a-wip-save-with-git-add-u-drops-new-files]] [[git-commit-takes-the-whole-index-not-your-paths]]

**Again, 23 Nov 2026 (thematiq #1792):** a new folder `js/dialogs/` was not on the `/js/*` whitelist, so `js/dialogs/menu-settings-dialog.js` was missing from `git add -A` and from `git ls-files --others --exclude-standard` alike. The PR merged and `development` loaded a script that did not exist. Fixed in #1794 with `!/js/dialogs/`. Only noticed while preparing the deploy. 🔑 Before every push, run `git status --short --ignored <new dirs>` and look for `!!` on any path you created.
