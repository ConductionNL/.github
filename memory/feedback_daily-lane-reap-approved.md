---
name: daily-lane-reap-approved
description: Ruben approved (13 Dec 2026) a daily unattended reap of idle lane checkouts in the home directory, archive to GitHub then delete, node_modules in idle folders too
metadata:
  type: feedback
  node_type: memory
  hub: dev-environment
  visibility: public
---

**Rule (Ruben, 13 Dec 2026, AskUserQuestion):** every day, without asking per round, run the lane reap over every lane folder in `~` (sig-lanes, brand-lanes, lanes-1212, or-lanes, cgc and whatever new lane folder appears): a git checkout that is 3+ days quiet and has no live cwd is pushed to GitHub under `archive/<date>/<slug>/<branch>` and deleted locally; a pristine clone (clean, nothing unpushed, HEAD on a remote branch) is deleted without a push; `node_modules` in idle folders are deleted. Kept and logged: live cwd, changes within 3 days, no origin, failed push or wip commit. Never touched: `nextcloud-docker-dev`, `memcap-work`, `disk-cleanup`, `snap`, anything under `~/.claude*`.

**Why:** since 13 Dec building runs in the cloud worker pool ([[one-coordinator-account-and-a-worker-pool]]); the laptop only coordinates. Local lane clones (brand-lanes alone: 30 design-system clones at 1.5 GB each plus 17 GB node_modules, 61 GB in a day) are what kept pushing / under 30 GB. Same decision for brand-lanes specifically: node_modules in idle clones only, the rest is live work.

**How to apply:** script `~/disk-cleanup/daily-lane-reap.sh`, log `~/disk-cleanup/daily-lane-reap.log`; the disk session's daily cron runs it. Traps it already avoids are in [[apps-extra-and-lane-reduction-2026-12-02]] (bfs date format, slug sed, pristine rule, broken refs block repack: [[git-tmp-pack-garbage-after-a-full-disk]]).
