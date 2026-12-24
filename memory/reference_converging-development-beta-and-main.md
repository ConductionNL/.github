---
name: converging-development-beta-and-main
description: "Promotions conflict because release version bumps never come back down; the fix is a sync branch off the DOWNSTREAM ref resolving only version files to --ours, and a 0-file merge is the payload, not a no-op"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-30T08:46:49.712Z
  hub: hub_ci-stale-world
  visibility: public
---

2026-08-30. 13 of 19 open `development → beta` promotion pull requests were
CONFLICTING across the fleet, and every one conflicted on `appinfo/info.xml`.

**Why.** A release commits its version bump onto the branch it ran from
(`beta`, or `main`). Nothing carried that back down, so both branches bumped
the version independently and the next promotion collided on exactly that
file. Dependabot bumps and `hotfix/*` arrive the same way.

## The recipe that converges them

`release.yml` already had it, applied only to the app that just released.
Generalised, per hop (`main → beta`, then `beta → development`):

    git checkout -B sync/<up>-to-<down>-<ts> origin/<down>
    git merge --no-commit --no-ff origin/<up>
    for F in appinfo/info.xml openapi.json package.json package-lock.json \
             composer.json composer.lock; do
      <if F is unmerged>  git checkout --ours -- "$F" && git add "$F"
    done
    <anything still unmerged>  ->  git merge --abort, STOP for a human

`--ours` is the DOWNSTREAM side, whose unstable line is ahead of the released
one, so a version never moves backwards.

🔑 **A 0-FILE MERGE IS THE POINT, NOT A NO-OP.** A squash merge of `beta` into
`main` creates a commit `beta` does not contain even though the trees are
identical. Recording the ancestry *is* the payload — without it the merge base
never moves and the next promotion conflicts exactly as before. Most hops
changed 0 files and were still the whole fix.

⚠️ **A branch-to-branch PR (`gh pr create --head main --base beta`) cannot do
this.** It has no way to resolve the conflict, so it opens CONFLICTING, gets
NO CI at all, and sits forever. Tried first on portaliq: the direct PR opened
CONFLICTING while the sync branch merged clean.

## What it produced

    beta -> development :  18 of 20 merged, fleet-wide
    promotion PRs       :  13 CONFLICTING -> 0; all 19 MERGEABLE
    main -> beta        :  STOPPED FOR HUMAN on 17 of 20

The `main → beta` conflicts are real and outside the version files — workflow
YAML, PHP and Vue sources — because `main` is 27 to 3,038 commits BEHIND
`beta` while holding a few commits of its own. The guard refusing them is
correct; those resolve by promoting `beta → main`, not by back-merging.

## The other half: --admin

`Beta Branch Protection` and `Development Branch Protection` both set
`required_approving_review_count: 1` with **OrganizationAdmin as the only
bypass actor**. Without `--admin`, `gh pr merge` fails with *"the base branch
policy prohibits the merge"*. `fleet-friday-merge.yml` shipped without it and
merged almost nothing for weeks while reporting success — 20 of 23 real
attempts died there on 2026-08-28.

This is not a weakened gate: those rulesets require **ZERO status checks**, so
GitHub would merge a red PR. See
[[a-ruleset-review-requirement-is-invisible-to-the-protection-api]].

Related: [[squashing-a-promotion-pr-reverts-the-targets-commits]],
[[the-release-loop-opens-prs-nobody-merges]],
[[dependabot-reads-its-config-from-the-default-branch-only]].

## 2026-08-30: a promotion conflict that was NOT release drift

⚠️ **Do not assume the conflict is version bumps. Read it.** petstore's
`development -> beta` conflicted on exactly the two files this note predicts
(`package.json`, `package-lock.json`), and the diagnosis above was still wrong:
**all three branches sat at version 0.1.7.** There was no bump drift at all.

The real conflict was a dependency pin:

| branch | `@conduction/nextcloud-vue` |
|---|---|
| beta | `2.2.0-vue3.6` exact, from hotfix #42 *"unpublished nc-vue pin + CVE-2026-67434"* |
| development | `^2.9.1` |

beta had been hotfixed to an exact pin because the version it previously carried had been
**unpublished from npm**. So `--ours on version files only` would have been exactly the
wrong move: it would have kept a defensive pin whose cause was gone and held the app two
years behind on its own component library.

🔑 **Check whether the workaround still has a cause before preserving it.** `npm view` said
both resolve today (`2.2.0-vue3.6` exists; `^2.9.1` → 2.24.4), so development's side won.

🔑 **A promotion that deletes files deserves one query, not a shrug.** That same merge
carried 7 deletions including `eslint.config.js` and a custom phpcs ruleset. They were
deliberate (#57, and #71 *"adopt the shared coding standard, gate-65"*), but the check is
cheap and the failure mode is [[a-worktree-that-never-checked-out-commits-deletions]].

🔑 **A CONFLICTING promotion PR runs no CI, and its old green checks stay visible.**
petstore#22 showed 35 passing while `CONFLICTING/DIRTY` — all stale, from before the
conflict. Opening a resolved sync branch (#77) was the only way to get a real verdict.
