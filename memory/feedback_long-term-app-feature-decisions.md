---
name: long-term-app-feature-decisions
description: when offering options for a feature design, default the recommendation to the long-term-correct answer (one write path, shared abstractions) over the pragmatic-but-divergent shortcut
originSessionId: dd8520b9-7abd-4b95-9267-39346f76b5f7
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
When presenting design options for a feature in OpenRegister (or any of the Conduction apps), do NOT default-recommend the pragmatic-but-divergent shortcut. The user is building these as long-term apps and prefers paying the unification cost up front to carrying parallel implementations indefinitely.

**Why:** Surfaced 2026-05-02 on `reference-existence-validation` design choice 2b: I recommended (C) "extract a shared service; both SaveObject and GraphQL call it" as pragmatic, vs (A) "refactor GraphQL to route through SaveObject::saveObject" as the long-term right answer. The user picked (A) and explicitly said: "for all feature questions we are building a long term app here." The shortcut would have left two equivalent validation paths to keep aligned forever — exactly the kind of debt they're avoiding by paying refactor cost now.

**How to apply:**
- When the long-term correct answer is "one write path / one source of truth / one canonical pattern" and the shortcut is "duplicate or shim it", recommend the long-term answer first.
- Still surface the shortcut as an option — the user wants to see the trade-off — but don't put it in the default-recommended slot for feature work.
- Bug fixes and one-shot operations are exempt; the rule applies to feature design where the choice will outlive the change.
- Watch for these shortcuts that look pragmatic but create long-term divergence: parallel validation paths, parallel write paths, shadow caches, "we'll unify later" abstractions, copy-pasted business logic in a second handler.
