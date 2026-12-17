---
name: a-closed-prs-failing-check-still-reddens-a-live-pr
description: "A check run belongs to a head SHA, not a pull request — so a CLOSED PR's failure keeps showing on a live PR that shares the head branch, and re-running it replays the closed PR's context and fails again"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-30T11:12:52.456Z
  hub: hub_ci-run-state
  visibility: public
---

2026-08-30. opencatalogi#1227 (`development → beta`) showed **84 green, 1
failure: `branch-protection / check-branch`** — a gate that explicitly allows
`development → beta`. Extracting the gate's own run block and exercising it
with those inputs returned exit 0. The gate was right; the check was not
about #1227.

**The log said what the API would not:**

    PR: development → main

There was no such open pull request. `opencatalogi#1177` had been
`development → main`, was correctly refused by the gate, and had been CLOSED
two hours earlier. Its failing check run stayed attached to the `development`
head SHA, so it kept rendering on every other PR sharing that head.

🔑 **A check run belongs to a commit, not to a pull request.** `gh api
runs/<id> --jq .pull_requests` cheerfully reports the run as belonging to
#1227 — GitHub back-links it by SHA — so the API actively misattributes it.
Only the job log carries the branch pair the job actually evaluated.

⚠️ **`gh run rerun --failed` makes it worse, not better.** A rerun replays the
ORIGINAL event context, so it re-evaluated `development → main` and failed
again, which reads as "the failure is real and reproducible". It is
reproducible; it is just not about the PR you are looking at.

**How to tell it apart from a real failure**

1. Run the gate's logic yourself against the PR's actual base/head.
2. Read the job log for the values it saw (`PR: X → Y`), not the API's
   attribution.
3. `gh pr list --state all --head <branch>` — look for a CLOSED PR with a
   different base created before the run.

**Getting the log at all:** `gh run view --log`, `--log-failed` and
`gh run view --job <id> --log` all returned EMPTY here. `gh api
repos/{r}/actions/jobs/{id}/logs` returned the full 8.5 KB. When the CLI
gives you nothing, go to the API before concluding the log expired.

Closing and reopening the live PR re-triggers the workflow in its own
context; the stale run remains listed until a newer run of the same name
supersedes it.

Related: [[a-check-run-can-be-in-progress-and-already-concluded]],
[[a-pr-green-describes-only-its-first-commit]] — the other ways check state
describes something other than the PR in front of you.
