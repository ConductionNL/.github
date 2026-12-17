---
name: composer-check-strict-exits-0-when-its-300s-timeout-cuts-it-short
description: 2026-09-01 — on dossiq, `composer run check:strict` as ONE script hits composer's 300s process timeout and exits 0 with later stages never run; run each stage individually
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

# `composer run check:strict` exits 0 when composer's 300s timeout cuts it short

**Observed 2026-09-01 (dossiq, case-flow-human-steps completion):** the combined
`check:strict` script chains phpcs, phpmd, psalm, phpstan, phpunit. Composer kills a
script at its default `process-timeout` (300s) and the chain **exited 0 while
incomplete**: the stages after the cut never ran, and nothing said so.

**Why it lies:** the timeout kills the child; the wrapper's exit code is not the
child's failure. A green exit here is evidence only that the FIRST stages passed.

**How to apply:**
- Run each stage as its own command (`composer run phpcs`, `phpmd`, `psalm`,
  `phpstan`, `phpunit`) and read each exit code. Or raise `config.process-timeout`
  in composer.json / `COMPOSER_PROCESS_TIMEOUT=0` for the run.
- Treat a suspiciously fast green `check:strict` on a big app as this, not as luck.
- Same family as [[would-the-instrument-say-the-same-thing-if-it-were-broken]] and
  [[a-linter-with-no-config-lints-nothing-and-looks-like-a-lint-failure]].
