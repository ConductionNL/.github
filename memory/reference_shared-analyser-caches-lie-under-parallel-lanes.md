---
name: shared-analyser-caches-lie-under-parallel-lanes
description: "2026-09-14: six concurrent composer check:strict runs on one host poisoned each other through /tmp/phpstan (result cache) and ~/.pdepend (phpmd AST cache): 1000+ phantom phpstan errors in untouched files, phpmd reporting a pre-refactor complexity for three runs; cold-cache phpmd on openregister shows 1,110 unbaselined findings"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

Nine build lanes ran `COMPOSER_PROCESS_TIMEOUT=0 composer check:strict` in their own clones on 2026-09-14, six at once. The openregister `timeline-entry-visibility` lane then saw two confident wrong readings, each costing about twenty minutes:

- **`/tmp/phpstan` result cache.** Whole-tree phpstan reported over 1,000 errors ("extends unknown class `OCP\AppFramework\Db\Entity`") in files the branch never touched. A worktree control at `origin/development` with the same vendor was green; `vendor/bin/phpstan clear-result-cache` made the branch green too.
- **`~/.pdepend` AST cache.** After a refactor that split a method, phpmd kept reporting the pre-refactor cyclomatic complexity for three more runs, while the same commit in a fresh path was clean.

🔑 **The caches are keyed by path and shared by every clone on the host.** Two lanes in two clones of the same repo read and write the same cache entries. The diff check (per-file, per-line) stayed correct throughout; the whole-tree analysers did not. Same family as [[two-agents-in-one-checkout-corrupt-each-others-runs]] and [[the-session-scratchpad-is-shared-by-every-subagent]]: shared mutable state between lanes.

🔑 **Cold-cache phpmd is a different number.** With `~/.pdepend` cleared, openregister's `composer phpmd` reports **1,110 `UnusedPrivateField` findings on promoted constructor properties**, none in `phpmd.baseline.xml`. The repo's phpmd gate is green by warm-cache accident. Same shape as [[a-debt-ratchet-must-fail-when-the-number-goes-down]] (zero findings because nothing looked).

How to run parallel lanes: set `PHPSTAN_TMP`/`--memory-limit` aside; give each lane its own `tmpDir` (`phpstan.neon` `tmpDir:` or `--tmp-dir`) and `PDEPEND_CACHE`/`--cache` under its clone; or serialise `check:strict` across lanes; and keep a control (a fresh worktree at `origin/development`) when a whole-tree number surprises you. `~/.pdepend` has bitten before: it was 14 GB of poisoned cache on 2026-09-12.

## The pdepend cache also lies WITHIN ONE LANE, across sequential runs (2026-09-20)

The known trap is parallel clones sharing `~/.pdepend`. This is narrower and nastier:
**one lane, one clone, no concurrency** — and a whole-tree `composer phpmd` reported
findings describing the file as it was BEFORE the refactor:

```
ViewsController has 1003 lines of code     (file on disk: 947)
TypeMapperHandler has 1030 lines of code   (file on disk: 812)
```

Per-file phpmd runs on those same files, at the same moment, reported clean. Deleting
the lane's own `.pdepend` (1.4 GB) and re-running gave **0 findings, exit 0**.

🔑 **CI never sees this** because CI is always cold. It only bites the local "before
push" run, which is exactly the run you are trusting when you decide to merge — so it
produces phantom work, or hides real work, at the worst moment.

Rules: **delete the pdepend cache before any final phpmd**, and never run two phpmd legs
concurrently inside one lane. A per-lane `HOME` isolates you from other lanes but NOT
from your own earlier run.

Same session, same shape, different tool: **phpstan's result cache repeated two fixed
errors until `phpstan clear-result-cache`**, and it lives under `TMPDIR`, so a per-lane
TMPDIR does not save you from yourself either.

And the control that settles it, used twice tonight: run the same binary over the same
tree with a deliberately noisy ruleset (`CyclomaticComplexity reportLevel=1`) and check
it prints thousands of findings and exits 2. An empty log looks exactly like a run that
never happened.
