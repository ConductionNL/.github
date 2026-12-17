---
name: an-or-flow-switch-node-fires-every-exit
description: "On 2026-09-22 an OpenRegister flow switch node fired ALL its exits at once: conditions on exits[] were not evaluated, so dossiq's Case behandeling sent a fresh case straight to the final status Gestrand"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 9c3fbe54-bb35-44e0-af4c-54fd579c3a7e.md
  visibility: public
---

Measured 2026-09-22 on :8080 while preparing a dossiq demo. dossiq's shipped 18-node flow **Case behandeling** (targets case type "Omgevingsvergunning kleine bouwactiviteit", not plain "Omgevingsvergunning") was adopted, armed and fed a probe case.

- The run (78) fired 7 nodes and stopped. The `check-complete` switch took **all three exits**, so the case walked Ontvangen, In behandeling, Wacht op aanvulling and landed in **Gestrand** (final) within seconds; that branch's `end` node stopped the whole run, killing the branch that had correctly suspended at "Toets de aanvraag aan register B".
- Control: a second probe with `aanvullingRound=5` (makes the `onvolledig` condition false) produced a byte-identical transition sequence. The exit conditions were not evaluated at all.
- The node's own `_note` claims this class was fixed ("conditions live on exits[], tried in declaration order, the one without a condition is the else"). The conditions had moved to `exits[]`; the engine still fanned out. Worse than the old edge bug, which picked the first match.

**How to apply:** never demo a switch-based flow live without one probe run first; read `oc_openregister_flow_runs.log` for which exits fired, and use a probe whose condition is false as the control. Probe cases on an `x-openregister-archival` schema cannot be deleted through the API (403), so name them `ZZ-PROBE` and leave them for the retention task.

Related: [[shipping-an-openregister-flow-from-a-leaf-app]] [[human-workflows-on-or-flow]] [[or-flow-empty-firing-erases-a-shared-place]]
