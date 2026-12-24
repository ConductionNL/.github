---
name: a-red-upstream-of-the-suite-reports-nothing-about-the-suite
description: "A red upstream of the suite reports nothing about the suite"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---
# A red upstream of the suite reports nothing about the suite

**dossiq, 2026-09-19.** All six PHPUnit cells were red on `development` and had
been for the whole programme. Nobody could say which tests failed, because
**none ran**. `occ app:enable dossiq` died before the suite started:

```
Error: Maximum call stack size of 16728064 bytes reached. Infinite recursion?
  in server/lib/private/AppFramework/Utility/SimpleContainer.php:77
```

Four classes formed a ring in constructor injection, and three post-migration
repair steps resolved into it, so the app could not be installed at all.

🔑 **A CELL THAT DIED IN SETUP LOOKS EXACTLY LIKE A CELL WITH FAILING TESTS.**
Both are one red X. Read the log for `Tests: N` before believing any claim
about which tests are broken; if that line is absent, nothing was measured.

## Peeling it, one layer at a time

Each fix revealed the next, and each looked like the last:

1. **install crash** — the DI cycle. Fixed: suite runs, 6292 tests, 2 failures.
2. **stub drift** — openregister `development` had added a constructor
   parameter to two classes dossiq stubs. Only visible with a live
   OpenRegister beside the app, so a local run could not see it.
3. **186 risky tests** — `phpunit.xml` sets `beStrictAboutCoverageMetadata` and
   `failOnRisky`, so the step exits 1 while its own summary reads
   `OK, but there were issues! Tests: 6328 ... Failures: 0, Risky: 186`.
   53 `@uses` were missing across 47 test classes.

🔴 **THE JOB SAID FAILURE AND THE SUITE SAID ZERO FAILURES, AND BOTH WERE
TRUE.** Read WHICH STEP failed and what its exit path was, never the job's
conclusion alone. Layer 3 is invisible locally: strict coverage metadata needs
a coverage driver, and with neither xdebug nor pcov installed the local
`phpunit-unit.xml` run sets `failOnRisky="false"` and reports none of them.

## Guard added

`tests/Unit/Architecture/NoConstructorCycleTest` reads every constructor under
`lib/` from source, builds the graph, and fails on any cycle, printing the
chain. It also asserts the scanner resolved a known dependency, so an empty
graph cannot pass for a clean one.

## The stub-drift verdict had two causes and one message

`StubApiDriftTest` compares against whichever `openregister` sits beside the
app. Measured the same hour, the same drift from both ends:

```
local, sibling 3 days behind development:  stub takes 15, real class takes 14
CI, cloning development fresh:             stub takes 14, real class takes 15
```

Nothing distinguished "your stub is stale" from "your checkout is stale", and
the second sends somebody to edit a stub that is already correct. The verdict
now prints the path and revision it read and says CI is the authority.
