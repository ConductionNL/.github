---
name: gh-cli-reports-absence-as-success
description: "Three distinct ways the gh CLI makes an absent verdict look like a passing one, and the readings that fix each"
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-16T21:13:30.250Z
  hub: hub_ci-run-state
  visibility: public
---

Three independent `gh` failure modes, all measured on 2026-08-16 across ten repos.
Each turns **absence** into something that reads as **success**. Every one of them
produced a wrong conclusion before it was caught.

**1. `gh run view --log` / `--log-failed` returns EMPTY and exits 0.**
`gh` is a confined snap here. On a genuinely failing job it returned 0 bytes (or
only the snap's stderr warning) with exit status 0. Every one of ten agents hit
this. The same job read via `gh api repos/<owner>/<repo>/actions/jobs/<id>/logs`
returned **488 KB**; other measured pairs: 0 → 1212 lines, 0 → 327,758 bytes,
0 → 273,902 bytes. **Use the API form and assert a byte/line count before
concluding anything.** "No errors in the log" and "no log" are otherwise identical.

**2. `gh run view --json jobs` reports `conclusion: ""` — an empty string, not
`null` — for unfinished jobs.** A filter on `!= null` counts queued cells as done
and prints blank verdicts, which read as passes. This also broke my parity script
at a deeper level: it took the latest `development` run **without asserting the run
was completed**, so still-running baseline jobs matched neither `"failure"` nor
`"success"` and silently read as *not failing* — producing a false `REGRESS` on
shillinq#878 across **9 jobs**. Re-run against a completed baseline the same PR
read `IMPROVES, 11 failing vs 13`. Filter `--status completed`, and refuse if any
baseline job has an empty conclusion.

**3. `gh run view --json jobs` does not list a downstream job until it is
created.** `Quality Report` was simply **absent** from a 33-job list — not pending,
absent. Absence is not a verdict.

**The waiter that works: `gh pr checks --json bucket`.** Poll that for the settle
condition; use `gh run view` only for detail afterwards.

Related: a check-run whose name still contains a literal `${{ matrix.* }}` is a
**leftover from a run cancelled before the matrix expanded** — it coexists with the
real expanded cells and does NOT mean the matrix never ran (verified on
portaliq#151, where it was CANCELLED while all six cells succeeded). Treating it as
a verdict produced five false refusals across five repos.

See [[a-workflow-that-never-started-is-not-a-failing-job]],
[[cancelled-is-not-failed-and-red-bases]],
[[my-own-merge-guard-read-empty-as-pass]],
[[actions-echoes-script-source-into-the-log]].
