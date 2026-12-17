---
name: a-repair-steps-catch-hides-a-slug-that-does-not-exist
description: "A setSchema() slug typo threw on every upgrade, and the repair step's mandatory catch(\\Throwable) turned it into a warning, so an entire RBAC backfill never ran."
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-08-31T20:01:25.142Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`GovernanceRoleScopeProjector::reconcileAll()` called
`setSchema('governancebody')`. decidiq's register declares **`governance-body`**,
hyphenated, like every other slug in the app.

So `findAll()` threw. Its only caller is `ProjectGovernanceRoleScopes`, a repair
step, and a repair step **must** catch `\Throwable` — a throwing repair fails the
whole `occ upgrade`. So the exception became:

```
Governance RBAC scope backfill skipped: Schema slug "governancebody" is not
carried by register "decidiq" (id 28), which carries 91 schema(s). 0 schema(s)
elsewhere on this instance carry this slug.
```

Every upgrade this app ever ran printed that, and **REQ-RBAC-001 never projected
a single body.** Nothing failed. Nothing was done. Measured before/after on a
live instance: it threw; the one-character fix returns **22 bodies reconciled**.

🔑 **The warning even named the real cause and still read as an environment
problem** — "not carried by register", "0 schema(s) elsewhere" sounds like a
misconfigured instance, not a typo in our source.

🔑 **THE CORRECT `catch (\Throwable)` IS WHAT MAKES THIS INVISIBLE.** Do not
remove it. Add a check that does not depend on the code running:

> every `setSchema('…')` literal in `lib/` must name a slug the register or one
> of its `register.d` fragments declares

decidiq has that test now (`RegisterJsonTest`). It fails on the original typo
naming both halves: `governancebody (asked for in
GovernanceRoleScopeProjector.php)`. Eleven other call sites were already
correct; this was the only one, and it was invisible for the app's whole life.

Same family as [[a-gate-finding-is-a-question-not-an-instruction]] and
[[a-catch-that-returns-the-legitimate-value-hides-the-bug]]: a swallowed exception is a feature that silently does not
exist. Fixed in decidiq #1073.
