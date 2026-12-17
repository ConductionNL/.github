---
name: a-workflow-that-never-started-is-not-a-failing-job
description: "Two causes of startup_failure — duplicate YAML keys, and a called workflow requesting a permission its caller lacks (validated STATICALLY, before any job `if:`). Both yield zero jobs, no logs, no annotations; docs.conduction.nl silently served a 3-month-old build this way."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-17T17:35:44.278Z
  hub: evergreen-refs
  visibility: public
---

shillinq, 2026-08-16 (PR #856). `enable-playwright` and `playwright-test-path`
were each declared **twice** in the same `with:` block. YAML forbids duplicate
keys, so GitHub rejected the whole file and **Code Quality had not run at all**
— no phpcs, no PHPUnit matrix, no gates, on `development` or on any PR — since
the second declaration landed.

🔑 **THE RUN NAME IS THE TELL.** A healthy run is titled by the workflow's
`name:`; a run GitHub could not load is titled by its **path**:

```
shillinq       .github/workflows/code-quality.yml   ← never started, 0 jobs
opencatalogi   Code Quality                         ← ran, jobs failed
```

🔑 **COUNT THE JOBS.** Broken run = **0 jobs**. After the fix = **29**. That
before/after pair is the whole proof, and it is one API call:
`/actions/runs/<id>/jobs → .jobs|length`.

🔴🔥 **A never-started workflow is WORSE than a red one.** A failing job is
visible and blocks. A workflow that cannot load is simply **absent** from the
checks list, which reads as "not required" rather than "broken" — and every
subset-vs-baseline merge rule silently compares against nothing.
⚠️ **A merge guard must require the baseline run to have jobs > 0**, or a
startup failure is read as a clean baseline.

🔑 **How it happens: two changes that cannot see each other.** #564 and #440
both enabled Playwright, independently, in the same block. Each carried a long
comment saying the key "was never set here" — both true when written. Neither
PR was wrong; the merge order produced the defect. **Scan for duplicate keys
after merging two branches that touch the same config block** — `yaml.safe_load`
will NOT tell you (it silently keeps the last value); use a loader that reports
duplicates, and prove the scanner works by planting `a: 1 / a: 3`.

Fleet check at the time: all 17 other apps' `code-quality.yml` were clean, so
this was not a shared-workflow problem.

## Second cause: a CALLEE may not request a permission its CALLER lacks

`ConductionNL/.github`, 2026-08-17. `deploy-docs.yml` ("Deploy
docs.conduction.nl") granted `permissions: contents: write`. The reusable
workflow it calls, `documentation.yml`, has an `image` job pushing to GHCR that
declares `packages: write`. Result: **`startup_failure` on every run since
2026-05-26** — and the site kept answering 200 with a build from that day for
**nearly three months**.

🔑 **THE PERMISSION BLOCK IS VALIDATED STATICALLY, AT RUN CREATION — BEFORE ANY
JOB-LEVEL `if:` IS EVALUATED.** The image job was conditional and would have
been skipped; that is irrelevant. The missing scope does not skip one job, it
**stops the whole run from starting**. Do not reason "that job wouldn't run
anyway".

🔑 **DATING THE COMMIT PROVES CAUSATION CHEAPLY.** Image job added `6afb…`
13:38 on 2026-05-26; last successful deploy **10:16 the same day**. Three hours
apart. `gh api "repos/$R/commits?path=<workflow>"` against
`gh run list --workflow <f> --json conclusion` is the whole investigation.

🔴 **THIS FLAVOUR IS EVEN QUIETER than the duplicate-key one**: no jobs, no
logs, **no annotations** (`/check-runs` returns nothing for it; `gh run view
--log` is empty and exits 0). There is no red step to open because no step ever
existed. `gh run list --json conclusion` is the ONLY instrument that sees it —
look for the literal string `startup_failure`.

⚠️ **A DEPLOYED SITE IS NOT EVIDENCE ITS DEPLOY WORKS.** The URL returned 200
throughout. Check the *deploy workflow's* run history before promising anyone a
published page — the content you are looking at may predate your change by
months. Related: [[reference_a-stale-baseline-invents-a-regression]] shape —
stale artefact, confident reading.

Related: [[conduction-doc-sites-www-vs-docs]] ·
[[cancelled-is-not-failed-and-red-bases]] ·
[[actions-echoes-script-source-into-the-log]] · [[quality-tooling]]
