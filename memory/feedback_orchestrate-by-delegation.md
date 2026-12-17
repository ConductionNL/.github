---
name: orchestrate-by-delegation
description: "In agent-managed programmes, delegate ALL production and investigation work to (sonnet) agents; the orchestrator only judges, sequences, and merges"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 29f93596-af13-4f74-9c72-47b315316fa2
  modified: 2026-08-19T20:26:57.462Z
  hub: hub_platform
  visibility: public
---

During the shillinq programme kickoff (2026-08-19) the user checked "Are you doing the work or delegating? you should delegate."

**Why:** The user's programme model is explicit: "sonnet agents write, ff, validate and apply + test the openspecs; you will only manage those agents." Doing coordination checks, clones, and repo inspection inline burns orchestrator context and undercuts the model. The orchestrator's context is the scarce resource across a long programme.

**How to apply:** In programme mode, spawn agents for: investigation/coordination checks, spec writing (ff), implementation (apply), verification, e2e runs, and gate work — keep the agent pool at the cap (4). The orchestrator personally does only: judging agent artifacts, sequencing waves, git merge/PR authority (subagents do NO git ops beyond read-only/clone), memory + plan artifact upkeep, and user decisions. Related: [[parallel-agent-worktrees]], [[pr-merge-authority]].
