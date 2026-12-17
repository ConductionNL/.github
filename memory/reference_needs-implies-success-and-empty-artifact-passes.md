---
name: needs-implies-success-and-empty-artifact-passes
description: "Two ways wiring a producer to a consumer creates a dead gate: GitHub Actions `needs:` implies success() so the dependent job VANISHES when the producer skips; and a validator that returns PASS on an empty `{}` artifact converts a loud SKIP into a silent false pass."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-04T09:33:36.186Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

2026-08-04, wiring `@axe-core/playwright` into the shared `quality.yml` so
hydra-gates **gate-33** could finally run (`ConductionNL/.github#148`). Handing a
report from a producer job to a consumer job created **two** dead-gate mechanisms,
both of which had to be defused before the wiring was safe.

## 1. `needs:` silently implies `success()`

Adding `needs: [playwright]` to the `hydra-gates` job so it could download the
artifact would have **deleted the entire gates job** for every repo that has the
gates ON but Playwright OFF. A skipped dependency is not a success, so the
dependent job never runs — and a job that never runs reports **nothing at all**.
The check list simply loses an entry; no red, no skip, no trace.

**Fix:** `if: inputs.enable-hydra-gates && !cancelled()`.

🔑 **Any `needs:` edge added purely to move an ARTIFACT also adds a
CONTROL-FLOW gate you did not intend.** Ask, for every new `needs:`: what happens
to this job when the needed job is *skipped* rather than failed?

## 2. A validator that PASSes on an empty artifact

**gate-33 reports `PASS` on a report file containing exactly `{}`.** It parses
`violations`, finds none, and concludes clean. So a producer step that crashed
after `touch`ing its output would have converted today's **loud `_skip`** ("axe
never ran, accessibility is UNVERIFIED") into a **silent green** — strictly worse
than not wiring it at all.

**Fix, both ends:** the producer writes nothing it has not earned (every guard —
self-test defeated, route 404, zero routes, unreachable host — refuses and leaves
**no file**; a stale report is deleted up front), and the consumer re-validates
the downloaded file against the producer's provenance and **deletes** it if it
does not hold up, restoring the loud skip rather than inventing a verdict.

🔑 **A permanent positive control beats a one-time one.** Every CI run now points
axe at a deliberate `button-name` violation FIRST and abandons the run if axe
fails to report it — so the instrument is re-proved able to fail on every
execution, not just the day it was written. Same disease as
[[phpmd-baseline-autodiscovered-self-comparing-test]], but immunised
permanently instead of once.

⚠️ **Verify the copy extracted back OUT of the YAML**, not the draft script you
pasted in. Quoting, `${{ }}` interpolation and shell escaping all change it.

⚠️ **A vanilla Nextcloud 34 with no app installed already carries 3
serious/critical axe violations** (`label`, `aria-input-field-name`,
`aria-prohibited-attr`) on `/apps/files/` and `/settings/user`. An app renders
inside that shell, so the first `enable-axe: true` in any repo will likely be red
and **some of that red is core's, not the app's**. Budget for triage, and do not
read the first red as an app regression.

**How to apply:** when connecting a producer job to a consumer gate, test three
states, not one — producer *passed*, producer *failed*, producer *skipped* — and
confirm the consumer distinguishes "no input" from "clean input". If it cannot,
fix the consumer before shipping the producer.

Related: [[dead-gates]], [[spec-wording-a-noop-satisfies]],
[[reference_green-but-dead-check-strict]].
