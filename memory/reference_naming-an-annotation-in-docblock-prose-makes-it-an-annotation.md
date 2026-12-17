---
name: naming-an-annotation-in-docblock-prose-makes-it-an-annotation
description: "Writing \"Declared with @uses\" in a PHPUnit test docblock parsed as an empty @uses and warned once per test method; the whole class of failure is invisible to phpunit --no-coverage."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-06T11:11:15.173Z
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴🔥 **A docblock is parsed, so prose that NAMES an annotation becomes one.**

I added a correct `@uses \OCA\Shillinq\Service\SubjectCostAggregator` and, in
the same block, a comment explaining it: *"Declared with @uses because the
configs set beStrictAboutCoverageMetadata…"*. PHPUnit scans the whole docblock
and read that bare word as an annotation with no value:

    8 tests triggered 8 PHPUnit warnings:
    1) SubjectCostServiceTest::testInScopeHoursAreSummedAndPriced
    "@uses " is invalid

**Eight warnings, one per test method in the class**, and the job stays red.

🔑 Never write `@covers`, `@uses`, `@dataProvider`, `@group`, `@spec` or `@e2e`
as a bare word in narrative text. Describe it ("the annotation beneath this
text", "the exclusion marker") or drop the `@`. The same applies outside PHP:
a `@e2e exclude …` quoted in a `.spec.ts` header is still a tag to the gate
that scans the file.

🔑 Put `@covers` and `@uses` ADJACENT at the END of the block, prose above
them, matching `SpendAnalyticsControllerTest` — the shape CI already passes.

## The trap underneath: none of it is visible without coverage

This shillinq change went red on CI twice, and BOTH failures were invisible to
every local run available on this box.

**Round 1, risky tests.** The test builds a real `SubjectCostAggregator` while
declaring only `@covers SubjectCostService`. `beStrictAboutCoverageMetadata=
"true"` makes an undeclared execution RISKY and `failOnRisky="true"` fails the
job. CI printed:

    OK, but there were issues!
    Tests: 5049, Assertions: 46968, Risky: 4.

**The counts are IDENTICAL to the local run.** Only `Risky: 4` differs, and
the local run never produced it.

**Round 2, the prose token above.**

🔑🔥 **Annotation parsing happens as part of coverage-metadata resolution, so
`phpunit --no-coverage` cannot see either failure.** MEASURED, not assumed: I
put the broken prose back and ran locally — `OK (8 tests, 19 assertions)`,
exit 0. A negative control that stays green is the tell that the instrument is
blind, not that the code is fixed.

⚠️ This box has neither pcov nor xdebug and no passwordless sudo to install
one (`php -m | grep -iE 'xdebug|pcov'`), so the condition is genuinely not
locally reproducible. When that is true, SAY SO and let CI judge, rather than
reporting a green `--no-coverage` run as verification. Sibling:
[[read-the-exit-code-not-the-summary-line]] — same family, and here the
summary line even said "OK".

🔑 Cheap pre-check before pushing a new test that constructs anything real:

    grep -nE "^\s*\*.*@[a-z]+" <test> | grep -vE "@(param|return|var|covers|uses|throws|category|package|author|copyright|license|link)\b"

Related: [[an-orphaned-read-capability-falls-between-two-gates]] (the change
this happened on) and [[eslint-clean-is-not-prettier-clean]] — the same push also went red on
`prettier`, on one single-quoted string containing an apostrophe, because I
never ran prettier at all.
