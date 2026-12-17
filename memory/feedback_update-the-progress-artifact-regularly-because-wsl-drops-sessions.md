---
name: update-the-progress-artifact-regularly-because-wsl-drops-sessions
description: "On long runs, republish the progress artifact or ledger in place after every milestone, because a WSL failure can kill the session (Ruben, Sep 2026)"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Ruben, about 9 Sep 2026: "Our wsl occasionally gives us trouble so lets make sure to regularly update the artifact with our progress." The Dossiq Parity Ledger artifact was then republished after every merge batch, at the same URL.

Trap: generate it from merged data, not from a stale local checkout or a scratchpad that a restart wipes.

**Why:** a WSL crash then costs the session but not the record.
**How to apply:** on any overnight goal run, refresh the artifact or repo ledger after each milestone, always in place rather than as a fresh publish.

Related: [[the-session-scratchpad-does-not-survive-a-wsl-restart]], a private note
