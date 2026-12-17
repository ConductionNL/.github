---
name: a-defect-read-from-code-is-a-candidate-until-its-caller-path-is-traced
description: "Defects lanes found by static code reading were wrong often enough that I relayed two false ones to Ruben (27-28 Sep 2026); trace callers and fallbacks at the tip before calling a finding real"
metadata:
  type: feedback
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

OpenSpec pass, 27-28 Sep 2026: issue lanes re-read every candidate at the current tip before filing and dropped several. Two I had already relayed as real:
- "OpenRegister drops nested children on save": the `RelationCascadeHandler::cascadeSingleObject` stub has no caller; the real path `SaveObject::cascadeObjects` cascades correctly.
- "learniq lessons are readable by every user": the schema has no block, but the register-level roles rule applies (OR `PermissionHandler.php:2861-2876`).
Others dropped: nc-vue CnDashboardPage context shadowing (no widget reads the value), a "missing" humaniq ledger schema that was in the merged register. A wrong premise also leaked into a spec (learniq#1135 correction).

**Why:** a stub, missing block or unused path only looks like a defect until you ask who calls it and what the fallback is.
**How to apply:** label relayed code-reading findings "read from code, not verified"; grep callers, check register/platform/default fallbacks, pin the tip sha; security claims also need a live read with a control.

Related: [[or-empty-authorization-block-is-open-omission-closes]], [[openspec-pass]]
