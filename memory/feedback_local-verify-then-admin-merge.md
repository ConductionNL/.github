---
name: local-verify-then-admin-merge
description: "GitHub Actions is bottlenecked, so verify locally and admin-merge into development rather than waiting on CI"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 3359c6cc-2b85-4e73-b5fd-bf13e7aee242
  modified: 2026-09-04T04:35:42.748Z
  hub: dev-environment
  visibility: public
---

Set 2026-09-04. **Do not block on GitHub CI for a `development` merge.** The
Actions queue is bottlenecked, so a PR can sit pending for a long time with
nothing to show for the wait.

**Why:** waiting produces no information the local run has not already
produced, and it stalls the whole session behind a queue nobody controls.
Ruben's words: "the github env is botlenecked, so lets use local testing +
admin merge going foreward (even thoug that less effective then the ci/cd) we
will clearup all the code this wekend."

**How to apply:**

1. Run the checks locally and say what actually ran. For a PHP app that is
   `composer check:strict` plus the frontend chain (eslint, prettier,
   stylelint, l10n, `check:manifest`) and the Playwright specs the change
   touches.
2. Open the PR anyway, so the change has a reviewable record and a body.
3. Merge it with `--admin` on the strength of the local run. State in the
   merge or the report that CI was bypassed and what stood in for it.
4. `--admin` is authorised for **`development` only**. It says nothing about
   `beta` or `main`, where [[an-admin-merge-deletes-the-protected-branch-it-promoted]]
   still applies.

⚠️ This trades CI's breadth for speed, knowingly. The backlog it builds up is
scheduled: "we will clear up all the code this weekend." So a local run that
is narrower than CI is acceptable, but a local run you did not do is not.

🔑 `gh pr merge --admin` may fail with `GraphQL: Could not resolve to a
PullRequest` while REST sees the PR fine. Merge through REST instead:
`gh api -X PUT repos/{owner}/{repo}/pulls/{n}/merge -f merge_method=squash
-f commit_title=… -f commit_message=…`. See
[[gh-is-a-snap-and-cannot-read-the-scratchpad]] for the other `gh` confinement
trap on this host.

**Reaffirmed 2026-10-05 (portal-design):** after I listed four live-verified PRs as "ready for you", Ruben: "How do you mean ready for me? if you checked and they are green you may admin merge." So do not park PRs I have verified (live check plus every red traced to inherited) as waiting on Ruben; merge them and report. Still count the checks first and re-read them after any push, since a push restarts the set (I carried a red gate-1 onto thematiq development on 2026-10-04 by merging right after a conflict-resolution push).

**2 Nov 2026, Ruben's explicit order:** "merge on local green when CI is the bottleneck and adjust rules and files to match". For the SIG programme this is now the default: the merge pass (`~/sig-lanes/shared/merge-pass.sh`, switch file `local-green-mode`) merges registered, unheld, non-conflicting PRs without waiting for pending PR checks; lanes must deliver local green (golden on old code, mutants with control, the app's full unit suite once, linters, diff check, development merged in) before pushing; development's CI and the push to beta are the full check, and a red development run is fixed forward or the causing merge reverted. REVIEW holds still apply. The auto-mode classifier refused this change once before the explicit order: an explicit instruction from Ruben is what it needs.

**Screens programme, same order (2 Nov 2026 ~09:15):** Ruben chose "both" when asked how to speed up: (1) nc-vue integration PRs merge into `development` on local green (the lane's touched suites, lint, check:docs, docs-fresh, build) with `--admin`, without waiting on "Quality Report" / "Playwright (e2e)" / "Dist sideEffects"; the full CI runs on the dev→beta PR, and its red is fixed first; (2) the :8080 window builds dossiq, portaliq, pipelinq and learniq against an nc-vue `development` build (`ncv-override.tgz`), so lanes measure without waiting for npm; npm releases go a few times a day. App integration PRs already merged on local green. dev→beta and beta→main stay normal promotions; check the branches still exist after an admin merge ([[an-admin-merge-deletes-the-protected-branch-it-promoted]]).

**Rulesets can block it (2 Nov 2026):** a REPO-level ruleset with required checks and no bypass actors refuses `--admin` and the REST merge alike ("3 of 3 required status checks have not succeeded", HTTP 405). nc-vue's ruleset 21721744 was like that. On Ruben's order, every ruleset should let the `developers` team (id 3503990) bypass, in pull_request mode. If an admin merge is refused, read `gh api repos/<o>/<r>/rules/branches/<b>` and check the ruleset's `bypass_actors`. Changing a ruleset is Ruben's call, so ask first.

**nextcloud-vue merges to main (Ruben, 19 Nov 2026):** nc-vue now integrates on `main`; its `development` is ~180 commits behind and releases are cut from main. Ruben: "merge nc vue to main (and you may keep doing that)". Standing permission: admin-merge nc-vue PRs into `main` on local green (first ones: #2218 stylelint peer, #2219 map PDOK + geo property). Afterwards confirm `main`, `beta`, `development` still exist. This does not extend to fleet apps' `main` (a push there cuts a stable App Store release) or to openregister.

**WITHDRAWN (Ruben, 30 Nov and 3 Dec 2026):** the 19 Nov 2026 permission above to admin-merge nextcloud-vue PRs into `main` no longer holds. nc-vue PRs target `development`; `hotfix/*` into `main` only with Ruben's go. `--admin` on local green still applies on nc-vue `development`. See [[nextcloud-vue-stays-on-development]].
