---
name: a-running-sync-is-invisible
description: "A synchronization run is a single blocking HTTP POST with NO progress record — synchronization.status is null on every sync and 0 execution_traces are 'running' mid-run; the flow-run machinery already has what is missing"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-15T05:48:25.841Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

2026-08-15, answering "can I see that the sync is in progress?". Measured while a
sync was genuinely mid-flight (file server reported `inflight: 2, served: 37/40`).

**No. Nothing shows it.**

| instrument | mid-run reading |
|---|---|
| `synchronization.status` (the list's Status column) | **null on every synchronization** |
| `execution_trace` where `status=running` | **0** |
| `synchronization_log` | written at the END of the run |

`POST /apps/openconnector/api/synchronizations/{id}/run` **blocks for the whole
run** — 74.6 s for 12 objects x 6 files in one test. The UI column exists
(`manifest.json` page[20] columns: name, sourceType, targetType, **status**,
sourceLastSynced) and renders nothing, because nothing in
`SynchronizationService` ever sets a status. `'running'` appears only in
`FlowRunnerService`, `ApprovalService` and `EndpointService`.

🔑 **The missing piece already exists one layer over.** `flow_run` carries
`status: running|success|failed|short_circuited`, the **Traces** page
(`manifest.json` page[31]) already renders exactly that colour map, and
suspend/resume is built (`FlowSuspension`, `FlowRunGuard`,
[[flow-suspend-resume-existed-with-one-consumer]]). A truly-async sync
should REUSE that machinery, not invent a queue.

⚠️ **`startAsyncFileFetching()` is not async** — it calls
`executeAsyncFileFetching()` immediately and synchronously. "Fire-and-forget"
here means *errors are swallowed*, not *work is deferred*, which is also why a
failed fetch still logs "Successfully applied rule".

⚠️ Sequencing note for any progress record: the run must be observable BEFORE it
finishes, so the row has to be written at start and updated, not written at the
end like `synchronization_log`.

Related: [[parallel-file-fetch-measured]]
