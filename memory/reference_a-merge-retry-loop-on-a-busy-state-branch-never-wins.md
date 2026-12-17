---
name: a-merge-retry-loop-on-a-busy-state-branch-never-wins
description: "With 30+ cloud workers pushing sig-pipeline/state, a fetch+merge+push retry loop lost 100+ tries in a row; reset to origin, re-apply the one change, push at once (won on try 4)."
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-16T10:52:17.752Z
  visibility: public
---

16 Nov 2026, 11:30-12:00: the 87 dossiq build rows sat unpushed for half an hour. Every retry (my loops, then the repo's own `_st_flush`) did fetch, MERGE, push, and lost each time: the merge of a large work.tsv takes seconds, ~30 workers move the branch faster than that, and each lost round added another merge commit (the clone ended 234 commits ahead with ONE real commit in it). A manual `git fetch` in the same clone while `_st_flush` ran also killed it (`cannot lock ref`).

What worked: save the real change (here the appended rows), then in a loop `fetch` -> `reset --hard origin/<branch>` -> re-apply the change -> one small commit -> push immediately. Won on try 4, and again on try 8 for a one-line WORKER.md edit.

**How to apply:** for coordinator writes to the state branch while the fleet runs, never merge-retry; rebuild the commit on fresh origin each try. Check first that only your own commit is unpushed (`git log --no-merges origin/..HEAD`). Never touch the clone while a background push runs in it.

Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]] · [[the-session-scratchpad-is-shared-by-every-subagent]]
