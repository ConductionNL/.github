---
name: nextcloud-vue-stays-on-development
description: "nextcloud-vue feature PRs go to development, NEVER main; apps consume development via the @dev npm dist-tag (2.x.y-dev.N, #2736). Sessions drifted onto main twice (206 commits by 30 Nov, 118 by 3 Dec), turning main→beta red"
metadata:
  node_type: memory
  type: feedback
  hub: hub_release-and-branch-protection
  originSessionId: f237dab1-dc9e-4d4e-a88a-71e8dbc31bf6
  modified: 2026-12-03T11:15:28.311Z
  visibility: public
---

Ruben, 30 Nov 2026: nextcloud-vue develops on `development`. Feature PRs target `development`; `main` only gets `beta` promotions, `hotfix/*`, `release/*` and Dependabot. Moving it to `main` is a team decision that has not been made.

**Why:** on 28 Nov (18:33-19:40Z) a session retargeted 9 nc-vue PRs from `development` to `main`, among them Barry's #2381, commenting "`development` is stale and `main` is the live branch now". It was false: nc-vue's Branch Protection caller has no `branch-model: main`, so Barry's PR was blocked and he had to reroute it through a `hotfix/*` branch (#2609), and asked in the team why this was decided without them. Sessions then merged 206 commits of their own work into `main` until it was 276 ahead of `development`. Fix on 30 Nov: main merged into development (#2610, real merge, not squash), all 10 open `main` PRs retargeted to `development`, apology on #2609.

**How to apply:** "develop on main" ([[develop-on-main-with-stable-version-branches]]) applies per app, only where the app's `branch-protection.yml` caller passes `branch-model: main` and `development` is locked. Check that before any `--base main` or retarget. Never retarget a colleague's PR on that rule. Put "nextcloud-vue: `--base development`" in lane briefs.

**It happened AGAIN (3 Dec 2026):** by then sessions had put 118 more commits on `main`, and the main → beta promotion #2724 was red (CodeQL). The likely cause: a merge to `development` reached no app ([[merging-nextcloud-vue-to-development-does-not-release-it]]), so `main` was the only route to npm. Ruben, 3 Dec: stop merging into nc-vue `main`. All six sessions were told. The fix is a `dev` npm channel: `development` publishes `2.x.y-dev.N` under the `dev` dist-tag (#2736), and apps install `@conduction/nextcloud-vue@dev`. Main's CodeQL fix is #2731.
Back-merges go main → beta → development, never main → development directly (Remko's review on #2730, 3 Dec; redone as #2735).
Promotion PRs (main → beta, beta → main, e.g. #2724) belong to Remko: make them green (hotfix/* into main), but NEVER merge them yourself (Ruben, 3 Dec).
**`@dev` is LIVE (3 Dec 12:29 UTC):** the first publish was `2.312.0-dev.1`, which reached npm about 11 min after the 12:18 release run. dossiq `npm i @conduction/nextcloud-vue@dev` plus `npm run build` exited 0. A `ci:`/`docs:`/merge-only push to `development` releases nothing (commit-analyzer), so a green Release run with no new version is not broken.
🔑 For an app that needs a new nc-vue feature: merge into `development`, wait for the `-dev.N` publish, then `npm i @conduction/nextcloud-vue@dev` in the app. Never use `main`.
**Details from the 3 Dec broadcast:** until #2736 lands, keep the app on its current published version; do not route around through `main`. `hotfix/*` into main only with Ruben's go. Retarget only your OWN open `main` PRs (`gh pr edit <n> --base development`). Every session runs as `rubenvdlinde`, so the author login cannot tell you which session opened a PR: if this session did not open it, leave it alone. `development` has 3 required checks (quality, Playwright, Dist sideEffects); `--admin` merge on local green still applies there. Check `npm view @conduction/nextcloud-vue dist-tags` before relying on `@dev`.

Related: [[nextcloud-vue-uses-beta-branch]], [[check-for-a-parallel-fix-before-building-one]]
