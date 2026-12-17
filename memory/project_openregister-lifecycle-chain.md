---
name: openregister-lifecycle-chain
description: "openregister x-openregister-lifecycle chain: conditions (#3601) and autoWhen (#3615) are MERGED; lifecycle-graph-enforcement is the remaining link and owns a shipped fail-open gap"
metadata:
  node_type: memory
  type: project
  originSessionId: 47058d1b-133f-40ac-83b6-75a8f1297ca7
  modified: 2026-09-11T09:31:06.044Z
  hub: hub_programmes
  visibility: public
---

**Where it stands 2026-09-11.** Two of three links merged to `development`.

1. ✅ `lifecycle-declarative-conditions` (#3601, squashed `f79746b3`). A transition
   may declare a JSONLogic `condition` and a `message` (string or per-locale map).
   Refuses the save with `lifecycle-condition-unmet`, 422.
2. ✅ `lifecycle-auto-transitions` (#3615, squashed `3bf4a357`). A transition may
   declare `autoWhen` plus `executionMode` (`sync` default / `async`, reusing
   `Flow::MODE_*`). The move runs at the OUTERMOST write boundary, never in the
   listener. Cap: 10 moves per object per pass, and no revisit of a state already
   occupied.
3. 🚧 `lifecycle-graph-enforcement` NOT STARTED. It owns the gap below.

🔴 **THE SHIPPED GAP IT OWNS.** `LifecycleValidationListener` returns early when a
schema declares no `transitions` — a deliberate hatch for apps that own their own
state engine (procest). A **graph-mode** lifecycle declares `graph` and no
`transitions`, so it falls through that hatch and **the lifecycle field is ungated
on the ordinary save path entirely**: any value can be PUT into it. Pre-existing,
not introduced by either merged change. Both changes therefore REFUSE a
`condition` / `autoWhen` on a graph block rather than half-enforce it
(`lifecycle-condition-graph-unsupported`).

**Two traps this work paid for, both now their own reference files:**
- `FlowExpression::isValid()` passes any scalar, so a gate rule written as a
  string fails OPEN → [[a-validator-that-passes-scalars-turns-a-blocking-rule-into-an-open-door]].
- `SchemaMapper::validateLifecycleAnnotation()` treats lifecycle errors as
  ADVISORY (logs, stores anyway). Only the two condition codes throw. So a
  validator verdict is NOT a save refusal unless you made it one.

**Where the code lives:** `lib/Service/Lifecycle/` (`LifecycleConditionEvaluator`,
`LifecycleWriteBoundary`, `AutoTransitionPass`, `AutoTransitionRunner`,
`AutoTransitionQueue`, `AutoTransitionSelector`), `lib/Listener/
AutoTransitionRecordListener.php`, `lib/BackgroundJob/AutoTransitionJob.php`.
E2E: `tests/e2e/workflows/lifecycle-{conditions,auto-transitions}.spec.ts`, and
they only run in CI because `tests/e2e/ci/playwright.config.ts` names them.
