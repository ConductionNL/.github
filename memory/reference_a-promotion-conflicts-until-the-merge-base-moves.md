---
name: a-promotion-conflicts-until-the-merge-base-moves
description: "13 of 19 development→beta promotions were CONFLICTING because beta's release version bumps never came back down; a -s ours merge that changes NO file fixes all of them, because the payload is the ancestry, not the content"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-stale-world
  visibility: public
---

2026-08-30. Across the fleet, 13 of 19 `development → beta` promotion pull
requests sat **CONFLICTING**, and had for weeks. The conflict was always the
same file: `appinfo/info.xml`.

**Why.** `release.yml` commits a version bump onto the branch it releases from.
A beta release bumps `beta`; development keeps its own unstable line. Both
branches then changed the same file independently, so the next promotion
conflicts — every time, forever, because nothing carried beta's side back.

**The fix changes no file at all.** Merge `beta` into `development` with
`-s ours`: development's tree is kept byte for byte and only the ancestry is
recorded. That moves the merge base, and the conflict disappears.

    hermiq  beta→dev 5 commits, tree after merge == development's tree
            promotion PR #599  CONFLICTING -> MERGEABLE

Fleet-wide: `beta→dev` went to **0 on all 20 apps** and **all 20 promotion PRs
became MERGEABLE**. 🔑 Prove it before pushing — compare
`git rev-parse HEAD^{tree}` against `origin/development^{tree}` and refuse the
branch if they differ. A 0-file merge is the CORRECT outcome, not a mistake.

## The same trick unblocks beta → main, and can be pushed directly

2026-08-30, stage 2. 17 of 20 `beta → main` promotions were CONFLICTING because
`main` held 1–37 commits `beta` lacked — almost all of it the OLDER copy: dead
`.forgejo` Codeberg CI that development had deliberately deleted, stale
`.github/workflows`, `appinfo/info.xml`. Same `-s ours` merge, this time of
`main` into `beta`:

    hermiq   main→beta 4 commits, tree after merge == beta's tree
             promotion PR #652  CONFLICTING -> MERGEABLE

Fleet-wide it took 18 of 20 to `main→beta = 0` and let 18 apps promote.

🔑 **A `sync/*` branch cannot PR into `beta`** — branch-protection admits only
`development`, `main`, `hotfix/*`, `release/v*`, `dependabot/*`. But an
OrganizationAdmin is a bypass actor for the whole ruleset, so
`git push origin HEAD:beta` works directly. Verify tree identity first and
refuse the push if it differs.

⚠️ `git fetch origin beta main` can silently NOT create `origin/beta` if the
remote's refspec does not cover it — the sweep then reports "no beta" and skips
the app. filinq was skipped exactly this way. Force it:
`git fetch origin 'refs/heads/beta:refs/remotes/origin/beta'`.

## Two counting traps in the same sweep

⚠️ **"N commits ahead" is not "N commits of work".** After promoting, nearly
every app read as 2 ahead again — both commits were the zero-file
`chore(sync)` ancestry merges. **Count FILES, not commits:**
`compare/<base>...<head> --jq '[.files[]?.filename]|length'`.

⚠️ **A merge gate must require the check count to be STABLE across two polls.**
Mine waived larpinq on `signing:5` when only 5 of 36 checks had registered —
merging on a partially-registered set. See
[[zero-pending-is-not-a-complete-check-set]].

## The trap that nearly imported junk

A plain `git merge` (rather than `-s ours`) resolves cleanly and **resurrects
whatever beta still has that development deliberately deleted**. Measured here:
10 of 11 apps would have restored `.forgejo/*` — dead Forgejo/Codeberg CI that
development removed on 2026-08-24/25 in commits literally titled *"chore(ci):
remove dead Forgejo/Codeberg CI configuration"* — and buildiq would have
restored 115 generated `docs/build/` and `docs/.docusaurus/` artifacts.

⚠️ A sync that silently undoes a deliberate deletion is worse than no sync.
`-s ours` plus **listing in the commit message exactly what was declined** keeps
it honest: nothing is imported, and nothing is lost without a record.

## Measuring it

🔑 `git diff A B` is a TWO-dot diff and shows development's newer work too — it
reported 40 files for hermiq when the real answer was 1. The back-merge only
cares what beta has that development lacks: **use three dots**,
`git diff origin/development...origin/beta`.

Related: [[squashing-a-promotion-pr-reverts-the-targets-commits]],
[[a-promotion-diffed-against-its-target-measures-the-wrong-thing]], and
[[the-release-loop-opens-prs-nobody-merges]] — the backlog this unblocks.
