---
name: reproduce-the-coverage-ratchet-locally
description: "the CI coverage guard's \"coverage dropped by N%\" can be reproduced exactly on this machine with pcov in a throwaway php container, turning a guess about which lines to test into a measurement"
metadata:
  node_type: memory
  type: reference
  originSessionId: 347b8ce1-1304-41d8-b815-ced0c4a86f62
  modified: 2026-08-27T16:29:42.819Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

**2026-08-27.** Two PRs (learniq #657, shillinq #1283) failed the PHPUnit cell
**not on a test** but on the coverage guard:

```
FAIL: coverage of the code this change KEEPS or ADDS dropped by 7.32%.
      base 80/87 -> head 336/397 statements
```

Tests were green in the same log (`OK (4980 tests)`), so reading the tail and
seeing "Tests: … OK" says nothing about whether the job passed.

## Reproduce it exactly

This machine has **no coverage driver and no sudo**, but docker works:

```bash
docker run --rm -v "$PWD":/app -w /app php:8.3-cli sh -c '
  pecl install pcov >/dev/null 2>&1 && docker-php-ext-enable pcov
  php -d pcov.enabled=1 -d pcov.directory=/app/lib \
    ./vendor/bin/phpunit -c phpunit.xml --coverage-clover=/app/cov.xml tests/Unit'
```

Then scope the clover to the guard's own file list and map uncovered lines to
methods:

```bash
git diff --name-only origin/development...HEAD -- '*.php' | grep '^lib/'
```

Both times this returned **the identical figure CI reported** — 336/397 and
330/383. That is the point: it is CI's verdict computed locally, not a proxy,
so a fix can be verified before pushing instead of after a queue wait.

⚠️ `php:8.3-cli` lacks the **zip** extension, so zip/XML suites error there.
Check *which* tests failed before trusting the clover — if they are unrelated
to your files the coverage numbers still hold.

## What to actually cover

The guard's message is honest about the cause: *"This change adds N statements
to those files. Adding code without tests drops coverage."* Moving logic out of
a listener into a job counts every moved statement as new.

Cover the branches that carry a **contract**, not the cheapest lines:
per-entry `catch` blocks (a throw out of a chunk loop silently drops every
later entry), guard `continue`s, and pure predicates — those take data
providers and move the number a lot.

🔑 **A branch you cannot reach is a finding, not a test to write.** I wrote a
test for `is_array($x) === false` and deleted it: `ObjectEntity::getObject():
array` is return-typed and coerces null to `[]`, so it is dead defensive code.
A test that cannot fail is worse than the gap.

## Related trap

`composer check:strict` composites six tools and **exceeds composer's 300s
process timeout**, which is reported as a failure. All six passed individually.
Run it as `COMPOSER_PROCESS_TIMEOUT=0 composer check:strict`.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[a-verification-step-that-only-warns-is-not-a-check]],
[[my-own-gate-tripped-the-suite-that-catches-gates]].

## Confirmed again 2026-08-28 (dossiq), with the recipe that worked

```bash
docker run --rm -v "$PWD":/app -w /app php:8.3-cli bash -c '
  pecl install pcov >/dev/null 2>&1 && docker-php-ext-enable pcov >/dev/null 2>&1
  php -d pcov.enabled=1 -d pcov.directory=lib vendor/bin/phpunit \
    <the scoped test dirs> --coverage-clover /app/cov.xml'
```

Then read the clover directly, counting only `type="stmt"` lines in the files the ratchet scoped to (`git diff --name-only $(git merge-base origin/development HEAD) HEAD -- '*.php'`).

🔑 **THE DENOMINATOR IS THE PROOF THE LOCAL RUN MEASURES THE SAME THING.** CI said `head 225/259`; locally I got `238/259` after adding tests. **259 matched exactly**, which is what makes the local number worth acting on — a different denominator means you scoped to different files and the percentage is meaningless.

🔑 **Read the UNCOVERED LINE NUMBERS, don't guess which tests to add.** The clover names them; mapping each back to a branch turned "write more tests" into five specific behaviours (an entity return, an id-less row, a scalar, a per-case-type failure, a null ObjectService) — all real, all previously unexercised.

⚠️ The container writes `cov.xml` as **root**. Delete it before committing or it shows up as an untracked file you cannot remove without sudo.
