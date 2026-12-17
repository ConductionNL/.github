---
name: deferred-register-import-invalidates-every-e2e
description: A register fragment is inert until imported — e2e run before the import tests the OLD app and fails on missing data, looking exactly like broken UI
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

# A deferred register import silently invalidates every e2e run

2026-08-19, decidesk Back to Six. Nine changes shipped register.d
fragments (goal, decision-template, faction seeds, schema retargets).
EVERY apply agent was told "defer live re-import, the orchestrator owns
it" — a sensible per-agent rule that, repeated across nine agents,
meant **nobody ran it**. The JSON was on disk and in git; the database
had none of it.

**Symptom:** 9 of 10 brand-new e2e specs failed with
`expect(locator).toBeVisible() failed / element(s) not found` and page
timeouts. That is indistinguishable from "the widgets don't render" —
I nearly filed it as a rendering regression.

**The cheap discriminator (do this BEFORE reading a single trace):**
ask the live API whether the schema/objects even exist —
`GET /apps/openregister/api/objects/<register>/<schema>?_limit=1` and
read `total`. Here: `goal total=5` (an earlier agent had imported),
`decision-template total=ERR` (schema absent) ⇒ partial import, not a
UI bug. After `POST /apps/<app>/api/settings/load`: 13 templates,
5 goals, 2 faction bodies — and the tests could finally mean something.

**Rules:**
- A declarative schema change is **inert until imported**. Nothing in
  git status, vitest, phpunit, Ajv or the gates can see the gap —
  they all read the FILES.
- Re-import, then verify the schema is live, and only then run e2e.
- When delegating, "defer X to the orchestrator" is only safe if the
  orchestrator has X on a list. Nine deferrals = one forgotten step.

Related: [[annotation-only-schema-change-never-deploys]],
[[or-aggregation-dialect-silently-discarded]] (OR seed import is
CREATE-ONLY), [[decidesk-back-to-six]].
