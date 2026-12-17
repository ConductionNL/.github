---
name: apps-lock-an-old-hydra-gates-so-local-gates-disagree-with-ci
description: "Every app's composer.lock pins conduction/hydra-gates v1.18.0 (10 Sep) while CI runs the gates from .github @main, so a local gate run through vendor/ can fail what CI passes (gate 64 on NC35 preludes, 16 Oct 2026)"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-stale-world
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-16T17:41:38.066Z
  visibility: public
---

Measured 16 Oct 2026 (lane GATE64, .github #856): the hydra gates live in ConductionNL/.github under `hydra-gates/` (hydra's `scripts/run-hydra-gates.sh` only delegates there). CI takes them `@main`; each app's composer.lock pins `conduction/hydra-gates` v1.18.0 from 10 Sep. Gate 64 on v1.18.0 had no Nextcloud 35 autoload-prelude support, so local runs failed decidiq, portaliq, shillinq and doriath while CI passed them, and apps grew exclude comments to silence the local red.

**Why:** a local gate verdict is about the locked version, not the one CI runs; the two disagree whenever a gate fix lands on main without a new tag and a lock bump.

**How to apply:** when a local gate result disagrees with CI, compare `vendor/conduction/hydra-gates` version with .github main before fixing app code. Lasting fix: tag a new hydra-gates v1.x and bump the fleet's lock (open, 16 Oct). Gate fixes go in a PR on ConductionNL/.github (base main), not hydra. Related: [[diff-check-gates-skip-without-hydra-gates-home]], [[the-instrument-answers-about-something-adjacent]].
