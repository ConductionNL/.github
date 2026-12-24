---
name: test-rbac-without-query-filters
description: "Prove an RBAC rule with unfiltered calls as real test users and anonymously; a query filter in the probe hides whether RBAC did the filtering"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: prompts-2026-01.md
  visibility: public
---

On 2026-01-22 the agent tested a conditional rule ("modules registered by a Leverancier are public")
with `?geregistreerdDoor[]=Leverancier` in the URL. Ruben: "Don't use the query filters in your
tests, they prevent testing if RBAC [works]". The filter returns the same rows whether or not RBAC applies.

How Ruben wanted RBAC proven that month:
- Call the plain list endpoint (`/api/objects/{register}/{schema}`) with no filters, once anonymously,
  once as a user with the group (for example gebruik-beheerder) and once as a user without it.
- Use fresh test users on the softwarecatalog pattern (testN@test.nl, created through the registration flow), not admin, which bypasses rules.
- Check both directions: the object you should see is there, and the one you should not see is absent (2026-01-11: "public users can't get the object even if they just created it").
- Make the API call yourself and show the result; "did you test it?" came up dozens of times this month.

**Why:** a probe that filters the result set itself cannot fail when RBAC is broken.
**How to apply:** in every RBAC test, the only thing that changes between calls is the identity.

Related: [[register-baseline-public-is-not-anonymous-access]], [[or-rbac-and-multitenancy-intent-2026-01]]
