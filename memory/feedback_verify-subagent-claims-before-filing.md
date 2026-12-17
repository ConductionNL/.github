---
name: verify-subagent-claims-before-filing
description: "Read the code yourself before filing/acting on a subagent's defect claim — a 2026-07-17 report was right about a real bug and wrong about a \"missing\" security check"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 49378b68-cd0b-446a-b744-4388929d2015
  hub: hub_agent-orchestration
  visibility: public
---

**Never file an issue, or spec around a defect, on a subagent's word alone — open the cited file and read past the cited lines first.**

**Why:** 2026-07-17, a cross-check agent (opus, thorough, correct on the big structural finding) reported TWO OpenRegister defects:
1. ✅ **Real**: `DestructionService::executeDestruction()` passes an unknown named parameter ⇒ `\Error` escapes `catch(\Exception)` → filed as or#2021 ([[or-destruction-execution-green-but-dead]]).
2. ❌ **False**: "dual approval never checks that approvers are distinct — `approveList` only counts `approvals >= 2`". The agent quoted `DestructionService.php:323-360` accurately — but the distinct-approver check sits at **:366-382**, just past where it stopped reading. It compares first vs second approver, logs a warning, `array_pop`s the invalid approval and returns.

Filing #2 would have burned reviewer time on a fabricated security vulnerability in a security-sensitive path and damaged the credibility of the real finding shipped alongside it.

**How to apply:** for every claimed defect, (a) open the file at the cited line AND read the whole function/branch — truncated reads are the dominant failure mode, not fabrication; (b) grep for callers/tests to judge whether it is live or dead code; (c) only then file. Cost is ~2 minutes per claim. Same discipline as [[hydra-gate-runner-aborted-on-unset-pr-body]] ("verify your verifier") and [[sonnet-fabrication-wave-claims]] — but note this was a *strong* model reading *correctly* and simply stopping early, so model tier is no exemption.
