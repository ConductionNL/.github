---
name: shared-checkout-branch-switched-under-me
description: "A parallel session in the shared apps-extra checkout can switch its branch OR pull away your uncommitted edits; the app dirs are submodules, so the recovery is a clone, never a worktree"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T15:31:12.645Z
  hub: hub_git-safety
  visibility: public
---

The apps-extra checkouts are **shared with other concurrent workstreams**. On
2026-08-15 `portaliq` was switched from my `feat/portaliq-headless-cms` to
someone else's `fix/local-lib-guard-semver` **while I was working in it**, with
their uncommitted edit to `webpack.config.js` in the tree.

🔴🔥🔥🔥 **NOTHING ANNOUNCES THIS.** `git status` prints a normal ` M file`.
Every command after it — greps, builds, `git show HEAD:…` — describes THEIR
tree while reading as if it described mine. I spent several rounds "discovering"
that my own committed fix had vanished; it had not, I was reading a different
branch.

🔑 **`git branch --show-current` before trusting any working-tree measurement**,
and again before any commit. I only caught it because two greps of "the same
file" disagreed — the disagreement was the signal, not noise.

## What it cost, and the one thing that saved it

I ran `npx prettier --write webpack.config.js` on THEIR uncommitted work. Only
cosmetic, and preserved a copy first, but it was their file to change.

Nothing was lost only because **every one of my commits was already pushed**.
🔑 In a shared checkout, push early — an unpushed commit lives in a tree
somebody else can move out from under you.

## 2026-09-02: a parallel `git pull` ate my UNCOMMITTED edits

Same directory (`apps-extra/procest`), different mechanism and no branch switch
to notice. Another session ran `git pull --ff-only origin development`; my
uncommitted edits to `src/manifest.json` and `src/menu-layout.json` were simply
gone, `git status` listed only the files they had not touched, and HEAD had
moved forward by a commit that changed the very menu I was editing.

🔑 **The tell was a measurement contradicting itself**: a script I had just run
successfully reported the pages it deleted were present again. Re-run a cheap
assertion after any long gap in a shared checkout.

## Doing work on your own branch afterwards: CLONE, do not worktree

🔴🔥 **`apps-extra/<app>` is a SUBMODULE.** `.git` is a FILE pointing at
`apps-extra/.git/modules/<app>`, so `git worktree add` from inside it writes the
tree INTO the git dir and destroys it
([[a-git-worktree-of-a-submodule-destroys-the-submodules-git-dir]]).
The advice this memory used to give here was wrong for exactly that reason.

🔑 **Check first, every time**: `ls -l .git` (file, not dir) or
`git rev-parse --git-dir` (answers `…/.git/modules/<app>`).

Use a plain clone instead, which touches their checkout not at all:

```sh
git clone --no-hardlinks -q <shared-path> ~/gate19-worktrees/<name>
cd ~/gate19-worktrees/<name>
git remote set-url origin https://github.com/ConductionNL/<repo>.git
git fetch -q origin development
git checkout -b <my-branch> origin/development
npm ci        # node_modules is not cloned
```

⚠️ Inside the clone, NEVER probe with `git stash` + `git checkout <ref> -- src/`
to answer "was this pre-existing?" It reverts your own tree. Ask the question
with `git show <ref>:<path>` piped to a parser instead, which reads without
writing. I did this and had to recover via `git reset --hard HEAD && git stash pop`.

⚠️ `ln -s ../portaliq/node_modules` into the worktree for `npx prettier`/eslint,
and REMOVE the symlink before `git add` or it shows up as untracked.
⚠️ `node --check <file>` inside a compound command hung a 2-minute Bash call
twice — run it alone or not at all.

Related: [[no-branch-switch]] · [[parallel-agent-worktrees]]
(reclaim only what YOU created) · [[run-phpunit-in-a-worktree-copy-vendor]].
