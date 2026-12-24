---
name: a-baseline-run-that-never-ran-the-job
description: "Attributing a PR failure by diffing against a 'green' development run is worthless unless you prove that run RAN the job. On 2026-08-12 openregister's development run had 32 jobs, ZERO failures — and no Hydra Gates job at all. Also: empty/partial gh queries read as clean baselines three times in one session."
metadata:
  node_type: memory
  type: reference
  originSessionId: d9e7a3e6-8f7c-40da-8dda-fa5cf8460afe
  modified: 2026-08-12T20:22:30.129Z
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---

⚠️🔥🔥🔥 **Before using a base-branch run as a baseline, prove it RAN the job you
are attributing.** A run can be green because the job is absent.

2026-08-12, openregister `development` run `31636878633`: **32 jobs, zero
failures — and NO `quality / Hydra Gates` job in it at all.** Read as a
baseline it says "gates pass on development"; what it actually says is nothing.
The adjacent run (`31635352533`) had a gates job that was **cancelled** — also
no verdict ([[admin-merge-to-development-is-authorised]]). The last run
with a *completed* gates job was two earlier.

```
for id in $(gh run list --repo O/R --branch development --workflow "Code Quality" \
            --event push -L 6 --json databaseId --jq '.[].databaseId'); do
  gh api "repos/O/R/actions/runs/$id/jobs?per_page=100" \
     --jq '.jobs[] | select(.name=="quality / Hydra Gates") | "\(.id) \(.conclusion)"'
done
```
🔑 **Always print the job COUNT and the job's own conclusion, never just the run's.**

## The same shape hit three times in one session
1. `softwarecatalog` / `pipelinq` baselines called **"clean"** — the query had
   returned EMPTY. Re-run with a control: softwarecatalog's baseline fails
   `Hydra Gates` + `Quality Report`, the identical set as the PR.
2. openregister baseline called **"just 2 failures"** — read off a run still
   in progress. Complete, it was 5, matching the PR exactly.
3. The run above: green because the job was missing.

🔑🔥 **An empty result and a clean result are the same text.** Every baseline
query needs a positive control — print `jobs | length`, and confirm the filter
CAN return rows.

## What attribution actually requires (post-ADR-020-supersession)
Gates now scan the **whole tree** (`File scope: FULL`), so a one-file PR
inherits the app's entire backlog — that is NOT the PR's fault. Attribute by:
- comparing failing gate **SETS** (subset ⇒ nothing new), AND
- grepping the gate log for **your own filenames**.

⚠️ **The filename grep has a decoy:** your PR BODY is echoed into the gates log
via `HYDRA_GATE_BASE_REF`, so your class names match it. Filter markdown/bullet
lines before believing a hit. ✅ This worked: gate-16 spec-coverage failed on my
PR and NOT on the baseline → genuinely mine (`configure()` is protected and
shipped without `@spec`). Everything else was inherited.

⚠️ **A pre-#2445 baseline cannot be compared to a post-#2445 PR** — the
coding-standard adoption reformatted the tree. Same rule as the 13:14Z
ADR-020 cutoff: never compare runs measured under different rules.
