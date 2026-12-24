---
name: i-destroyed-a-submodule-git-dir-with-worktree-add-again
description: "SECOND occurrence — ran git worktree add from softwarecatalog, a submodule, which overwrote .git/modules/softwarecatalog with a checkout; recovered by re-cloning and re-pointing core.worktree."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-06T18:23:44.450Z
  hub: hub_git-safety
  visibility: public
---

🔴🔥 **SECOND OCCURRENCE. `git worktree add` from a SUBMODULE destroys the
submodule's git dir**, and I did it again on 2026-09-06 to `softwarecatalog`
(the stackiq submodule) despite
[[a-git-worktree-of-a-submodule-destroys-the-submodules-git-dir]] already being
written.

`git -C softwarecatalog worktree add -b <branch> ../st-refs origin/development`
reported success. It wrote the checkout INTO
`apps-extra/.git/modules/softwarecatalog`, so that directory ended up holding
`README.md`, `CHANGELOG.md`, `.babelrc` and friends, and `objects/`, `refs/`,
`HEAD`, `config` and `packed-refs` were all GONE.

## The tell arrives LATE, and looks like something else

Nothing failed at `worktree add` time. Everything I did next in the worktree
worked: composer install, phpunit (809 tests), phpcs, psalm, phpstan. The first
symptom was **fifteen minutes later**, from an unrelated `git stash`:

    fatal: not a git repository:
    apps-extra/.git/modules/softwarecatalog/worktrees/st-refs

🔑 **So a green test run in the worktree is not evidence the parent survived.**

## THE CHECK, before ANY `worktree add`

    git -C <dir> rev-parse --git-dir
    # ".git"                        -> real clone, worktree is SAFE
    # "…/.git/modules/<name>"       -> SUBMODULE, worktree add DESTROYS it

⚠️ `--show-toplevel` answers plausibly for a submodule and tells you nothing.
`[ -d "$dir/.git" ]` is also useless: a submodule's `.git` is a FILE.

🔑 **Measure per app, never by neighbourhood.** In this one directory
`fx-humaniq`, `pipelinq` and `shillinq` are real clones while `softwarecatalog`
and `openregister` are submodules. `ls` cannot tell them apart. I checked
`fx-shillinq` early, saw `.git`, and carried that answer to a different app.

## Recovery, which worked and lost nothing

The superrepo's `.gitmodules` entry and gitlink survive, and so does the
working tree. Only the git dir is gone, so re-clone one:

1. Rescue anything unpushed from the worktree FIRST (copy the files out).
2. `rm -rf <worktree>` and `rm -rf .git/modules/<name>`
3. `git clone <url> /tmp/recover`
4. `mv /tmp/recover/.git .git/modules/<name>`
5. `git -C .git/modules/<name> config core.worktree ../../../<name>`
   and `config core.bare false`
6. `git -C <name> checkout <branch>` then `git -C <name> checkout -- .`

Verify with `rev-parse --git-dir`, `status --porcelain` (expect 0) and that
untracked `node_modules` / `vendor` / `js` are still present. Step 6's
`checkout -- .` is needed because the fresh clone lands on `main` while the
surviving tree is a `development` checkout, which shows as ~153 modified files.

🔴 **It only cost nothing because the tree was CLEAN and on `development`.**
Uncommitted work in a submodule whose git dir you overwrite is unrecoverable:
there is no reflog left to recover it from.

Replacement for a worktree on a submodule: **`git clone --branch <b> <url>
<dir>`** into a plain directory. Costs a fresh object store and is the only
safe shape.
