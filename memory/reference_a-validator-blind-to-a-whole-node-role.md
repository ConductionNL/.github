---
name: a-validator-blind-to-a-whole-node-role
description: OR's flow preflight caught only UnexpectedValueException, so every TRIGGER refusal (InvalidArgumentException) was swallowed and returned valid:true.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

`FlowNodePreflight::configRejection()` caught `UnexpectedValueException`
alone, documented as "what every implementation in-tree raises". It was not:
`TriggerScheduleNode`, `TriggerObjectNode` and `FlowStateNode` raise
`InvalidArgumentException`. Their refusals fell through to the `Throwable`
arm, were logged as "failed for its own reasons, not blocking", and the flow
**saved clean**.

Measured live — both returned `{"valid":true,"blocking":[],"warnings":[]}`:

    trigger-schedule  cron: "@hourly"      -> the flow NEVER FIRES
    trigger-object    register: <missing>  -> it SUBSCRIBES TO NOTHING

🔑 **MY NEGATIVE CONTROLS WERE ALL STEP NODES.** I proved the validator could
say no — repeatedly, and it did — but every probe used `apply-mapping` /
`contract`, which raise the caught type. The check looked trustworthy while
being blind to an entire node ROLE. A positive control proves the instrument
can fail *for the case you tested*, not for every case it covers: **vary the
control across the instrument's whole domain, not just its happy edge.**
See [[patterns]] and
[[an-expression-of-a-pattern-matches-the-pattern]].

⚠️ Discriminating a "refusal" from a "crash" by SPL subclass is inherently
fragile: `InvalidArgumentException` and `UnexpectedValueException` both mean
"this argument is wrong", the choice is taste, and third-party nodes
(openconnector, hermiq) pick freely. Fixed by catching both while keeping the
`Throwable` arm, so one broken node still cannot make the instance unsavable.

Sibling findings the same day, same shape — **declared and enforced nowhere**:
`job.singleRun` (schema + every seed writes `singleRun`; `JobService` read
`isSingleRun`, which nothing writes, so "run once" ran forever) →
[[declared-config-enforced-nowhere]].
