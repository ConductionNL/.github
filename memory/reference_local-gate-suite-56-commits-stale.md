---
name: local-gate-suite-56-commits-stale
description: "Reproducing CI's hydra-gates locally needs the suite from .github@main; a stale local checkout is a DIFFERENT instrument and its counts silently disagree"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T10:08:19.689Z
  hub: hub_ci-stale-world
  visibility: public
---

CI runs hydra-gates from **`.github@main`**, not from `vendor/` and not from
whatever `apps-extra/.github` happens to be checked out at. Mine was **56
commits behind** and sat on a branch `main-final`.

🔴🔥🔥🔥 **A STALE GATE SUITE IS A DIFFERENT INSTRUMENT, AND IT AGREES WITH CI
JUST ENOUGH TO BE BELIEVED.** The failing-JOB list matched exactly
(`Hydra Gates`, `Quality Report`), so I concluded my local run reproduced CI.
The per-gate detail did not match at all:

| | stale local | CI (`@main`) |
| --- | --- | --- |
| gate-7 | 3 findings, different files | 1 finding |
| gate-26 | NOT APPLICABLE | FAIL |
| gate-82 | did not exist | FAIL — a real unthrottled endpoint |

`check_no_admin_idor.py` and `check_visual_coverage.py` both differed between
the versions. **gate-82 was absent entirely from the old suite** — a whole
class of finding invisible, reporting nothing, which reads as clean.

## Run the suite CI runs, without touching the checkout's branch

```sh
cd apps-extra/.github && git fetch origin main
git archive origin/main hydra-gates | tar -x -C "$SCRATCH"
HYDRA_GATE_BASE_REF=<pr base sha> bash "$SCRATCH/hydra-gates/scripts/run-hydra-gates.sh"
```

⚠️ The env var is **`HYDRA_GATE_BASE_REF`** (singular GATE). `HYDRA_GATES_BASE`
is silently ignored and the run computes **NO diff** — every delta-scoped gate
then prints NOT APPLICABLE, which reads as a pass. The log says so if read:
"this run computed NO diff (no delta base)".

## Deciding what a gate finding means

🔑 **Run the same checker against the PR's BASE TREE before treating a finding
as yours.** `git archive <base-sha> | tar -x` into a scratch dir, run the
checker, compare. gate-7's `oidcStart` finding reported at the identical file
and line on `development` — pre-existing, not a regression, and that changes
the decision from "fix before merge" to "record and move".

## Two gate-reading rules this confirmed

- 🔑 **A MENTION IS NOT COVERAGE.** gate-19 wants `@e2e <spec>::<slug>` in the
  TEST file pointing at the spec — I had written it in the spec pointing at
  the test, which counts for nothing. gate-26 reads **executable text only**:
  `FeaturesRoadmap` named in a file's comments cleared nothing.
- ⚠️ **A docblock separated from its declaration by a PHP attribute does not
  bind** (gate-49 says so in its own source), so `@throws` above
  `#[PublicPage]` is inert — use a real try/catch. Same shape as the phpcs
  `//`-between-docblock-and-signature trap.

See [[verification-instruments-that-truncate]] and
[[always-fix-preexisting]].
