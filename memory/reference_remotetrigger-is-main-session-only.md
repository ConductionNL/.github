---
name: remotetrigger-is-main-session-only
description: "Cloud routines can only be created from the main session (subagents have no RemoteTrigger tool), creation is rate limited, and an account switch makes RemoteTrigger see only the new account's routines; the state branch is the channel between accounts."
metadata:
  node_type: memory
  type: reference
  hub: hub_agent-orchestration
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-12-05T08:15:51.177Z
  visibility: public
---

Learned 5 Dec 2026, setting up 26 app lanes:

- **Subagents cannot create routines.** A general-purpose subagent asked to create 8 routines found no RemoteTrigger tool (`ToolSearch select:RemoteTrigger` returns nothing). Create routines from the main session.
- **Creation is rate limited**: about 4 creates in quick succession, then HTTP 429 "Trigger creation rate limit reached. Try again in 11s". Batch 4 at a time and retry.
- **Every create/run returns the whole prompt several times**, so long prompts flood the coordinator's context. Keep routine prompts short (lane id, repo, merge permission) and point them at a start file on the state branch (`APP-LANE-START.md`), which can also be changed later without touching the routines.
- **RemoteTrigger only sees the current account.** After an account switch the old account's routines keep running but cannot be listed, disabled or run. On 5 Dec the first account still had 7 lanes enabled that had been recreated on the second account on 3 Dec, so they ran twice for two days. After every switch: list, and disable duplicates.
- **Channel between accounts = `sig-pipeline/state`.** Lane logs, START lines with pushed branches, leases, `accounts/ALL-LANES/*.json` and `accounts/TAKEOVER.md` let any account restart a stalled lane and resume where it stopped. A web-UI session on a fresh account sets itself up from `accounts/ACCOUNT-SETUP.md`.

Related: [[an-account-switch-strands-the-cloud-routine-and-its-worker-slots]]
