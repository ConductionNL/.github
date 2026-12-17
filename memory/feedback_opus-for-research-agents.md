---
name: opus-for-research-agents
description: "When spawning sub-agents for research/writing tasks (market intelligence, spec brief authoring, domain deep-dives), use the opus model explicitly via the Agent tool's `model: opus` parameter."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 561d6b4c-4267-4654-afd8-18c13c02015d
  hub: hub_agent-orchestration
  visibility: public
---

When spawning sub-agents for research or content-authoring tasks, default to `model: opus` (Claude Opus 4.7) instead of the inherited default.

**Why:** Research and brief-authoring tasks need depth, nuance, and accurate domain reasoning (e.g. Dutch tax law, BBV compliance, EMU reporting). The inherited default may be a cheaper/faster model that produces shallow or generically-templated content. Opus produces noticeably richer briefs with correct legal citations, realistic Dutch terminology, and proper edge-case handling.

**How to apply:** Set `model: "opus"` on the Agent tool call when the subagent is doing:
- Market intelligence research (competitor analysis, gap reports)
- Spec brief authoring (especially NL-specific compliance topics)
- Architecture review / cross-app analysis
- Domain deep-dives

Don't use opus for: simple lookups, file reads, mechanical bash operations — those can stay on the default model.

Confirmed 2026-05-21 when handcrafting briefs for 6 NL-specific shillinq specs (BBV, EMU, Innovatiebox, Investeringsaftrek, KOR, Wet Markt en Overheid) where haiku semantic matching had returned 0 features.
