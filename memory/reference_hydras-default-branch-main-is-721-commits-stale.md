---
name: hydras-default-branch-main-is-721-commits-stale
description: "hydra's GitHub default branch is `main`, but all work lives on `development`, which was 721 commits ahead on 2026-08-30. Reading `main` reports work as missing that shipped weeks ago."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-30T09:06:23.396Z
  hub: hub_ci-stale-world
  visibility: public
---

`ConductionNL/hydra`'s **default branch is `main`, and `main` is a stale snapshot.**
On 2026-08-30: `development` was **721 commits ahead**, `main` **0 ahead**. Every
default-branch read (a fresh clone, `gh api` without `?ref=`, `git ls-tree origin/main`)
therefore describes a tree that has not moved in weeks.

**What it cost.** I concluded "PR #610 is recorded as merged but the writing skill is
not on `main`, so a merge was lost", and opened a PR to restore it. The skill files on
`development` were **byte-identical md5** to the ones I "restored". Nothing was lost;
`main` simply lacks everything. Same phase, same cause: I found `forge-api.sh` defaulting
to `${HYDRA_FORGE:-codeberg}` and wrote a fix, when `development` had already replaced
that default with a hard error, and the whole Codeberg retirement had landed in
**#517, #519, #520, #521, #600, #614**. Two PRs opened, both closed unmerged.

🔑 **In hydra, `main` answers a different question than you asked.** Before concluding
anything is absent, run `git rev-list --count origin/main..origin/development`. A large
number means `main` is not evidence of anything.

Corollaries:

- The **live skill source is neither branch.** Sessions load from the working checkout
  named in `additionalDirectories` (`apps-extra/hydra/.claude/skills`), which sits on
  whatever feature branch it was left on. Check that path on disk, not a remote ref.
- GitHub's **workflow registry lists paths that exist on no current branch.** hydra's
  registry showed `.github/workflows/hydra-image.yml` and `shellcheck.yml` as
  `disabled_manually`/`active` while `main` had neither, because they live on
  `development`. A registry entry is history plus other branches, not a statement about
  the default branch. `state: deleted` is the only entry that means gone.
- PRs targeting hydra go to **`--base development`**, matching the fleet rule, even
  though `gh repo view` reports `main` as the default.

Same family as [[i-measured-the-wrong-version-three-times]] and
[[check-for-a-parallel-fix-before-building-one]]: the query picked the answer. The fix
for both is the same one sentence, asked before writing code: *which tree does this
command actually read, and is that the tree the work lives in?*
