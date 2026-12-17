---
name: a-lane-notification-saying-no-live-children-does-not-mean-its-helpers-are-dead
description: On 2026-09-27 a task notification said the filinq lane stopped with no live background children; I told it to finish its helpers' changes itself, and it committed into a helper's clone 26 seconds before the live helper committed there too
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

The harness notification "stopped with no live background children of its own" fired for the filinq OpenSpec-pass lane while both of its Opus helpers were alive and committing. I resumed the lane with "finish any of the helper changes not yet written yourself". The lane committed a finishing touch in helper A's clone; helper A committed there 26 seconds later. The lane noticed the fresh commit, stepped out and waited. Nothing was lost, but it was one command from two writers in one checkout ([[two-agents-in-one-checkout-corrupt-each-others-runs]]).

**Why:** the notification describes the lane's own tracked tasks at the moment its turn ended, not the helpers' processes. `/proc/*/cwd` cannot see a running agent between its commands either ([[clean-and-pushed-does-not-mean-idle]]).

**How to apply:** a resume message never tells a lane to take over a helper's clone. The test for a dead helper is its branch not moving: `git ls-remote` now and again after a few minutes, plus the helper's STATE.md timestamp, and even then the lane writes the missing changes in ITS OWN clone on its own branch, never in the helper's. After a limit kill the helpers are dead (the 429 takes every agent at once), so that case is different and the takeover is safe.

**Repeat, 5 Oct 20:05 (build-all, shillinq).** A "completed" task notification for lane 41 arrived while lane 41 was still working: its check:strict was running and it later opened #1899, pushed a version move and wrote its real hand-back at ~20:20. I relaunched shillinq as lane 42 on that notification; lane 42 merged development into the same worktree at 20:13 while lane 41 committed on top. No damage (same trees), caught by lane 42 itself. Rule: a lane is finished when its HAND-BACK MESSAGE arrives, not when a completed notification does; before relaunching a repo, check the lane's files' mtimes and its worktree reflog.

**Repeat, 11 Oct 2026 (coordinator, not a lane):** the dossiq merge-train agent handed back "not done" three times. I then finished the train myself in ITS worktree (dq-ci): pushed and opened #3718. Meanwhile I had resumed the agent with SendMessage, and it finished the same work in the same checkout seconds later and reset my PR title. Same head, no damage, by luck. Rule: after resuming an agent, never work in its worktree; either let it finish, or finish in a fresh worktree of my own and tell it to stop.

**2026-10-29 (SIG lanes), a second way this happens:** a SendMessage to a lane that has handed back RESUMES it. I sent L12 "continue with the interfaces", then read its hand-back as final and spawned L12b on the same clone. L12b found L12 merging in that clone. 🔑 Once you message a lane, it is alive again until its next hand-back. Never point a successor at its clone in the meantime.

- CORRECTION to "after a limit kill the helpers are dead ... the takeover is safe". Counterexample, 26 Sep 2026 15:55 (learniq wave 5): after the 15:45 session-limit kill, a takeover lane found the original lane still working. Its shell had just rebuilt the Chamilo lab and was running `./install.sh`, with lane files modified at 15:54. Before noticing, the takeover overwrote the saved browser session `drive/ch-admin.json`.
- A limit kill is not proof that a lane is dead. Before any takeover, check for processes whose cwd is in the clone (`/proc/*/cwd`) and for files modified in the last few minutes. If anything is live, stand down.
