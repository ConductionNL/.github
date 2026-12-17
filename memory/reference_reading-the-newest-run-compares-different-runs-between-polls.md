---
name: reading-the-newest-run-compares-different-runs-between-polls
description: Polling `runs?per_page=1` returns whichever run is newest AT THAT MOMENT, so two readings minutes apart silently describe different commits. On 2026-09-08 this made me report failures on filinq, larpinq, stackiq and opencatalogi that belonged to superseded runs.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

**What happened (2026-09-08).** After merging ~35 PRs across 21 apps I polled each app's latest `development` push run repeatedly. Between readings, merges and reruns created new runs, so `per_page=1` returned a DIFFERENT run each time. I reported "filinq Hydra Gates failed" when filinq's run concluded `success` at run level, job level and in its gate artifact; the failure belonged to a run that had already been superseded. Same for larpinq and stackiq, which flipped between `failure`, `success` and `RUNNING` across three readings of "the latest run".

**Two separate lies, both mine to avoid.**
1. **A mid-flight `conclusion` is not a verdict.** `gh run view --json status,conclusion` reported `completed/failure` for opencatalogi's run while the API's own `conclusion` field was still empty and it later concluded `success`. Only a run whose `.conclusion` is NON-EMPTY has said anything.
2. **"The latest run" is a moving target.** If merges are still landing, the identity of the newest run changes under you. Two readings are only comparable if you pinned the run ID or the head SHA.

**How to read CI properly.**
- Pin what you are judging: capture the run ID (or head SHA) ONCE, then poll THAT id.
- Treat an empty `.conclusion` as "no answer yet", never as a colour.
- For gate results prefer the `result-hydra-gates` artifact over the job log: it is one word, written by the gate runner itself, and the job log is mostly the setup script's own echoed text, which is why grepping it for `FAIL` keeps matching comments rather than findings.
- After a `gh run rerun --failed`, confirm `.run_attempt` incremented; a rerun can report queued without starting.
- Do not merge and measure in the same window. Merge everything, then wait for settle, then read once.

See [[a-check-run-can-be-in-progress-and-already-concluded]] and [[judging-a-pr-mid-rebase-causes-rebase-thrash]], which are the same disease: judging a moving object.
