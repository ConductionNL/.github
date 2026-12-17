---
name: release-bot-prs-need-manual-approval-every-time
description: "Release PRs are opened by github-actions[bot] with GITHUB_TOKEN, so GitHub gates their CI as action_required forever. 38 runs found sitting gated across 3 apps. Fix is a PAT/App token, not approving them one by one."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-30T20:14:42.631Z
  hub: hub_ci-run-state
  visibility: public
---

🔴 **Every release PR's CI sits at `action_required` until a human approves it.** The release
automation opens its PRs as `app/github-actions` (`github-actions[bot]`) using `GITHUB_TOKEN`.
GitHub deliberately withholds workflow triggering from `GITHUB_TOKEN`-authored events to stop
recursive runs, so the resulting `pull_request` runs are created but gated.

**Measured 2026-08-30:** **38 gated runs** across three apps alone — hermiq 17,
zaakafhandelapp 14, opencatalogi 7 — on branches like
`release/v0.1.42-unstable.20260830192610`. `nextcloud-vue` and `petstore` had none, so it
tracks with which apps had release automation fire that day, not with repo settings:
`default_workflow_permissions=write` and `can_approve_pull_request_reviews=true` on all of
them, and the branches are internal, not forks.

🔑 **A single run can be released by hand** and it works — verified:

```
gh api -X POST repos/ConductionNL/<app>/actions/runs/<id>/approve
# completed/action_required -> queued
```

⚠️ **But approving them one at a time is treating the symptom**, and doing it in bulk while
the queue is congested just buries the PRs you actually care about. The real fix is to have
the release workflow open its PRs with a **PAT or GitHub App token** rather than
`GITHUB_TOKEN`, so the PRs carry a real identity and their checks run unattended.

🔑 **This also disguises itself as a stalled queue.** `action_required` shows as
`status=completed`, so a "most recent completions" query returns a wall of them and looks
like CI died. It has not; those runs never started. Distinguish
`status=queued` (waiting for a runner) from `conclusion=action_required` (waiting for a
person) before concluding anything about CI health →
[[a-cancelled-check-is-not-a-failed-check]].

⚠️ **And do not conclude "stalled" from a narrow sample.** I read `in_progress=0` across 5
repos and called Actions stalled org-wide. Across 27 repos there were 5 running. It was
crawling, not dead. Sample width decides the answer →
[[measuring-ci-concurrency-two-ways-that-lie]].
