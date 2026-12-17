---
name: a-scoping-filter-that-stops-at-the-join
description: "OpenRegister's aggregation narrowed the PARENT rows to one tenant and computed the JOIN over every tenant — the page showed another administration's budget as this one's, with no error and a completely plausible number."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-26T09:39:24.746Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

openregister `AggregationRunner::applyJoin()`, found 2026-08-26 while verifying
something else. **A caller's narrowing filter scoped the parent rows and never
reached the joined aggregate.**

Measured on a live instance. `CommitmentLine` narrowed to `ADM-001`:

- the parent sums were correct — only ADM-001's lines;
- `joined: CommitmentBudget.authorised_amount` came back **160,000,000** =
  ADM-001's own 80,000,000 **plus both of `adm-demo`'s** (50,000,000 +
  30,000,000), because the join matches on `programmeCode` alone.

The Authorized column rendered another tenant's money. 🔴🔥**No error, no
warning, and a number that looked entirely reasonable** — nobody reads
80 vs 160 million and thinks "cross-tenant read".

## The tells

🔑 **The docblock asserted the property the code did not have.** It said, in
`mergeNarrowingFilter()`: *"the failure mode is 'your narrowing did not apply',
never 'you saw more than you should'."* True of the parent. The join bypassed it
entirely. A comment describing an invariant is not the invariant — sibling of
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

🔑 **Three security controls were enumerated and numbered in that same docblock**
(list permission on the joined schema, tenancy predicates, cache-key isolation).
Being explicit about three made the fourth invisible: the list read as complete.

🔑 **A join is a SECOND query.** Every predicate the caller supplies has to be
answered twice. If a control is applied where the rows are selected but not
where the joined rows are selected, the composite result mixes populations.

## The fix, and the trap inside it

Forward the caller's filter to the join — but **only for keys the joined schema
declares**. A filter on a property a schema does not have is not an error here:
it matches nothing and returns an empty set ([[a-bare-control-param-is-a-property-filter]]).
So blindly forwarding every key would silently zero the join instead of
narrowing it — trading a figure that is too big for one that is always wrong,
and in the direction that looks like "no budget yet".

The declared `join.filter` still wins on conflict, same asymmetry as the parent.

## Verification that actually discriminated

- **Must-fail control**: disabling the merge made the new test report `1400.0`
  where `1000.0` was required — the exact leak.
- **Live decisive control**: added a 7,000,000 budget to `adm-demo`; `adm-demo`
  went 80,000,000 → **87,000,000** while `ADM-001` stayed **80,000,000**. Before
  the fix ADM-001 would have read 167,000,000.
- ⚠️ The first attempt at that control was **inconclusive and looked fine** —
  the aggregation cache is 60s, so both tenants returned stale identical
  numbers. And both administrations coincidentally totalled 80,000,000
  (50+30 vs 80) and both had realised 2,500,000. **Symmetric fixture data hides
  a scoping bug**: pick a control value nothing else can produce.

🔑 **I found this only because a joined number was 2× what the data held.** The
unit tests passed, 17,299 of them. The e2e passed. It took reading one figure
against the rows behind it.
