---
name: a-discovery-predicate-narrower-than-what-it-collects
description: A tool that finds files by one predicate and collects a different thing under-reports silently and exits 0 — three apps were written off on one such sentence.
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-27T19:16:46.305Z
  hub: hub_ci-probe-design
  visibility: public
---

**The predicate that FINDS the files must be at least as wide as the thing being
COLLECTED.** A narrower one does not error. It under-reports, and exit 0 makes
the under-report look like an answer.

## What it cost

The fleet demo-data generator swept schema definitions only from files that
also **declare a register**. humaniq declares its register with a list of **54
schema names in one file** and **defines all 54 across thirty others** that
declare no register at all. So every name resolved to no definition, the
resolver dropped them as unresolvable, and the tool printed:

    hrmq: declares no schemas — nothing to generate.

and exited 0. **Three apps were written off as having no schemas on the strength
of that sentence.** humaniq alone has 54 and now ships 162 demo objects.

The message was *accurate about the outcome* and *wrong about the cause* — the
schemas were there, the sweep could not see them. That combination is what makes
it survive review.

## The tell

An app that "has nothing" while its own register names dozens of things. Read
what the register DECLARES and compare it to what the tool RESOLVED — the
mismatch is the diagnosis. 54 named / 0 resolved is not an empty app.

## Widening has its own failure mode — check both directions

Widening discovery to every component file then let files through that the
narrow predicate had excluded for a reason:

- a `components.registers` shaped as a **LIST** (openregister's `avg-bundle.json`)
  crashed `.keys()` → `AttributeError: 'list' object has no attribute 'keys'`.
  A crashed checker is not a finding.
- a descriptor belonging to **another app** (`x-openregister.app: n8n`) got
  seeded into openregister's own output, failing two CI checks on a missing
  `slug`. → [[a-cross-app-id-reference-is-a-runtime-lookup]]

So widen the *find*, and keep the *ownership* and *shape* guards explicit.

## Sibling defects found in the same tool, same shape

- **first-wins instead of merge** for a schema defined across two files
  (pipelinq's `ticket` base + CTI overlay): four apps generated against half a
  schema, and both halves are real schemas so nothing looked wrong.
- **app id from the checkout directory** instead of `<id>` in `appinfo/info.xml`:
  five of eight apps named an app that does not exist.
- **`format` short-circuiting `pattern`**, and `multipleOf` ignored — note a
  Decimal-exact multiple STILL fails, because jsonschema divides in float
  (`2.01 / 0.01 == 200.99999999999997`). Snap in the validator's arithmetic.

🔑 Every one of these produced a plausible, valid, exit-0 result. Prove each fix
by **reverting it and watching the suite go red** — one arm of mine stayed green
under revert because it called the helper directly and never ran `main()`.
→ [[would-the-instrument-say-the-same-thing-if-it-were-broken]]
