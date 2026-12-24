---
name: phpunit-discards-coverage-for-a-test-that-touches-an-unlisted-class
description: "Under beStrictAboutCoverageMetadata PHPUnit marks a test risky AND throws away its coverage, so a coverage guard reads a huge drop while every test stays green"
metadata:
  node_type: memory
  type: reference
  originSessionId: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc
  modified: 2026-10-05T03:36:49.800Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Under `beStrictAboutCoverageMetadata`, a test whose execution reaches a class outside its
`@covers` set is marked **risky and its coverage is discarded entirely**. Not reduced: discarded.

Measured on opencatalogi #1735 (05 Oct 2026). `WooReadinessServiceTest` declares
`@covers WooReadinessService`, and its `setUp` built a real `WooCategoryRegistry` to answer a
mocked `sitemapFiles()`. That reached three classes outside the `@covers` set, so **all seven
tests went risky and `WooReadinessService` fell from 218 covered statements to 9** — while
every one of those seven tests still passed. The CI coverage guard reported a **20.87% drop**
that looked exactly like a feature landed without tests. Only 39 added statements were
genuinely uncovered; the rest was this artefact. Fix: the mock returns a literal.

**Why it is hard to see.** A `--no-coverage` run shows no trace of it, which is the run you
reach for when the suite is green and you are hunting a guard failure. The names also appear
in the log under `There were N risky tests:` reading "This test executed code that is not
listed as code to be covered or used" — which is a *heading*, not a result.

🔑 **If coverage collapses on a file your diff barely touched, read what the tests EXECUTE
before writing new tests.** And intersect the failing run's clover uncovered line numbers with
the lines your branch adds, per file, to separate the artefact from the real gap.

Two neighbours on the same box, both from the same programme:
- Coverage cannot be measured in these clones at all (no xdebug, no pcov, no pecl/phpize), so
  local confidence is arithmetic, never a local green → [[a-green-suite-exits-1-without-a-coverage-driver]]
- A `risky` block read as a failure list sent a lane chasing a regression that did not exist →
  [[hub_ci-lies]]

Same family as [[the-instrument-answers-about-something-adjacent]]: the instrument reported on
coverage *metadata compliance* while being read as a statement about test coverage.
