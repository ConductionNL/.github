---
name: conflict-of-interest-endpoints-are-idor-and-gate7-passed
description: decidesk's conflict-of-interest endpoints take an arbitrary id from any authenticated user with no per-object check — and gate-7 no-admin-idor reported PASS on the same diff
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  visibility: public
---

# COI endpoints are IDOR — and gate-7 said PASS

Found 2026-08-20 by a test-writing subagent (not by a gate, not by me),
while deepening coverage on decidesk `ConflictOfInterestController`.

**The hole.** All three routes are `#[NoAdminRequired]`:
- `POST /api/conflicts` → `declare()`
- `GET  /api/members/{id}/conflicts` → `forMember()`
- `PUT  /api/conflicts/{id}/action` → `recordAction()`

Each calls only `requireUserOr401()` — an "is anyone logged in" preamble
— then passes the caller-supplied `{id}` straight into
`ConflictOfInterestService`, which contains **zero** caller-scoping
(`grep -cE 'getUID\(\)|currentUser|requireUser'` → 0). No middleware or
route-level guard exists either. So any authenticated user can read any
member's conflict declarations and record an action on any declaration.

**Why the gate missed it.** `[gate-7] no-admin-idor: PASS` on the very
diff that touches this controller — even though gate-7's own skill doc
says a "no user → 401" preamble is NOT a guard and must be ignored.
Either the gate treats `requireUserOr401()` as a guard, or its
diff-scoping skipped these methods. **A green gate-7 is not evidence
that a `#[NoAdminRequired]` endpoint is scoped** — read the method body
and follow the id into the service.

**Deliberately NOT fixed on the spot.** The right rule is a product
decision (may the member themselves record an action? only the chair /
griffier? the body's secretary?), and guessing it would either break a
real flow or leave a different hole. Raised for Ruben instead.

Pre-existing: the controller predates the Back to Six work (last real
change `9ca65940`); the model-debt change only retargeted its
`membershipId` parameter.

Related: [[a-guard-must-be-checked-in-the-positive-direction]],
[[gates-that-lie-about-their-own-subject]], [[decidesk-back-to-six]].
