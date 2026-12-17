---
name: a-pass-ending-not-suspended-is-not-terminal
description: OR flow runs wedged forever because persistResult dropped parked nodes' resume slots whenever a pass ended non-suspended, so the node lost its task uuid and created a duplicate task
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`FlowRunService::persistResult()` kept a parked node's resume slot only when the PASS ended `suspended` (`storableWhen(suspended:)`). But a pass legitimately ends `queued` while a node parked in an EARLIER pass is still waiting — the in-request advance of a sibling branch does exactly this whenever other work is enabled, and so does a refused claim. Reading NOT-SUSPENDED as "nothing to continue from" conflated it with TERMINAL.

Consequence, seen live on the rig (2026-09-03): the parked node lost its task's uuid, so on the next wake its own idempotency guard — correctly — created a **NEW** task. From then on the original task's completion could never address the node's slot; its signal was refused against the new slot's assignee; every 30-minute heartbeat re-suspended (`resume_at` rolled 08:07 → 08:37 → …) while the completed task sat there and a duplicate waited in someone's inbox. The symptom looked like "the node does not re-read its task" — but `UserTaskNode` always re-read it. **Fixed in openregister#3358: slots survive every live pass end, dropped only on `FlowRun::TERMINAL`.**

🔑 The lesson generalises: when a guard asks "is this finished?", check whether it is actually asking "is THIS PASS finished?" — the scope of the thing you observe is rarely the scope of the thing you decide about. A duplicate appearing downstream is a strong tell that identity was dropped upstream, not that the consumer misbehaved.

🔑 Related trap in the same fix: every test exercising the recovery MOCKED `FlowTaskBridge`, so 30 of the 32 statements added (the whole audit-writing body) had ZERO execution coverage while the suite was green. The changed-files coverage ratchet caught it — see [[a-fake-that-agrees-with-the-caller-cannot-fail]] and [[phpunit-goes-red-on-risky-only-when-coverage-runs]].
