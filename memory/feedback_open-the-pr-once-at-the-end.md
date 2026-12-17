---
name: open-the-pr-once-at-the-end
description: Ruben — verify locally first and open the PR to development ONCE at the end; every push to an open PR re-runs the whole suite
metadata:
  node_type: memory
  type: feedback
  originSessionId: 72a16f3d-8307-4769-a16e-8a7b50704bf4
  modified: 2026-08-27T18:35:01.626Z
  hub: hub_git-safety
  visibility: public
---

**Do the work on the branch, verify it locally, and open the PR to `development`
once, at the end.** Do not open a PR early and then push into it repeatedly, and do
not open a stream of small PRs.

**Why:** `pull_request` fires on `synchronize`, so **every push into an open PR
re-runs the entire ~34-job suite on the new head**. It is not the *number of PRs*
that costs, it is the number of pushes made while one is open.

Measured 2026-08-25..27 across the 21 swept repos: **611 feature branches produced
985 pull_request runs.** 418 branches cost 1 run each; the tail did the damage —
`openregister/feat/register-descriptor-admin` alone burned **12**. Opening each PR
once, at the end, removes **374 runs (38% of all PR-event load)**, roughly half of
what the P1 trigger change saved. See [[fleet-ci-queue-saturation-2026-08-27]].

**How to apply**
- Batch the work. Run the app's own gates locally first — `composer check:strict`
  (PHPCS, PHPMD, Psalm, PHPStan), `npm run test`, the Playwright suite — then open
  the PR.
- ⛔ **DO NOT re-propose the draft-PR gate.** Adding `ready_for_review` to the
  trigger types and gating on `github.event.pull_request.draft == false` was
  offered on 2026-08-27 and Ruben **declined it**: this stays a working
  discipline, not a workflow rule. Proposing it again is re-litigating a
  settled decision.
- Rebasing/force-pushing an open PR also counts as `synchronize`. Same cost.

**Already true, do not re-litigate:** since 2026-08-27, pushing to a feature branch
runs **no Code Quality at all** — the `push:` trigger is `[main, beta, development]`
only, and feature branches get just the one-job `Conflict markers and PHP syntax`
smoke alarm on `'**'`. The suite runs on the PR, once opened. So "checks should not
run on feature branches until a PR is made" is now the shipped behaviour.
