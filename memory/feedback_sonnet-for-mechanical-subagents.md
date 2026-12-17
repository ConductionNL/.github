---
name: sonnet-for-mechanical-subagents
description: Use sonnet (not opus) sub-agents for mechanical fleet work; keep the main agent lean
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2008973d-9be7-4c02-8354-0a8ea3c55e67
  hub: hub_agent-orchestration
  visibility: public
---

For mechanical, well-specified fleet work — merge-conflict resolution, CI/quality-gate fixing, smoke testing, PR-driving — spawn **sonnet** sub-agents, not opus. The main/orchestrator agent should stay lean (delegate, don't reason inline at length). Ruben flagged opus main-agent + opus sub-agents as "burning tokens like hell" (2026-05-26).

**Why:** these tasks are pattern-following, not open-ended reasoning; sonnet handles them well at a fraction of the cost. **How to apply:** reserve opus for genuinely hard reasoning/architecture/research ([[opus-for-research-agents]] still holds for research/brief-authoring). Default fleet implementation/cleanup agents to `model: "sonnet"`. Run them in parallel waves in their own worktree/clone ([[submodule-worktree-cross-wire]]).

**Update 2026-07-06 (Ruben):** default to Sonnet for EASY tasks generally — not just
mechanical code work but also light research, audits, state checks, doc edits — to
limit token usage. Reserve Opus (or main-model inherit) only for genuinely hard
reasoning: deep multi-repo analysis, architectural design, ambiguous root-causing.
When in doubt, Sonnet first; escalate only if it demonstrably struggles.
