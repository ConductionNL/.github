---
name: fleet-ci-queue-saturation-2026-08-27
description: "The fleet's slow CI was queue saturation against a 60-job Team ceiling, not slow checks — plus the branch protection that does not exist"
metadata:
  node_type: memory
  type: project
  originSessionId: 72a16f3d-8307-4769-a16e-8a7b50704bf4
  modified: 2026-08-27T18:33:54.155Z
  hub: hub_programmes
  visibility: public
---

**Started 2026-08-27.** Diagnosis, measured across the 21 swept repos:

- A Code Quality run does **~38 job-minutes** of work; its longest job is **16 min**
  (Playwright). Median successful run: **78.5 min** wall clock. **~96% of the wall
  clock was queueing.** Making checks faster buys almost nothing.
- The constraint is the GitHub **Team plan's 60 concurrent jobs**, and the account
  really was on it: replaying **step-derived** intervals of 5,108 executed jobs (all
  workflows, 21 repos, 13:00-15:00 UTC) gives **peak 61, p99 57**. A run was observed
  **425 min** old and not started.
  ⚠️ Two earlier numbers here were WRONG and were reported before being checked —
  "53/78 running" (a 4-minute poll that smears) and "442" (cancelled-while-queued
  jobs have no steps but a real interval). See
  [[measuring-ci-concurrency-two-ways-that-lie]].
- Demand: 1,036 CQ runs in one day × 38 = ~10.9 slot-hours against ~9 in a workday —
  before the other ~76% of runs (Merge Hygiene, l10n, Release, Spec Validation…).

**Four amplifiers:** 659 of 2,106 runs (31%) were a `push` duplicating the
`pull_request` run on the same commit (the event-suffixed concurrency group from
.github#540 means they cannot dedupe); no path filtering at all, while **58%** of
sampled commits touched no `.php`/`.js`/`.vue` (mostly l10n bot writebacks and
committed build transcripts); ~34 jobs/run mostly setup; 28% of runs cancelled.

**Shipped:** P1 push-trigger narrowed to default branches (21 apps) · merge-hygiene
added to humaniq+versioniq which had none · P5 build transcripts untracked (6 apps) ·
.github#596 `enable-path-filtering` + `reduce-pr-matrix` · #599 `consolidate-tool-legs`.
All shared-workflow switches default OFF.

✅ **P1 VERIFIED IN PRODUCTION** (same day, 3h after merge): feature-branch push
runs fell **26/h → 4/h**, pull_request runs held (35/h → 26/h). ⚠️ **A TRIGGER
CHANGE APPLIES PER BRANCH, NOT PER REPO** — GitHub evaluates `on:` from the file
AT THE PUSHED COMMIT, so every branch cut before the merge keeps the OLD globs
until it merges or rebases. All 12 residual runs were exactly those. The residual
decays to zero on its own; do not diagnose it as the fix failing.

🔴 **THE BRANCH PROTECTION DOES NOT EXIST, AND quality.yml SAYS IT DOES.** The
workflow justifies design decisions with "`quality / Quality Report` is a required
context on main and beta in all 25 fleet repos". Measured: **main 17/21
UNPROTECTED, beta 18/21 UNPROTECTED**, development required only the cheap
`Conflict markers and PHP syntax`, humaniq+versioniq required nothing.
`quality / Quality Report` was required in **ZERO** repos. dossiq/pipelinq/thematiq
name contexts nothing emits (bare `PHP Quality` vs the real
`quality / PHP Quality (psalm)`) — permanently-pending gates.
So the 78-minute suite gated nothing, and security failures blocked no merge.

⚠️ **Ordering:** thematiq's beta requires `quality / PHP Quality (phpcs)` — a REAL
name that `consolidate-tool-legs` renames to `(all)`. Move it to
`quality / Quality Report` BEFORE enabling that input there.

⚠️ **My own merge sweep took the queue from 278 to 631 queued runs in one hour** —
519 of them created in the hour I was merging. See [[a-merge-sweep-can-outrun-its-own-ci]]: stop
merging, drain, THEN measure. Related: [[set-e-is-suspended-in-a-function-tested-by-or]].
