---
name: submodule-worktrees-inherit-core-worktree
description: "In apps-extra submodules, EVERY git worktree inherits the shared core.worktree pointing back at the main checkout — so `git status` in a worktree reports every tracked file as DELETED. I read that as '39 worktrees are already-emptied shells' and nearly used it as a disk-cleanup safe-test."
metadata:
  node_type: memory
  type: reference
  originSessionId: d9e7a3e6-8f7c-40da-8dda-fa5cf8460afe
  modified: 2026-08-14T14:09:48.592Z
  hub: hub_git-safety
  visibility: public
---

⚠️🔥🔥🔥 **`git status` inside an apps-extra submodule worktree reports EVERY
tracked file as deleted (` D`), even when the worktree is fully populated.**

The submodule's SHARED config sets `core.worktree = ../../../openregister`, which
resolves relative to the module dir and therefore points every worktree back at
the MAIN checkout. `extensions.worktreeConfig = true` is set, but a per-worktree
override is NOT written by `git worktree add`. Diagnose with:

```
git rev-parse --show-toplevel     # returns .git/modules/openregister, NOT your worktree
git config core.worktree          # ../../../openregister  (shared — this is the bug)
git config --worktree core.worktree   # empty = no override
```

**Fix, per worktree, once:**
```
git config --worktree core.worktree /abs/path/to/your/worktree
```
After that `git status` shows the real change set and you can commit normally.

🔑 **The failure mode is that it looks like DATA LOSS, not like a config quirk.**
On 2026-08-12 I ran a disk-cleanup audit over 39 openregister worktrees using
`git -C "$wt" status --porcelain | wc -l` as the "is it dirty?" safe-test. Every
single one returned 6,400–7,300 lines. I diagnosed one (`or-minver`: 7,249 ` D`,
16 `??`) and concluded **"these worktrees are already emptied shells — a previous
cleanup rm'd the contents and left the registrations"**, and said so to the user.

That was wrong. `or-minver` was **233 MB with `lib/` fully intact**. What I had
actually measured was this artifact — `git` diffing the index against the main
checkout's path, not against the worktree I passed with `-C`.

⚠️ **`git -C <wt>` does NOT protect you.** The cwd is right; the resolution is
still driven by the shared `core.worktree`. This is the whole trap: the command
looks correctly scoped.

🔑🔥 **A test whose verdict is IDENTICAL for all 39 candidates is not a test.**
The tell was there — a "dirty" count in the thousands, unanimous across every
worktree including freshly-created ones, is a rig failure, not a finding. Ask of
any sweep that returns one verdict for everything: *what input would make these
differ?* (Same lesson as [[phpmd-baseline-autodiscovered-self-comparing-test]].)

⚠️ Had I acted on it, the "safe" test would have been inverted: it would have
marked genuinely dirty worktrees as clean-and-deletable. No worktrees were lost —
I only removed one I had created myself minutes earlier — but the reasoning was
one step from destroying other agents' work. See
[[parallel-agent-worktrees]] and [[no-destructive-git]].

## 🔴🔥🔥🔥 2026-08-14: IT IS NOT JUST `status` — `git stash` WRITES THE MAIN CHECKOUT

I hit this again with the fix already written above, and the second form is far
worse than a misread. **Every** command in such a worktree resolves against the
main checkout, including the ones that MUTATE it:

    git stash push -- lib     # stashes the MAIN checkout, not your worktree
    git stash pop             # pops into the MAIN checkout

⚠️🔥 **And the stash list is SHARED and CONTENDED.** If the `push` is a no-op —
which it will be, because your edits are in the worktree and the main checkout
is clean — then the paired `pop` takes **stash@{0}, which belongs to another
agent**, and applies it to the shared checkout. Here stash@{1} was literally
labelled *"PRESERVED … other agent's staged revert (146 files, ~14k deletions).
Not mine."* One slot away.

🔑 The tell was the same one as last time and I explained it away: `git status`
reported **6,840 deletions in a worktree created ninety seconds earlier**, while
`ls` showed 22,874 files present. Nothing lost this time — main checkout clean,
all 6 stashes intact — but only by luck of ordering.

✅ **Do not use `git stash` (or `git worktree`) for submodule work unless you
have run `git config --worktree core.worktree /abs/path` FIRST.** For a change
you intend to deploy to the bind-mounted instance anyway, just branch in the main
checkout — fewer moving parts and the instance picks it up.

## ⚠️🔥🔥 `git status 2>/dev/null | wc -l` READ AS 0 = "CLEAN" WHEN IT HAD FAILED

Same session: a root-owned `.phpunit.cache/` (written by a container run) made
`git status` **fail**, `2>/dev/null` swallowed the error, and `wc -l` returned
**0**, which I reported as a clean tree. The tree actually held **127 modified
files, 121 of them deletions** — the checkout was a stale snapshot, and
`lib/Db/FlowTriggerMapper.php` was missing from the RUNNING instance while
`FlowLocator` still referenced it.

🔑 **Never let a survey silence stderr and count lines.** Check the exit code, or
print the error. A failed check and a clean result are the same empty string.

Related: [[run-phpunit-in-a-worktree-copy-vendor]] (copy vendor, never
symlink) — a worktree also needs `git config --worktree core.worktree` set before
`git add`/`commit` will see anything. [[parallel-agent-worktrees]].
