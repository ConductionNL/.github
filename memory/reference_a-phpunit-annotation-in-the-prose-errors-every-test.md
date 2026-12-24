---
name: a-phpunit-annotation-in-the-prose-errors-every-test
description: "PHPUnit parses annotations anywhere in a docblock, so naming a tag inside explanatory prose errors every test in the class, and local phpunit does not catch it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 365c3c40-3880-4386-af4f-3e012b91d330
  modified: 2026-09-07T09:03:07.718Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

dossiq's `WOORedactionServiceTest` needed `@uses \OCA\Dossiq\Support\FleetAppId`
(see [[failonrisky-turns-ok-into-exit-1]] below). I added it AND explained why
in the docblock's prose, writing the tag's name with an at-sign inside
backticks.

**PHPUnit parses annotations ANYWHERE in a docblock, not only on their own
line.** The backtick-quoted mention became a second, malformed annotation and
EVERY test in the class errored:

```
"@uses FleetAppId`" is invalid
```

Then I wrote the fix and quoted that error message in the new comment — which
contains the tag again. Shipped the same bug twice, once in the warning about
committing it once.

🔑 **Never write an annotation's name with an at-sign in prose.** Say "the
`uses` annotation below" — no at-sign, backticks around the bare word.

🔑🔴 **LOCAL PHPUNIT DID NOT CATCH EITHER ONE.** `./vendor/bin/phpunit <file>`
printed `OK (5 tests, 13 assertions)` both times; CI failed both times. The
local and CI PHPUnit differ in strictness here, so for annotation problems CI
is the only verdict that counts.

Related, same file, same commit: **`failOnRisky` turns a green suite red.**
`WOORedactionService` calls `FleetAppId::isEnabledForUser()`, so two tests
EXECUTED a class the docblock did not declare. PHPUnit reports that as RISKY,
the suite runs with `failOnRisky`, and 2 risky tests turned **3052 passing
ones** into a run that prints `OK, but there were issues!` and exits 1. Reading
the summary line instead of the exit code hides it completely →
[[read-the-exit-code-not-the-summary-line]].

Both had been red on dossiq's `development` since #1863 routed cross-app
lookups through `FleetAppId`.
