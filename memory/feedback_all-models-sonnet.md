---
name: all-models-sonnet
description: Opus removed from pipeline — Sonnet is sufficient for pattern-following spec implementation work
originSessionId: 79339798-e2af-4873-9efa-226b663de827
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---
All Hydra builder/fix modes now use Sonnet (was Opus for initial builds).

**Why:** Opus is 5x cost of Sonnet. For spec implementation that follows established ADRs/patterns, Sonnet produces equivalent quality. Opus reasoning is only needed for ambiguous architectural decisions — our ADRs are designed to remove that ambiguity.

**How to apply:** Don't switch back to Opus unless a specific spec requires novel architecture work not covered by ADRs. The pipeline improvement comes from better ADRs, not more expensive models.
