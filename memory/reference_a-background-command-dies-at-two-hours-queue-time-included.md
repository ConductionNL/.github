---
name: a-background-command-dies-at-two-hours-queue-time-included
description: "A Bash background command is killed at the two-hour limit, and time spent waiting on the shared heavy-job lock counts; a lane whose check runner queued for two hours never ran shillinq's checks at all"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

2026-10-03, Woo round 3, machine load around 50: the apps lane started one background runner for six repos behind the shared one-slot heavy lock (`flock`). It waited about two hours for the slot before pipelinq ran (that run alone took 3h20 instead of under one hour), then shillinq waited another ~40 minutes and the runner was killed at the two-hour limit for background commands. The tool's guidance is not to restart a command that already used the longest limit, so the lane handed back with four repos unverified. A second lane's first openregister `check:strict` died the same way while still queued.

**How to apply:**
- give a background command one repo (or one heavy step) at a time, not a chain of hours;
- put the wait for the lock outside the timed command, or start the command only when the lock is free;
- after a hand-back, read which steps actually produced a verdict; a queued-then-killed step has no result, not a green one.

Related: [[lanes-bypass-hooks-and-splice-verify-logs]] [[an-account-switch-wipes-the-session-scratchpad]]

- 2026-10-11 harvest (session 996cca68): with five lanes on one shared `flock ~/lanes/heavy.lock`, about 11 runs queued (load 16) and lanes sat idle for 20+ minutes; most queued jobs were `npm ci` / `composer install`, which never needed the lock. Rule written into `~/lanes/RULES.md`: take the lock only for full suites (PHPUnit, vitest/jest), `check:strict` and builds, not for installs or targeted tests. Do not kill queued jobs to reshuffle; their commands fail inside the lanes. Memory was at 9 of 23 GB, so a two-slot lock would have fitted; plan that before the next big round.
