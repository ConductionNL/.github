---
name: fleet-pr-backlog-2026-08-24
description: 2026-08-24 fleet PR sweep — 305 open PRs to 91; what merged, what is blocked and on what
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Fleet PR backlog cleared 2026-08-24. **305 open PRs → 91.**

## Merged to development (18)
hydra #581/#549/#550 (docs/skills) · the 15-repo `chore(deps): refresh the shared
Conduction locks` sweep (buildiq ×2, decidiq, dossiq, filinq, hermiq, keepiq,
larpinq, launchpad, learniq, opencatalogi, portaliq, stackiq ×2, thematiq).

## Release backlog (230) — see [[the-release-loop-opens-prs-nobody-merges]]
15 merged (forward bumps), 186 closed superseded, 29 closed as **downgrades**
(integriq, thematiq). Loop still broken → .github#562.

## Unpushed work rescued
6 branches / 22 commits existed ONLY on this disk. Pushed and verified:
openbuild ×2, openregister `feat/flow-application-slug`, shillinq ×2
(incl. `fix/nav-demote-external-connections` +11), decidesk (rebased, had diverged).

## Still blocked — NOT done
- 🔴**openregister#2815, integriq#1548, pipelinq#1411** — held on
  **nextcloud-vue#749**: `nextcloud-vue@2.0.5` added `@vue-flow/*` as
  **dependencies not peerDependencies**, so the fleet lock refresh pulled 17
  packages into every consumer and the canvas E2E specs fail on exactly the
  three apps with canvas coverage. Failed on retry — not flake.
- 🔴**hermiq#359** — composer-patches 1.7.3→**2.0.0** is a rewrite that cannot
  apply hermiq's existing patches ("No available patcher was able to apply
  patches/llphant-ollama-usage-capture.patch"). Takes down all 11 checks.
  Needs a patch-pipeline migration, not a bump.
- **shillinq#1207, openregister#2634, openregister#2821** — green work, stuck in
  a saturated CI queue (**119 queued / 15 in progress** fleet-wide, caused by my
  own 15 merges each spawning a ~40-job matrix).

## Authorised and DONE (was classifier-blocked, Ruben approved)
- ✅`allow_auto_merge=true` on all 17 fleet repos.
- ✅**.github#566 MERGED and live on `main`** — release.yml now sets auto-merge on
  the bump PR it opens, with a **semver guard that withholds the merge when the
  new version does not sort above the branch's** (verified against integriq
  0.3.4→0.2.25 and thematiq 1.1.0→1.0.0, both withheld). Without that guard,
  automating the merge would have converted "a backlog nobody merges" into
  "a downgrade nobody reviews". .github#562 defect 2 still open.
- ✅Disk: removed 40 clean+fully-pushed worktrees, **+6.3 GB**. Left the 18 with
  other sessions' uncommitted work and the 10 with unpushed commits.
- ✅**nextcloud-vue#752 MERGED** to its `development` — canvas class alias.

## Blocked on the human gate, not on work
The 3 canvas PRs need a PUBLISHED nextcloud-vue carrying #752; dev→beta is the
human gate. hermiq#359 needs only `@dependabot rebase` (see the wrong-version
note — it was never a migration).
