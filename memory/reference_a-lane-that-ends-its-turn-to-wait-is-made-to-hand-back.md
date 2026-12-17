---
name: a-lane-that-ends-its-turn-to-wait-is-made-to-hand-back
description: A subagent that ends a turn to wait on a monitor gets a harness [handback-send-enforce] message and stops mid-work; give long verification to a detached chain script, the coordinator waits and resumes the lane
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

6 Nov: lanes reported "I was told to hand back" with work unfinished. Nobody told them: the harness sends `[handback-send-enforce]` when a subagent ends a turn with text only, and the block-polling hook stops waiting inside a turn.

**Why:** a lane can't hold a turn open for a long job, so it stops with nothing verified, and its report reads like an instruction from the coordinator.

**How to apply:** in the brief, say: start long jobs detached, keep building, and if nothing is left, hand back with the PID and log. For integrators, one detached chain script writing exit codes to a status file; the coordinator runs `tail --pid=<pid> -f /dev/null` in the background and resumes the lane on exit. After any reboot, every PID is meaningless and detached chains are dead. Related: [[a-helper-spawned-by-a-lane-hands-back-to-the-coordinator]].

30 Oct 2026 detail: the hook refuses any Bash `sleep` of 60 s or more, in the foreground, in a script and in a background until-loop (even an `echo waiting` heartbeat). Only the Monitor tool works, capped at 30 minutes, and it ends with the lane's run (the main session also stops watchers, so nothing watches the window afterwards). A lane that must wait for a window should prepare everything (specs, run script, health check that refuses to start until the marker has "## Health" and maintenance is false) and hand back with the exact start command; the coordinator starts it detached, then resumes the lane. After a reboot every lane PID is dead: restart only the unmeasured rows via a `specs-remaining.tsv` and append to results.jsonl.
