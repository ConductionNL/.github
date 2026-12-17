---
name: a-shared-identity-key-decides-consolidate-vs-namespace
description: "Counting shared fields got four of twenty schema collisions backwards; what decides it is whether the shared fields identify the record (bsn, kvkNumber, contractNumber)."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-05T19:56:57.638Z
  hub: hub_blast-radius
  visibility: public
---

When two apps claim one schema slug there are two ways out: consolidate onto
one owner, or namespace them apart. The obvious test is how many fields they
share. **That test is wrong**, and it got 4 of 20 backwards on 2026-09-05.

`administration` (humaniq vs shillinq) shares **2 of 34** fields, deep in the
"rename apart" band. One of them is `kvkNumber`. They are the same Dutch legal
entity, seen from HR and from finance.

🔑 **What decides it is whether the shared fields IDENTIFY the record.**

| slug | shared | identity key? | verdict |
|---|---|---|---|
| employee | 3 of 55 | `bsn`, `employeeNumber` | consolidate |
| administration | 2 of 34 | `kvkNumber` | consolidate |
| contract | 4 of 61 | `contractNumber` | consolidate |
| expense | **8** of 25 | none | namespace |
| conversation | 0 | none | namespace |

`expense` is the counter-example that proves it: eight shared fields, more than
any pair that got consolidated, but all of them generic (amount, currency,
status, approval stamps) and **no receipt or expense number**. Nothing says the
two rows are the same expense.

⚠️ **The heuristic over-fires on weak identifiers.** `portalaccount` shares
`email` and nearly went in the consolidate pile. But portaliq's is an OIDC
identity projection (`identityRef`, `claims`, `audience`) and pipelinq's is a
local credential store (`passwordHash`, `mfaSecret`, reset tokens). An email is
a *contact attribute* half the fleet's schemas carry; unlike a BSN it does not
identify the RECORD TYPE. Ask "would two rows with this value be the same
thing?" — for a BSN yes, for an email no.

⚠️ Low overlap can mean "two different things" OR "one thing, two facets". The
count cannot tell them apart; only the identity field can.

Consolidating costs real work, so the test matters: folding `decision` (9 of 64
shared) took five new fields on the owner plus a migration that hit two format
incompatibilities before a single row moved.

Related: [[a-live-schema-row-is-not-a-claim]] (measure declarations, not live rows) and
[[counting-schema-collisions-was-wrong-three-times]].
