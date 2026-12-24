---
name: overriding-home-for-cache-isolation-breaks-the-composer-wrapper
description: Setting HOME to a lane dir to isolate ~/.pdepend breaks every nested `composer` call (the wrapper runs $HOME/.local/share/composer.phar), so check:strict "fails" without running any check
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

2026-10-02, fleet-appdir lane. To keep phpmd's `~/.pdepend` cache per lane I ran `HOME=<lane-dir> composer check:strict`. `~/.local/bin/composer` is a wrapper that execs `/usr/bin/php8.3 "$HOME/.local/share/composer.phar"`, and `check:strict` calls `composer <sub>` for every sub-check. Every sub-check died with "Could not open input file: <lane-dir>/.local/share/composer.phar", and the run reported SOME CHECKS FAILED with no check having run. Twice, in two apps, before I read the per-section output.

**How to apply:**
- Isolate caches with a PATH shim, not HOME alone: a `bin/composer` that execs the phar by absolute path, put first on PATH, plus `HOME=<lane-dir>` for pdepend and `TMPDIR` for phpstan.
- Read the per-section lines (`awk '/^=== /{sec=$2} /returned with error code/{print sec}'`) before trusting a check:strict verdict; the summary line cannot tell "ran and failed" from "never ran".
- A phpmd finding that disagrees with a direct run: rerun with an EMPTY HOME. A lane cache still reported a complexity of 10 after the method was split.

Related: [[shared-analyser-caches-lie-under-parallel-lanes]], [[hub_ci-lies]].
