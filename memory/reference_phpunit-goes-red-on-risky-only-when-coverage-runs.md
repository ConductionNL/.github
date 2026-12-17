---
name: phpunit-goes-red-on-risky-only-when-coverage-runs
description: "Adding a collaborator to a constructor turned 6 PHPUnit matrix cells red with ZERO test failures; the strict-coverage RISKY check only fires when a coverage driver is collecting, so a plain local phpunit run cannot reproduce it."
metadata:
  node_type: memory
  type: reference
  originSessionId: ecc457a5-7782-4e05-93c5-01a7902a94e9
  modified: 2026-09-02T17:42:57.839Z
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴 **A GREEN LOCAL `vendor/bin/phpunit` DOES NOT PREDICT CI.** Measured 2026-09-02
on dossiq: adding `SchemaSlugResolver` to `SettingsService`'s constructor turned
**all six** PHPUnit matrix cells red while reporting:

```
OK, but there were issues!
Tests: 2757, Assertions: 16227, Deprecations: 7, Skipped: 3, Risky: 10.
##[error]Process completed with exit code 1
```

**Zero failures, zero errors, exit 1.** The 10 RISKY entries all said:

```
This test executed code that is not listed as code to be covered or used:
- OCA\Dossiq\Service\Settings\SchemaSlugResolver
```

## Why it cannot reproduce locally

`phpunit.xml` sets `beStrictAboutCoverageMetadata="true"` and `failOnRisky="true"`.
The strict-coverage check **only runs while a coverage driver is collecting**. CI
generates a Clover report; a plain `vendor/bin/phpunit` does not, so the same
suite is green locally.

🔴 **THERE IS NO LOCAL INSTRUMENT FOR THIS. `php -d pcov.enabled=1 …
--coverage-clover=…` DOES NOT WORK HERE** and, worse, does not fail: PHPUnit
prints *"No code coverage driver available"* as a warning, runs anyway, and
reports **zero risky**. Neither pcov nor xdebug is installed on this box or in
the dev container (`php -m | grep -iE 'pcov|xdebug'` → nothing). I trusted that
run once and shipped a second red CI round. Ask what the instrument would say if
the thing were broken: this one says the same either way.

🔑 **Verify STATICALLY instead**, and over the class not the instance. The
finding is exactly *"executed a class not listed as covered or used"*, and
`requireCoverageMetadata="false"` means it can only fire on a test that HAS
`@covers`. So: every test carrying `@covers` that constructs the changed class
must list the new collaborator.

```bash
grep -rln "new SettingsService(" tests/   # then check each for @covers + @uses
```

## The fix

Add the executed collaborator to the test class docblock, next to its siblings:

```php
 * @covers \OCA\Dossiq\Service\SettingsService
 * @uses \OCA\Dossiq\Service\Settings\SchemaKeyReconciler
 * @uses \OCA\Dossiq\Service\Settings\SchemaSlugResolver   <- add
```

⚠️ **Any class a constructor instantiates counts**, not just ones the test calls.
So injecting or `new`-ing a new collaborator in a widely-constructed service can
redden dozens of unrelated tests at once. Grep the failing test names: they will
all be tests of the CLASS THAT GAINED THE DEPENDENCY, which is the tell.

Belongs with the family in [[hub_ci-lies]]: the instrument ran and said OK, and
the exit code disagreed.

## `failOnRisky` is PER REPO, so the same count is fatal in one app and decorative in another (2026-09-19)

Measured while turning the 21-app fleet green. Two repos, same run, same rule:

- **dossiq**: `Tests: 6338 … Errors: 2, Risky: 4` → all SIX PHPUnit cells red.
  Four risky tests were enough, because dossiq sets `failOnRisky="true"`.
  One missing `@uses \OCA\Dossiq\Service\WorkingDayCalculator` did it (#3060).
- **openregister**: `Tests: 23870 … Errors: 1, Failures: 1, Risky: 762` → eight cells red,
  and **the 762 were irrelevant**: openregister's `phpunit.xml` sets `failOnRisky="false"`.
  The real cause was the 1 error + 1 failure, both BPMN.

🔑 **Read `failOnRisky` in that repo's `phpunit.xml` BEFORE you touch a risky count.**
I very nearly spent a lane on 762 findings that cannot fail anything. The big number is
the loudest thing in the log and the least likely to be the cause; the single error two
screens further up was the whole story.

Corollary for triage: when every cell fails identically, get the `Tests: … Errors: …,
Failures: …, Risky: …` summary line FIRST and check each number against that repo's
own config, rather than reading the longest block.

Same family as [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]]:
a number is only an answer once you know which question that repo's config asks.

**CORRECTION: there IS a local instrument (found 2026-10-03/04, portaliq#1116 and #1156).** The image `ghcr.io/juliusknorr/nextcloud-dev-php83` has Xdebug. A throwaway container (`docker run --rm --network none`, the clone mounted, `-e XDEBUG_MODE=coverage` or `-d xdebug.mode=coverage`, `--coverage-clover`) reproduced CI's exact risky tests (7 naming `InstanceLoopback`; 23 naming `CaseRowMarker`/`PortalFieldProjector`) and showed 0 after adding `@uses`. Use the clone's OWN `vendor`: a `vendor` symlinked to another clone loads that clone's `lib/` and reads 0% coverage. The container also shows ~46 environmental errors (no installed Nextcloud root), with and without coverage; ignore those.

**At fleet scale (1 Nov 2026, dossiq):** all 8 PHPUnit cells had been red since 30 Oct with 0 failures and 301 risky tests (154 missing @uses pairs across 92 test classes). The missing classes were mostly value objects that refactors had pulled out. Merging with `--admin` on a plain local green kept making it worse, because a plain run cannot see risky-under-coverage. pipelinq and shillinq showed the same 8-cell red. Rule: a "local green" merge needs a targeted **pcov** run of the touched tests (0 risky), and a fleet app whose whole PHPUnit matrix is red must never have PHPUnit treated as an inherited red in a merge rule, or no PR on it can be judged at all.
