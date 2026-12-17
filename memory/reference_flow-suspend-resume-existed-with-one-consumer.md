---
name: flow-suspend-resume-existed-with-one-consumer
description: "OR's flow engine already had full suspend/resume — WaitNode was its ONLY consumer, and the documented signal path was unreachable AND permanently wedged its flow"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-14T08:13:14.562Z
  hub: or-gotchas
  visibility: public
---

Asked to "build resume ability for flows", I found it **already built**:
`FlowSuspension`, `FlowEngine::STATUS_SUSPENDED`, `FlowRunMarkingStore`,
`FlowToken` rehydration, `FlowRunStepMapper` append-numbering, `findDue()` +
`FlowRunWorker`. The marking is deliberately NOT advanced, so a suspended node
re-runs on resume.

🔑 **`WaitNode` was the ONLY thing in the entire codebase that ever threw
`FlowSuspension`.** Rich machinery, one consumer, and that consumer is a clock —
so every property that only matters for a non-clock pause was untested and, in
one case, broken. **Check who CALLS a mechanism before concluding it works.**

🔴🔥🔥 **The documented signal path was unreachable and silently retired its
flow.** `FlowSuspension(resumeAt: null)` is documented as "waits for an external
signal". But `findDue()` excludes null `resume_at` (correctly — a clock must not
wake it), `findStale()` reads only `running`, `expireStaleQueued()` only
`queued`, and no resume endpoint existed. Worse: **`hasActiveRun()` counts
`suspended`**, so one such run stopped its flow from EVER being scheduled again.
Same class as the 68 stranded `running` rows `findStale`'s docblock describes.

🔑 **A node awaiting a signal must ALSO carry a heartbeat `resumeAt`.** A
delivery can fail, or arrive while the run is still mid-walk and has not
suspended yet — either loses the only wake-up it was going to get. The heartbeat
costs a no-op wake per interval and bounds a lost signal to that interval
instead of to the flow.

⚠️ `$context['resuming']` is a RUN-level boolean — true for every node
downstream of a suspension. It cannot answer "does THIS node have somewhere to
continue from". Per-node state must be scoped by the dispatcher (a view, not a
mutable "current node": dispatch NESTS, because LoopNode dispatches its body
while the outer node is still on the stack).

⚠️ Per-node resume state must be CLEARED when a node returns normally, or a
loop's second pass through that node is handed a finished node's cursor. Shipped
as: dispatcher clears after `execute()` returns; a suspension throws, so it
skips the clear. **Mutation-tested — removing the clear turned exactly one test
red, the right one.**

Shipped openregister `ae48253aa`: `FlowResumeState`/`FlowNodeResumeState`,
`POST /api/flow-runs/{uuid}/resume` (behind retry's ownership check —
resuming another user's run is the same IDOR), `AwaitSignalNode`, and a reaper
for signals that never arrive.

Related: [[or-flow-node-traps-that-report-completed]] ·
[[rate-limit-starved-shards-were-looping-not-slow]]
