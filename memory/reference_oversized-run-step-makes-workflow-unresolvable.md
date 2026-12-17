---
name: oversized-run-step-makes-workflow-unresolvable
description: "A SINGLE `run:` step over ~19-21 KB makes a reusable GitHub workflow UNRESOLVABLE — the run reports jobs==0, not a failure. Not file size, not input count. Bracketed: 18,965 B resolves, 21,109 B does not."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-05T17:25:41.063Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

2026-08-05. Embedding a ~500-line Node program as an inline `run:` step in the
shared `quality.yml` (ConductionNL/.github#161) made the workflow **unresolvable
fleet-wide**. Reverted by #166, re-landed correctly by #168.

🔑 **The outage signature is `jobs == 0`, NOT a failure conclusion.** A run that
cannot resolve its reusable workflow produces a run record with **zero jobs**.
Reading the *conclusion* tells you nothing; `failure` with jobs>0 means it
resolved and something inside failed — which is a **pass** for a resolution
probe.

**Bisected with a controlled probe** (`uses: ./.github/workflows/quality.yml`
caller inside the same repo, so resolution is testable on a branch without
pointing any app repo at unmerged code):

| state | jobs | verdict |
|---|---|---|
| baseline `main` | 25 | RESOLVES ← positive control |
| the change re-applied in full | **0** | outage reproduced |
| 45 `workflow_call` inputs, step untouched | 25 | resolves |
| whole **FILE** padded to 226 KB, step untouched | 25 | resolves |
| **ONE `run:` step** padded to 21 KB with **inert comments** | **0** | **BREAKS** |

🔑 **It is the size of a SINGLE `run:` step — not the file size and not the input
count**, which were the two causes the revert named and neither of which was ever
proven. The breaking pad was *inert comments*, so it is size alone, not content.
**Bracketed: 18,965 B resolves, 21,109 B does not.**

**Fix:** move the program to a real file (here `hydra-gates/scripts/axe-run.cjs`)
and check it out in the job, verifying the extracted file is **byte-identical**
to the proven one (md5). Trimming comments to squeak under ~19 KB would leave the
next edit one comment away from another outage.

**How to apply:** never embed a large program in a `run:` block — put it in a
file. When a shared/reusable workflow "breaks CI everywhere", **count the jobs on
the run record first**; zero jobs means a resolution failure, which is a
different investigation from any test failure. Keep a resolve probe that reads
job count, and positive-control it against a known-good baseline.

Related: [[dead-gates]] (count the JOBS, not the conclusions),
[[needs-implies-success-and-empty-artifact-passes]].
