---
name: the-jobs-api-returns-30-and-hides-the-failures
description: gh api runs/{id}/jobs returns only the first 30 jobs, so a run with more can show ALL SUCCESS while its real failures sit on page 2
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

`gh api repos/{r}/actions/runs/{id}/jobs` returns **only the first 30 jobs**.
A fleet run has more, so the query can report every job green while the actual
failures sit on page two.

Measured 2026-08-31 on buildiq, one run, two queries:

| query | jobs seen | failures seen |
|---|---|---|
| `gh api .../jobs` | 30 | **0** (27 success, 3 skipped) |
| `gh api --paginate .../jobs` | **41** | **9** — E2E Playwright, 4x PHPUnit, Newman … |

The tell was there and I nearly missed it: **exactly 30** is not a job count, it
is a page size. And the run's own `conclusion=failure` contradicted the job list
— when the summary and the parts disagree, the parts are being truncated.

Re-running the whole session's diagnoses with `--paginate` changed two verdicts:
humaniq had **4** failures, not the 1 reported (E2E, gates and quality-report
were hidden), and buildiq had **9**, not 0.

**How to apply:** always `--paginate` this endpoint. Treat a result of exactly
30 as truncated until proven otherwise, and never accept "no failed jobs" over a
run whose own conclusion is `failure`.

⚠️ Also: `gh run list --branch development` matches **pull_request** runs whose
HEAD is development (a development->beta PR), not only push runs. Check `.event`
before calling a result "development's state".

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[zero-pending-is-not-a-complete-check-set]].
