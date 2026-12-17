---
name: a-cache-that-is-never-written-to
description: "I nearly shipped a cache-invalidation fix for OpenRegister's queryCache, which is created and cleared but never populated — an asymmetry that looks like a bug and cannot cause one."
metadata:
  node_type: memory
  type: reference
  originSessionId: 6d0fe027-52f8-4c66-9774-c7e3909eb1f5
  modified: 2026-08-29T22:21:25.033Z
  hub: hub_ci-probe-design
  visibility: public
---

🔴🔥**AN INVALIDATION ASYMMETRY IS ONLY A BUG IF SOMETHING POPULATES THE CACHE.**

2026-08-29, chasing an intermittent dossiq failure (PUT accepted 200, a read 15s
later returns the old value). In `OpenRegister/lib/Service/ObjectService.php`:

    saveObjects()  (bulk)   -> cacheHandler->invalidateForObjectChange()
    bulk delete             -> cacheHandler->invalidateForObjectChange()
    saveObject()  (single)  -> NOTHING   (lines 1489-1802, zero cache calls)

A textbook stale-read cause, and it matched the symptom exactly. One grep from
writing the fix, I asked what actually fills that cache:

    grep -rn "queryCache->set" lib/     # -> nothing
    grep -rn "openregister_query_results" lib/
    # created via createDistributed(), cleared in 3 places, NEVER written

`$queryCache` holds nothing, so failing to invalidate it cannot serve stale
data. The single-object `$objectCache` is a plain PHP array — request-scoped, so
it cannot survive into the next HTTP request either. Only
`$nameDistributedCache` is genuinely populated (object NAMES, for relation
labels and pickers) — that one IS a real latent bug, but it does not feed the
`title` of a direct GET, so it was not the failure either.

🔑**Before fixing a "missing invalidation", find the `->set()`.** A cache that is
created and cleared but never populated is dead scaffolding: the asymmetry is
real, the bug is not. Shipping the fix would have been pure motion — and worse,
it would have looked like the cause was found and closed.

⚠️This was the FIFTH hypothesis to die on evidence for one symptom (after: wrong
object, new-record-created, lost payload, rejected write). Two of the five were
mine, and one — "the edit saved a different object" — came from pairing an id
with a title using a 200-char TEXT WINDOW over minified JSON. Parsing the actual
response bodies out of the Playwright trace's `resources/` blobs reversed it:
the id WAS the right object. **Never pair two fields by proximity in a blob;
parse the structure.**

🔑**A local reproduction that does NOT reproduce is still a result.** Driving the
same API three ways (partial body -> 400, full body -> 200 applied, full body
with `@self` -> 200 applied, DB and API agreeing every time) proved the write
path sound and moved the suspect to CI-load concurrency. Filed as dossiq#1454
with everything ruled out, so the next person starts where I stopped.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]], [[a-gate-message-that-describes-the-wrong-comparison]], [[i-measured-the-wrong-version-three-times]].
