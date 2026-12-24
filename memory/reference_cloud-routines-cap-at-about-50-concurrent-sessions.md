---
name: cloud-routines-cap-at-about-50-concurrent-sessions
description: Firing 58 one-shot cloud routines at once, 8 got "Too many tasks at once" at sandbox allocation and were archived silently; the routine still reads ended_reason run_once_fired
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

On 2026-11-19 the openregister modularity programme fired 58 one-shot routines within ~20 minutes. 50 ran, 8 (D01, D05-D10, P47) never did. Their run log reads `env[error]: Too many tasks at once. Try again in a few minutes.` 0.1 s after "Allocating sandbox". The session goes straight to `archived`, and the routine itself shows `ended_reason: run_once_fired`, the same as the ones that worked. So the routine list looks complete while 8 packages simply produce nothing, and the gap only showed up hours later as "no PR for these packages".

**How to apply:** after a mass fire, run `list_runs` + `get_run_log` on every routine within minutes, and look for a session archived at its creation time. Re-fire those with `RemoteTrigger run <trigger_id>` (this works on a disabled one-shot routine) once others finish, or stagger fires to stay under ~50 live sessions. Related: [[a-lane-notification-saying-no-live-children-does-not-mean-its-helpers-are-dead]].
