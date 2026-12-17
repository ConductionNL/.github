---
name: a-line-after-done-reopens-a-cloud-lane
description: "Cloud lane routines stop only when log/<LANE>.md ENDS with DONE; a coordinator note appended after the lane's DONE silently reopens the lane on its next cron slot (KPB, 6 Dec 2026)."
metadata:
  node_type: memory
  type: reference
  hub: hub_agent-orchestration
  originSessionId: 2596028d-e569-4410-9053-b80d05c0d374
  modified: 2026-12-06T17:25:13.085Z
  visibility: public
---

The kvk-demo cloud lanes (prompt: "If ~/q/log/<LANE>.md ends with DONE, end at once") test only the LAST line of their log. On 6 Dec 2026 KPB wrote DONE at 17:21. I then appended a closing "coordinator: #13b verified ... relayed" line. The log no longer ended with DONE, so KPB's routine on the Danny account would have started a full run at its next :17 slot. That account was out of my control after an account switch, so I could not disable it. I caught it on the next check and appended `- DONE` again.

The same mechanism works on purpose: removing a lane's DONE line reruns it (FD3, 5 Dec).

**How to apply:** after a lane writes DONE, put any coordinator note BEFORE it, or append `- DONE` again as the last line. Check with `tail -1 log/<LANE>.md` after every push to a finished lane's log. This matters most when the lane's routine lives on another account, where you cannot disable it. Related: [[remotetrigger-is-main-session-only]] · [[routines-on-a-shared-account-may-belong-to-another-live-coordinator]]
