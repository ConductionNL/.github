---
name: a-subagent-hands-back-while-its-ci-run-is-still-going
description: Background subagents that must wait on a 30-60 min CI run (image.yml builds, film takes) hand back mid-wait, again even when told not to, and can wake later in the same clone; the coordinator should own long CI waits and stop the agent (TaskStop) before taking over its clone
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---
10 Dec 2026, open-items round: three agents (README screenshots, Koppelingen boards, ministry film + La Frankendesk portal). The design agent (no long CI) finished. The two that had to wait on workspace-demo image.yml runs (40-60 min each) handed back two and three times with "still in_progress", even after a SendMessage that said "do not hand back until merged"; each hand-back said it might wake again when its own Monitor fired.

**How to apply:**
- Give agents the work up to the first long CI run (code, branch, dispatch), then let the COORDINATOR wait with Monitor and do the review/merge/publish. Don't brief an agent to "wait in the foreground"; it won't.
- Before taking over an agent's clone, `TaskStop` the agent: a hand-back that says "waiting on its own background work" can resume later and work in the same checkout ([[two-agents-in-one-checkout-corrupt-each-others-runs]]).
- `gh run watch` is blocked by the block-polling hook even where a brief says to use it; use Monitor with a loop that exits on `completed`.
- The `gh` snap cannot write under /tmp: `gh run download -D /tmp/...` exits 0 and writes nothing. Download under $HOME.
