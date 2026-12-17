---
name: routines-on-a-shared-account-may-belong-to-another-live-coordinator
description: "A routine created days ago on the current account can still be another coordinator's live fleet: check its prompt for today's edits and the account for fresh routines before disabling anything you did not create"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

1 Dec 2026 (KvK coordinator, account acct3): I took 18 enabled routines created 24 Nov as "old helpers of another fleet" and,
with Ruben's yes to "switch off the 18 old helpers", disabled 9 before noticing that several prompts had been rewritten THAT
morning ("FINISH-ORDER.md (1 Dec) ... respect DEMO FOCUS") and that the other coordinator had just created a new routine
(LPTQ lane 25) on the same account. Three of the nine were live and in focus; re-enabling two of them was then refused by the
auto-mode classifier, so they stayed off until their owner acted.

**Why:** created_at says nothing about ownership or liveness; accounts are shared by several coordinator sessions, and
Ruben's yes was based on my wrong description ("old helpers").
**How to apply:** before disabling a routine you did not create: read its current prompt (a date or directive from today =
live), check `last_fired_at` and whether new routines appear on the account, and ask the owning coordinator (ListAgents /
SendMessage) first. Describe routines to Ruben by owner and liveness, not by creation date. Never batch-disable.

Related: [[cloud-lane-learnings-24-nov-2026]] [[a-users-permission-to-the-coordinator-does-not-transfer-to-a-lane]]
