---
name: squashing-a-promotion-pr-reverts-the-targets-commits
description: A branch-to-branch promotion PR must be merged with a MERGE commit — squashing it applies the diff and silently reverts every commit the target branch has that the source lacks
metadata:
  node_type: memory
  type: reference
  originSessionId: 1dc07e4d-ce7a-43ea-9609-e468fcb93429
  modified: 2026-08-29T16:46:55.112Z
  hub: hub_ci-stale-world
  visibility: public
---

**Squash-merging a promotion PR reverts the target branch.** A promotion
(`development → beta`, `beta → main`) is a branch-to-branch PR, and the two
branches diverge in BOTH directions: the release branch carries version bumps
and hotfixes that never went back to `development`.

Squash applies *the diff*, so every commit the target has and the source lacks
is undone in one commit that looks like a routine release.

Measured on `ConductionNL/nextcloud-vue`, 2026-08-29:

```
compare/beta...development  ->  ahead_by=1  behind_by=25
```

One commit to ship, **25 that a squash would have deleted**. My default merge
helper uses `--squash --admin`, which is right for a feature PR into
`development` and wrong here.

🔑 **Check the repo's own history before merging a promotion** — the parent
count is the tell:

```bash
sha=$(gh api repos/$O/$R/pulls/$N --jq .merge_commit_sha)
gh api repos/$O/$R/commits/$sha --jq '.parents|length'   # 2 = merge, 1 = squash/rebase
```

All four prior promotions in that repo (#848, #849, #851, #852) were **2-parent
merge commits**. Use `gh pr merge --merge`, never `--squash`.

🔑 `behind_by` is the number to read, not `ahead_by`. A promotion that is
"ahead by 1" sounds trivially safe and says nothing about what squashing would
destroy.

## The npm consequence that makes promotion necessary at all

Consumer apps depend on `@conduction/nextcloud-vue` with a **caret**
(`^2.19.0`), which resolves to the `latest` dist-tag and **excludes
prereleases**. So a fix merged to `development` reaches no consumer until it is
promoted through `beta` to `main` and published as a stable version. Landing the
fix is not shipping it — see
[[a-shipped-step-dated-before-its-users-reaches-nobody]].

Related: [[a-promotion-diffed-against-its-target-measures-the-wrong-thing]] ·
[[hub_git-safety]]

## ⚠️ THE OTHER HALF: A SQUASHED **SYNC** LEAVES THE NEXT MERGE JUST AS BLOCKED

2026-08-29, openregister. The promotion `development -> beta` (#2976) was
`dirty`: development was **21 commits behind** beta and both had bumped the
version, so every attempt conflicted on `appinfo/info.xml` + `openapi.json`.

The fix is to sync beta back into development first. I did — and my auto-merge
watcher merged that sync with `--squash`, because it squashes everything into
`development` by default. Afterwards:

```
is beta an ancestor of development?  NO
development ahead=47 behind=21       #2976 mergeable=false/dirty
```

**A squash copies the FILES and discards the RELATIONSHIP.** The 8 changed
files landed, so the sync looked successful by every content check — and the
merge base never moved, so the promotion stayed exactly as blocked as before.
One wasted CI cycle, and the "fix" was indistinguishable from a real one until
the promotion was retested.

Redone as a real merge commit the PR changed **0 files** — pure ancestry — and
immediately:

```
is beta an ancestor of development?  YES
development ahead=50 behind=0        #2976 mergeable=true
```

🔑 **`behind_by` and `git merge-base --is-ancestor` are the test; a green PR
and the right file contents are not.** A 0-file merge commit is not a no-op:
recording the ancestry IS the payload.

🔑 **Teach the watcher the difference.** An auto-merger that hardcodes
`--squash` will silently do this to every sync and promotion it touches. Branch
into long-lived branches (`beta`, `main`) and syncs back from them must use
`--merge`.
