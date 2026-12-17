---
name: hydra-gate-runner-set-u-abort-reads-as-green
description: run-hydra-gates.sh died at gate-49 under set -u on an unset HYDRA_GATE_PR_BODY — and an abort before the summary is indistinguishable from a green run
metadata:
  node_type: memory
  type: reference
  originSessionId: ab58fbf8-f5c5-4558-b5a1-288fb89e3b64
  modified: 2026-07-24T16:12:45.928Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

🔥🔥 **An aborted gate run looks exactly like a passing one.** The per-gate `PASS`
lines are already on stdout; the summary simply never prints. Agents (and humans)
read the wall of PASS and report "all gates pass" for a run that died two-thirds
through. This is the mechanism behind hydra#116's "reported PASS WITHOUT RUNNING".

**The trigger (fixed hydra#377, 2026-07-24):** `scripts/run-hydra-gates.sh` has
`set -u` and referenced `${HYDRA_GATE_PR_BODY}` unguarded in three opt-out checks.
Outside CI that variable is unset ⇒
```
[gate-48] csrf-cochange: PASS
run-hydra-gates.sh: line 2803: HYDRA_GATE_PR_BODY: unbound variable
```
and **gates 49-57 never executed**. Gates 47/48 looked fine only because their
opt-out branches are evaluated *conditionally* (reached only when the gate would
otherwise fail); gate-49's reference is unconditional.

Fix = `${HYDRA_GATE_PR_BODY:-}` (six refs) + an `EXIT` trap that prints
`ABORTED before the summary … GATE COVERAGE IS INCOMPLETE … Do NOT treat this run
as green` whenever the summary was not reached.

## 🔑 Rules
- **Never accept a gate run without its summary line** (`ALL N GATES GREEN` or
  `N gate(s) failed`). No summary = incomplete run, regardless of PASS lines.
- Run gates with the variable explicitly set when driving them by hand:
  `HYDRA_GATE_PR_BODY="" bash scripts/run-hydra-gates.sh`.
- ⚠️ A subagent claiming "all N gates pass" is a **claim to verify**, not a
  result — ask which summary line it saw. See
  [[verify-subagent-claims-before-filing]].

## What was hiding behind it
Running the full set on softwarecatalog surfaced **12 failures, 4 of which had
never been evaluated once** — gate-57 orphaned-write-capability (2 write methods
nothing calls), gate-49 controller-exception-translation (5), gate-50
security-config-fail-mode (23), gate-54 relation-dialect (4). Filed sc#403.
The gates were silently useless for every repo run outside CI.

Related: [[orphaned-capability-defect-class]].
