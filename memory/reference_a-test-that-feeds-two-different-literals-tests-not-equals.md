---
name: a-test-that-feeds-two-different-literals-tests-not-equals
description: A guard test that hands the comparison two obviously different values asserts only that != works, and stays green while the guard is inert in production.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

🔴 **A GUARD TEST THAT FEEDS TWO DIFFERENT LITERALS IS A TEST OF `!==`.**
filinq's optimistic-lock tests passed `version: 'stale'` against a double whose
etag was `'etag-now'` and asserted the write was refused. Every one was green
for the entire time the guard was inert in production, because the production
failure needs the two values to be **equal when they should differ** — which no
synthetic pair of literals can produce. See
[[an-etag-is-not-a-version-token]].

🔑 **Write the case from the DEFECT's shape, not from the guard's.** The test
that catches it sets the double's stale channel (the etag) to the very token the
caller presents, and changes the channel the guard is supposed to read (the
content). Then confirm it goes red against the old code before keeping it.

🔑 Generalises to any precondition compared as a scalar: a nonce, a revision, an
`If-Match`, a checksum. Ask what the double would have to look like for the
guard to WRONGLY pass, and build that.
