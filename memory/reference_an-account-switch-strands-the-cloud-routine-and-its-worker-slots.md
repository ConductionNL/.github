---
name: an-account-switch-strands-the-cloud-routine-and-its-worker-slots
description: "When the Claude account hits its limit or is switched, the cloud routine (owned by the old account) and every local subagent die, and the dead workers keep their slot leases for hours, so a new routine gets almost no slots"
metadata:
  node_type: memory
  type: reference
  hub: hub_agent-orchestration
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-13T17:10:34.454Z
  visibility: public
---

13 Nov 2026 ~14:30 UTC: the "werk" account hit its weekly limit. Routine W2 (trig_01HXiNV1kzhbgzQ47R4XsfiT) and all its cloud sessions stopped, and local subagents (IL5) died mid-merge. After Ruben switched accounts:

- The new account cannot see or fire the old routine. Recreate it on the new account (same prompt, sources, an environment the new account owns: `RemoteTrigger list` shows its env ids). W3 = trig_01GZcQcqqHm9muSmw66CRS77 on env_01XHYQn1Nge2LkTzXffmFNBc (account "prive").
- `status.sh` showed booked=49 working=0: the dead sessions still held worker leases with hours left (`leases/worker-NN.lease`, expires_epoch). With 58 slots that leaves a new routine 9. Release them: set expires_epoch to now on the state branch, but only when no task lease is live (working=0).
- Session crons that name the old trigger id keep firing at a routine this account cannot reach: recreate them with the new id.
- Resume dead subagents with SendMessage (their transcript survives), telling them what the shared state looks like now.

Also: a worker session reads WORKER.md once at start, so a rule change does not reach sessions already running (115 openregister builds were refused under the old rule the same day). Put a note in the task payload or requeue.

Related: [[cloud-routines-act-as-ruben-and-share-his-rest-quota]] [[cloud-lane-rules-must-be-in-the-routine-prompt]]

**Second switch, 14 Nov 06:18 UTC.** The prive account hit its weekly limit about 23:30 UTC on 13 Nov. The new account ("Claudia Code", acct2) got routine W4 = trig_01FJfTjxQkrqxAGWfntCqfmF on env_019faZooBidcDpxZqvg8eYGn.
- Recovery took about 5 minutes: create the routine, fire one test, check get_run_log for repo cloning, then fire the batch, swap the watcher cron, and SendMessage every dead agent.
- This time the worker leases had already expired (booked=0) because the gap was 7 h, so nothing needed releasing.
- Extra routines made on the old account (W3-b..l) keep firing into the limited account. That is harmless (the sessions die before booking a slot), but it is wasted noise until they are disabled in claude.ai/code/routines.

**Third switch, 14 Nov ~11:40 UTC (one worker account -> another):** same pattern. The dead account kept 46 slot + 46 task leases for up to 6 h, so status read booked=46 working=46 with zero session- done rows since 11:03. Fix: release session-* leases whose last done row is >30 min old, then create a new routine (W5) on the new account's own environment (it already had env_015GVpFus... from old routines) and fire.

**2 Dec 2026 switch (acct4 -> a worker account):** the new account had no routines AND no environment: every known env id (9 from history) returned `environment_not_found`, and the API cannot create one. Ruben must create a cloud environment in claude.ai/code first. To find the live set, extract the newest create body per routine name from `~/.claude/projects/**/*.jsonl` (RemoteTrigger tool_use inputs) and drop lanes whose `log/<lane>.md` on the state branch ends with DONE; only `environment_id` changes.
