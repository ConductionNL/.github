---
name: a-bare-control-param-is-a-property-filter
description: OpenRegister applies an UNRECOGNISED query parameter as a property filter, so `?limit=200` returns an empty result set with HTTP 200 — 47 learniq queries were silently returning nothing
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**2026-08-24/25.** OpenRegister control parameters carry a leading underscore. An **unrecognised parameter is not ignored — it is applied as a PROPERTY FILTER**. So `?limit=200` asks for objects whose `limit` property equals 200. Nothing has one, and the endpoint answers **HTTP 200** with a well-formed `{"results":[],"total":0}`.

Probed live against the dev instance:

```
?_limit=200      -> total=3
?limit=200       -> total=0
?bogusprop=xyz   -> total=0     <- IDENTICAL shape
```

🔑 **That third probe is the whole finding: a bare control parameter is indistinguishable from a nonsense property name.** `resp.ok()` is true, the list is empty, the view renders its empty state and reports success. Nothing logs, nothing throws, nothing goes red. Always probe a KNOWN-BAD parameter alongside the suspect one — if they return the same shape, the parameter is being consumed as a filter.

**Scale, measured 2026-08-25: 47 occurrences across 24 learniq view files** — every one an OpenRegister object-API call. Exactly ONE call in the whole app used the correct form. Fixed in learniq#597.

🔴 **The test suite could not catch it, because the SPECS HAD THE SAME TYPO.** learniq#591 fixed the fixture queries and recorded the consequence: *"This spec ran 0 of its 4 tests on every green CI run."* The guard read an empty list and skipped as "No top-level Course seeded" — blaming the fixture for a typo in the query. When #591 made those tests run, they immediately failed, because the views they exercise had the same bug. **The 7 red e2e tests were not a regression; they were the first honest measurement.**

⚠️ **Blast radius must be checked by CLONE-AND-GREP, not code search.** GitHub code search returned **0 hits for `openregister.trigger-schedule` in integriq — a string that provably occurs 4 times**. Its negatives are worthless across these repos. Swept properly: decidiq, dossiq, stackiq, hermiq all have zero bare control params; this was learniq-only.

⚠️ When sweeping a token like this, anchor the edit on `?limit=` / `&limit=`, never bare `limit=` — the latter matches inside `_limit=` and produces `__limit=`. Verify afterwards with `git diff -U0` that every changed line contains the token, and grep for the double-prefixed form.

Related: [[or-gotchas]], [[a-check-that-reads-the-source-cannot-see-the-artifact]], [[the-instrument-reported-success-four-times]]
