---
name: a-lane-waiting-on-a-background-job-a-reboot-killed-waits-forever
description: "After a WSL reboot a lane kept notifying 'waiting on my own background work' for an hour although no process of its own was alive; and a lane that looks idle may be working in a clone you did not check, so find where it works before restarting it"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

2026-10-05, portal-design, after a webpack OOM rebooted WSL at 07:35.

- **The wait that never ends.** A lane's backgrounded command died in the reboot; the lane kept reporting "waiting on its own background job" because the completion notification it waits for can never arrive. `ps` showed no process of its own (the oldest non-system process was the age of the reboot). Told to stop waiting and work in the foreground, it resumed.
- **The wrong verdict on another lane.** The coordinator also called the dossiq lane stuck because its expected clone `dq/dossiq` was unchanged for an hour. The lane had correctly refused to take over that stale clone (another agent's) and was working in its own `dq/dossiq-steps`; it finished and opened dossiq#3270.
- The reboot also wiped `/tmp`, so files a lane kept in the session scratchpad (a PR body file) vanished mid-run.

**How to apply:** after a reboot, for each lane: check its own processes, then ask it (or grep its STATE.md) which clone and branch it is on before judging it stuck. Brief lanes to keep working files under their clone, not in `/tmp`, and to run long steps in the foreground after a crash.

Related: [[a-lane-notification-saying-no-live-children-does-not-mean-its-helpers-are-dead]] [[two-agents-in-one-checkout-corrupt-each-others-runs]] [[the-session-scratchpad-does-not-survive-a-wsl-restart]]
