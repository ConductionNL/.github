---
name: a-per-pr-quality-gate-let-the-fleet-drift-down
description: "14 Nov 2026: ~325 merges lowered maintainability in 8 apps (stackiq/filinq under 4 stars) although every PR passed the merge gate; the gate measured a different estimator setup and only per-PR deltas, and the checker floor file was stale"
metadata:
  type: reference
  node_type: memory
  hub: dead-gates
  visibility: public
---

Found 14 Nov 2026 by lane SCAN after Ruben asked "are we monitoring the floor, not making ratings worse?". A fresh fleet scan against the morning baseline showed maintainability down in 8 apps (stackiq 4.08->3.93, filinq 4.01->3.97, buildiq 3.88->3.72) and checker criteria down in 5 (integriq secretscanning fail, adrvalidator warns, shillinq spdx 5->4). Every responsible PR showed `GATE OK`.

Three reasons, each an instrument answering about something adjacent:
1. The per-PR floor check ran the .github copy of the estimator with `--components-from-scope`, which reads 0.3-1.0 higher than the checker on the same commit, exactly on component independence, the property that moved.
2. A 0.01 per-PR tolerance adds up over 30-40 PRs per app.
3. `checker_floor.py` compared against `.checker-floor.json` committed on 12 Nov and never raised, so criteria that had improved could fall back to the stale floor; star drops within one status were never compared.

**How to apply:** a merge gate needs an ABSOLUTE floor per app, measured with the same tool and invocation as the score you report (now `~/sig-lanes/merge3/floors.tsv` + check 4 in `merge_gate.py`, using the checker's own estimator). Re-record `.checker-floor.json` after every improvement round. And re-scan the fleet after any big merge day instead of trusting the per-PR verdicts.

Related: [[the-instrument-answers-about-something-adjacent]] [[maintainability-refactors-broke-the-published-openregister-contract]]
