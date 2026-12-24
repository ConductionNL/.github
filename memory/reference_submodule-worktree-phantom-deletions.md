---
name: submodule-worktree-phantom-deletions
description: "In a worktree of a SUBMODULE, git rev-parse --show-toplevel can resolve to .git/modules/<name> instead of the worktree — so git status reports every file as deleted and `git add -A` stages hundreds of phantom deletions"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-28T09:56:17.946Z
  hub: hub_git-safety
  visibility: public
---

`git worktree add` inside a **submodule** (openregister, opencatalogi,
nextcloud-vue, app-template…) can produce a worktree whose toplevel git
resolves to the module dir, not the checkout:

```
$ git rev-parse --show-toplevel
/…/apps-extra/.git/modules/openregister      <- NOT the worktree path
$ git status --porcelain | head
 D .babelrc
 D .coverage-baseline                        <- files that are RIGHT THERE
```

The index is compared against a directory that legitimately holds no working
files, so **every tracked file reads as deleted**. Measured 2026-08-15:
`git add -A docs/` staged **635 deletions / 162,301 lines** while `ls` showed
all 106 entries present.

🔴🔥🔥 **`ls` and `git status` disagreeing is the tell** — believe `ls`, and
check `git rev-parse --show-toplevel` before staging anything in a fresh
submodule worktree.

✅ **Repair:** plain `git reset` (index-only — NOT `--hard`, which would delete
the files for real). Files are untouched; nothing is lost if you catch it
before committing.

✅ **ROOT CAUSE and the one-line fix, found 2026-08-28.** It is not mysterious
and it does not need a clone. The submodule's shared config carries

```
[core]
	worktree = ../../../openregister        # .git/modules/openregister/config:6
```

That path is relative to the module dir, so it names the ORIGINAL checkout —
and every `git worktree add` inherits it, which is why a brand-new worktree
compares its index against a different directory's contents. (Measured on
or-flowattr: 1,645 "modified" + 307 "deleted" + 142 untracked on a checkout
that had just written 7,208 files cleanly.)

`extensions.worktreeConfig = true` is **already enabled** on the openregister
module (config:370), so the fix is per-worktree and touches nothing else:

```bash
git config --worktree core.worktree "$PWD"     # run inside the new worktree
git rev-parse --show-toplevel                  # must now equal $PWD
```

It writes only `.git/modules/<mod>/worktrees/<name>/config.worktree`. Verified
after: the new worktree reported exactly 1 entry (the file actually added), and
the main `openregister` checkout was untouched — same 3 dirty files before and
after. 🔑 Check `git config --show-origin --get-all core.worktree` to see
whether the leak is present before blaming anything subtler.

✅ **Workaround that works** — name both explicitly:

```bash
GD=/…/apps-extra/.git/modules/openregister/worktrees/<name>
git --git-dir="$GD" --work-tree=. status --porcelain     # correct: 2 entries
git --git-dir="$GD" --work-tree=. add … && … commit && … push
```

⚠️ It is per-worktree, not per-repo: an OLDER worktree of the same submodule
(`gate19-worktrees/pq-fix`) behaved normally throughout — committing, pushing
and branch-switching — so "another worktree is fine" is not evidence about the
new one.

🔑 Cheapest safe habit: after `git worktree add` in a submodule, run
`git rev-parse --show-toplevel` and confirm it equals the worktree path before
the first `git add`.

🔴 **Second form, 2026-08-19: phantom ADDITIONS, not deletions.** In a fresh
openregister submodule worktree, `git add -A` staged **8,576 files** — the
module dir's OWN CONTENTS (`worktrees/<other-agent>/HEAD`, `logs/refs/…`,
`info/refs`, another session's index binaries) as repo files, plus phantom
l10n "modifications". Same root cause, opposite symptom — so "no deletions in
status" is NOT an all-clear. The commit was caught before push (soft reset;
the push had timed out, which is what saved it).

✅ **Sturdier alternative when the edit set is small: skip the worktree
entirely** — `git clone --depth 50 --branch <branch> <github-url> /home/…`
into a fresh directory, edit, commit NAMED paths, push. No shared state, no
core.worktree leakage, ~30s.

Related: [[parallel-agent-worktrees]] · [[no-branch-switch]]
(submodule worktrees are the recommended alternative to switching, so this is
the failure mode of the recommended path) · [[no-destructive-git]] ·
[[bash-cwd-drift-committed-5668-files]] (the standing "stage NAMED paths"
rule would have capped the blast radius here too).

🔴 **Third form, 2026-08-21: staging a NAMED path did not save me.** In an
openconnector submodule worktree I edited one file, ran `php -l` (clean),
`git add lib/Command/DedupeContracts.php` — a single named path, the standing
mitigation — and committed. The commit was

```
 lib/Command/DedupeContracts.php | 381 ----------------------------------------
 1 file changed, 381 deletions(-)
```

**a pure deletion of the file I had just edited**, and I pushed it. `git show
HEAD:<path>` then said `path exists on disk, but not in 'HEAD'`.

Two things to take from it:

- 🔑 **"Stage NAMED paths" caps the blast radius but does NOT prevent the
  phantom.** The named path was staged *as a deletion*. The rule protects
  against `-A` sweeping in thousands of unrelated files; it does not make the
  index trustworthy.
- 🔑 **`git add` printed a tell and I read past it:**
  `warning: could not open directory 'lib/Command/': No such file or directory`
  — for a directory that plainly exists. Any "no such file" warning about a
  path you just edited means the index is resolving somewhere else. STOP there.

✅ **Verify the commit CONTENT, not the commit's existence**, before pushing
from any submodule worktree:

```
git show --stat --oneline HEAD      # insertions must be non-zero for an edit
git show HEAD:<path> | grep <what-you-added>
```

An edit that reports only deletions is the phantom, every time. Recovery here
was cheap only because nothing had merged: delete the remote branch, drop the
worktree and branch, re-clone, redo. The clone took ~30 seconds — less than
the detour cost.
