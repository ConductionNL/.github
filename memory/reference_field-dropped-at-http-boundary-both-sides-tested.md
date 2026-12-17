---
name: field-dropped-at-http-boundary-both-sides-tested
description: A new parameter existed on BOTH sides of an HTTP boundary and not IN it — the route destructured a fixed field list — so caller tests and workload tests both passed while the feature was dead; the symptom was a misleading ENOENT
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-01T09:17:31.367Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

2026-08-01, hermiq#98/#99. Added `toolRepo` to the ExApp stage: to the PHP
caller, to `runStage()`, and tests for both. It still did not work.

🔑🔥 **The route destructures a FIXED LIST of body fields**, and nobody added it
there:

```js
const { repo, ref, command, forgeToken, ... } = payload;   // toolRepo silently gone
```

**No test crossed that line.** The JS tests call `runStage()` directly; the PHP
tests mock the transport away. Between them they covered everything except the
one place the field was lost. A parameter can exist on both sides of a boundary
and not in it, and per-side coverage is exactly what hides that.

⚠️ **The symptom pointed at the wrong layer.** A dropped `toolRepo` made the
command resolve in the wrong tree, so the error was
`spawn scripts/... ENOENT` — a missing FILE. That reads as a bad clone, a bad
command, or a bad repo. Nothing about it suggests the field never arrived. Found
only by running the feature live, not by any test.

**How to apply — two guards, and the second is the general one:**
1. A ROUTE test that drives the handler and asserts every body field reaches the
   workload. (Export the handler if needed. ⚠️ Do NOT let it *skip* when the
   handler is unreachable — the first version did, passing while asserting
   nothing, which is the same false coverage that caused the bug.)
2. A STRUCTURAL check that reads the workload's signature and requires the route
   to mention every parameter it accepts. Cheap, needs no HTTP, and catches the
   class rather than the instance.

Keep the destructuring explicit (an untrusted body must not be spread into the
workload) — the field-drop is the price of that allowlist, so pay it with tests.

Related: [[api-green-is-not-ui-green]],
[[hermiq-sidecar-egress-jail-optional-and-inactive]] (assertions that
read the artefact instead of exercising it).
