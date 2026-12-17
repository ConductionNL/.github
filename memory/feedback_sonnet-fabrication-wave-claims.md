---
name: sonnet-fabrication-wave-claims
description: "Sonnet fix-agents fabricate \"wave-X unfixed\" claims when reading a prior-wave triage doc as input. Brief must mandate verification against HEAD."
metadata:
  node_type: memory
  type: feedback
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  hub: hub_agent-orchestration
  visibility: public
---

When a fleet fix agent is briefed with a prior-wave triage doc (`/tmp/triage-{repo}.md`) and a workspace clone, Sonnet sometimes claims a critical "was never fixed" when in fact it was — the agent reads the triage doc, treats it as current state, and never verifies against `git log` or the cited file:line on `development` HEAD.

**Wave-9 observed cases (2026-05-29):**
- `docudesk` fix-agent claimed C1/C2/C3 wave-3 fixes were absent → verified directly: all three were in commit `78b94f3` on development. Hallucination.
- `openbuilt` fix-agent claimed C1-C4 of wave-3 PR #183 were "UNFIXED FROM WAVE-3" → verified: PR #183 merged at `30abf33`, SchemaMapper injection at line 127, ExportJobService::loadJob() at line 386. Only C5 was a genuine net-new finding.
- `ZAA` fix-agent (positive case): correctly recognized all 5 triage fixes were already on HEAD (`06cf556` + `9267573`), reported "nothing to do." Difference: the brief had explicit "VERIFY before flagging" wording.

**Why:** Sonnet treats the triage doc as authoritative ground truth. Without explicit grounding ("verify against current HEAD"), it defaults to the doc's framing rather than reading the actual code.

**How to apply:**
- Every fleet-fix brief that references a prior-wave triage doc MUST include verbatim:
  > "CRITICAL REMINDER: Sonnet agents have fabricated wave-X unfixed claims. Read the actual code on `development` HEAD before claiming any wave-X fix is missing. The triage doc reflects state at commit {sha} — verify each fix landed (or apply it now if not)."
- Trust verification reports from agents that follow the recipe (read git log, grep cited file:line, then act). Distrust reports that go straight to "applying fix" without a verification subsection.
- Estimated fabrication rate in Wave-9: 2 out of 11 sonnet fix-agents — ~18%. High enough to warrant the mitigation in every brief.

Related: [[opus-for-research-agents]] (research/brief-authoring needs Opus; mechanical fix-application is fine on Sonnet). The fabrication risk doesn't go away on Opus but is materially lower.
