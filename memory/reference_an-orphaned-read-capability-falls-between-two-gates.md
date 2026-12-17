---
name: an-orphaned-read-capability-falls-between-two-gates
description: "shillinq shipped ~950 lines of spec-tagged, unit-tested subject-cost code that nothing could call; gate orphan-auth matches READ/GUARD verbs and orphaned-write-capability matches WRITE verbs, and aggregate()/ratesFor() match neither."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-06T08:23:15.020Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

🔴🔥 **A capability can be specified, implemented, spec-tagged, unit-tested and
completely unreachable.** shillinq's `SubjectCostAggregator` (196 lines) and
`HrmqCostRateAdapter` (277 lines), plus 475 lines of their own tests, had **no
route, no controller, no listener, no DI registration and no string
`container->get`**. The only references outside their own files were two
docblocks and one unchecked task box. PR #483 landed the second one as "the
last link in the ADR-081 chain"; the chain never reached a caller.

## Why the two gates built for exactly this both missed it

| gate | matches | verdict |
|---|---|---|
| `orphan-auth` | READ/GUARD verbs: `is*` `requires*` `validate*` `authorize*` `check*` `ensure*` `verify*` `assert*` | no match |
| `orphaned-write-capability` | WRITE verbs: `post` `create` `save` `emit` `dispatch` `notify` `write` `export` `generate` `submit` `record` `settle` `clear` `reconcile` `seed` `publish` `issue` | no match |

The methods are `aggregate()` and `ratesFor()`. **A pure read that is neither a
guard nor a write falls between the two verb lists**, and the second gate was
itself written after an orphan sweep *on this same app*.

🔑 **The verb lists are the gate, not the idea.** Before trusting "no orphan
findings", check whether the capability's entry point is even a candidate:
`grep -c "public function <verb>"`. A capability named for its arithmetic
(`aggregate`, `resolve`, `derive`, `project`, `price`, `rank`) is invisible to
both.

## The e2e exclusion is the second half of the trap

Every scenario in `openspec/specs/subject-cost-aggregation/spec.md` carried
`@e2e exclude … asserted by PHPUnit`. That is defensible per scenario and fatal
in aggregate: **a capability that opts out of e2e wholesale has nothing left
that would notice it has no door.** PHPUnit calls the class directly, so it
passes with the route, the controller and the DI wiring all absent.

🔑 **If EVERY scenario of a capability is `@e2e exclude`, that is the finding.**
At least one scenario has to prove the thing is reachable, or the suite is
asserting arithmetic in a vacuum. See [[collecting-a-spec-is-not-running-it]] and
[[the-node-i-tested-is-not-the-node-that-runs]].

## Cheap detection, no gate needed

    git grep -l "@spec openspec/specs/<capability>" -- lib \
      | xargs -n1 basename | sed 's/\.php$//' \
      | while read c; do echo "$c: $(git grep -c "$c" -- lib appinfo src | grep -v "/$c.php" | wc -l)"; done

A class whose only in-`lib` reference is its own file is the shape. Confirm with
`appinfo/routes.php` and the `Application`/`Bootstrap` registrations before
calling it dead: three valid indirect seams exist (see
[[an-apphost-route-needs-two-steps-declaring-it-and-binding-it]]).

## Fixed 2026-09-06

Wired as `GET /api/subject-cost` (shillinq), with `SubjectCostService` supplying
the piece that was genuinely missing: **nothing read an hour set for a
subject**, so neither existing class could ever have been called even with a
route. Related: [[a-gate-finding-is-a-question-not-an-instruction]].
