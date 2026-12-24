---
name: a-catch-that-returns-the-legitimate-value-hides-the-bug
description: openregister's quota read 0 for every user on NC34 because the catch returned 0 — the same value the method legitimately returns
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥**`QueryBuilder::execute()` WAS REMOVED IN NEXTCLOUD 34 AND EVERY QUOTA READ
SILENTLY RETURNED 0.** `UserService::getUsedSpaceMemorySafe()` threw
"Call to undefined method …QueryBuilder::execute()" on every call — and its own
`catch (\Exception)` logged a warning and `return 0`.

**`0` is also what the method legitimately returns when it cannot determine the
size.** So "the API this depends on no longer exists" and "no data" were
indistinguishable to every caller, and no test caught it because the method
returns 0 either way.

🔑**A catch that returns the SAME value as the success path's "nothing found"
cannot be observed.** Give the failure branch a distinguishable outcome — throw,
return null, or a sentinel — or the next breakage hides just as quietly.

🔑**IT WAS FOUND IN THE E2E SERVER LOG, NOT BY AN ASSERTION** — three lines deep
in a JSON log entry attached to a Playwright run that failed for an unrelated
reason. When reading a CI log for one failure, scan the app log for others.

Fixed in openregister#2821 (`executeQuery()` — it is a SELECT; `executeStatement()`
is for writes). Related: [[the-instrument-reported-success-four-times]].


## A 404 from a LIST is not a 404 from an OBJECT (2026-08-26, learniq)

Four learniq views `console.error`ed whenever their record 404'd, so opening a stale link produced an application error and every "no console errors" e2e assertion failed on normal navigation. The fix is to treat an absent record as INPUT — render a not-found state, stay quiet — and keep `console.error` for genuine faults.

**I applied that to a view where it was wrong, and nearly shipped it.** `PupilDossierTimelineView.loadAll()` issues LIST queries (`fetchSchema('DossierNote', 'learnerId=…&_limit=200')`). A list 404 does not mean "this learner has no dossier" — **an empty dossier is an empty result set with HTTP 200.** A 404 there means the SCHEMA did not resolve: a misconfigured register. Quietly rendering "no dossier found" would have reported a broken environment as an empty timeline — the exact bug this file is about.

🔑 **Absence has a different HTTP shape per endpoint kind.** For a single object, 404 IS the absence answer. For a collection, absence is `200` + `[]`, and 404 means the collection itself does not exist. A catch that cannot tell them apart converts an infrastructure fault into a legitimate-looking empty screen.

🔑 **Set the "expected absence" flag AT THE LOOKUP THAT CAN LEGITIMATELY MISS, not in the catch.** Both Portfolio views await a single-object fetch AND a list inside one `try`. Branching on `err.status === 404` in the catch would let a list failure take the quiet path. Branching on `err.notFound`, set only inside `fetchObject()`, keeps the quiet branch to the one case that is genuinely expected. The single fetch happening to run first made the naive version *appear* correct — correct by ordering luck is not correct.
