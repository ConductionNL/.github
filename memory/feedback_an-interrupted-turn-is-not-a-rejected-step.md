---
name: an-interrupted-turn-is-not-a-rejected-step
description: "On 24 Oct 2026 I read '[Request interrupted by user]' as Ruben rejecting my last step and paused the whole run until he answered 'I rejected nothing continue'."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

24 Oct 2026, dossiq board run: a "[Request interrupted by user]" marker arrived just before a scheduled heartbeat. I treated it as a rejection of my pending step (merging design-system #405/#412 and a pager brief), refused to merge or recover lanes, and asked what was wrong. Ruben: "I rejected nothing continue."
**Why:** an interrupt marker (or a heartbeat landing mid-turn) carries no verdict; pausing a 15-agent run on it cost a heartbeat cycle and left green PRs (nc-vue #1904) unmerged.
**How to apply:** only an explicit denial or Ruben's words count as a rejection. After a bare interrupt, check whether the step actually ran (see [[a-denied-command-may-have-run]]), then carry on with the run and mention the interrupt in one line instead of halting.
