---
name: an-agent-that-hands-back-twice-without-finishing-has-outgrown-its-context
description: "A lane agent that hands back again and again with its remaining steps undone has outgrown its context; stop it (its background job can wake it in the clone) and start a fresh agent in the same clone from its ledger."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: a685307c-2d30-47c9-bc87-ffe41c354e83.md
  visibility: public
---

About 2026-10-06, integriq opt-out build (#2533): after pushing a retry fix, the lane handed back twice with "none of the five steps is done yet, the harness is making me hand back again" (live check, check:strict, npm checks, PR body, teardown all open). Its context had grown too large to continue. The fix that worked: stop the old agent first, because its still-running background job could wake it and it would then work in the same clone as its replacement; then launch a fresh agent in that clone with the ledger (`~/memcap-work/fleet-appdir/iob-STATE.md`) as its brief. The fresh agent finished all five steps in one run.

**How to apply:** treat a second empty hand-back as a context limit, not a stubborn agent; resending "continue" wastes the turn. Every lane keeps a ledger with the remaining steps precisely so a replacement can resume. Long programmes: flag lanes whose context is very large before their final checks.

Related: [[the-session-scratchpad-is-shared-by-every-subagent]] [[an-agent-handed-an-empty-value-invents-one]]
