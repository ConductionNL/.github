---
name: fix-found-debt-for-the-sig-audit
description: Ruben 3 Nov 2026 - SIG lanes FIX every failure, risky test and inherited red gate they find (overrides CLAUDE.md "inherited debt is reported, not fixed") because the fleet goes into a SIG audit
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
Ruben, 3 Nov 2026: "We should fix any failures and risky test that we find along the way, since we are going up for a sig audit there is no point in ignoring technical debt."

**Why:** the fleet is preparing for a SIG audit; inherited debt counts against us there regardless of who wrote it.

**How to apply:** for SIG work this overrides the CLAUDE.md inherited-debt rule (2026-09-12). Every failing/erroring/risky test and every inherited red hydra gate a lane meets in its app is fixed in that app's batch PR (REVIEW areas as separate held PRs; screens' src/** and lib/Settings/** reported, not touched). Fix code, never the gate or expectation. Rule text in ~/sig-lanes/shared/BRIEF.md "FIX THE DEBT YOU FIND". Related: [[local-verify-then-admin-merge]].
