---
name: diagnostics-that-run-only-on-the-failing-arm
description: A failure-only log dump made a benign warning look causal (0 vs 50); and comparing the last-green run to a much later red run invents a regression that never happened
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-16T00:14:49.789Z
  hub: hub_ci-probe-design
  visibility: public
---

Measured 2026-08-16 hunting openconnector's E2E regression. Three wrong root
causes in a row, each killed by evidence. Recorded because the *method* of
killing them is the reusable part.

## 🔴🔥🔥🔥 AN INSTRUMENT THAT ONLY RUNS ON THE FAILING ARM MAKES ITS OUTPUT LOOK CAUSAL

I reported `Could not find resource openregister/js/…-integration-global.js` as
the discriminator: **0** occurrences in the green run, **50** in the red one. I
called it a "decisive control". It was **invalid**.

Those lines come from `tail -50 server/data/nextcloud.log`, which the workflow
runs **only as failure diagnostics**. The green run contains **no log dump at
all** (`grep -c nextcloud.log` → 0 vs 51). The warning was almost certainly
present on both sides; only one side printed it.

🔑 **Before comparing counts between a passing and a failing run, check that the
step that PRODUCES those lines ran on both.** Corroboration I initially waved
away was the real tell: doriath and openbuild log the same message 49 and 38
times **while passing**.

## 🔴🔥🔥🔥 COMPARING LAST-GREEN TO A MUCH-LATER RED INVENTS A REGRESSION

I compared `5c420d15` (164 passed) with a run **15 hours and many commits**
later (36 failed) and reasoned about "the window between them". Pulling the E2E
result from **every** run in between showed a completely different shape:

| commit | E2E |
|---|---|
| `5c420d15` 05:50 | 164 passed |
| `eddf04ca` 08:00 | **1 failed** ← the actual regression |
| `f82ecd13` 18:13 (nc-vue ^2.3.0) | still 1 failed |
| `b7223f99` 20:52 | 5 failed |
| `74198647` 21:22 | 36 failed |

**Three independent regressions**, not one. The real first break was a
self-describing guard: "manifest pages that NO test navigates to — add them to
MANIFEST_PAGES". 🔑 **Walk EVERY run between green and red and record the
per-run count** — the first delta is the one whose diff is small enough to read.

⚠️ The nc-vue `^2.3.0` bump was the obvious suspect and was **innocent** — it
landed ten hours after the suite went red.

## 🔑 Two hypotheses, both plausible, both killed by reading the log

- *"the new page references an unprovisioned schema, so the renderer throws"* —
  killed: `ci-seed.sh` prints **42 fragments/54 schemas/70 present** (green) vs
  **43/55/71** (red), `import HTTP 200`, "schemas OK" on both.
- *"openregister was not enabled in the earlier run"* — killed: both logs print
  `openregister 0.2.17-unstable.38 enabled`.

## ⚠️ A textual diff dominated by REINDENTATION hides the semantic change

`src/manifest.json` showed 2755 insertions / 2639 deletions and was ~entirely a
4-space → 2-space reindent. Parsed and key-sorted, the only change was **one
added page + one menu entry**. Read structured files with a parser, not `diff`.

## 🔑 "PHPUnit FAILED" with no failing test = the coverage ratchet

Two of the fleet's PHPUnit reds (zaakafhandelapp, openconnector) have **no
failing test** in the log. The failing STEP is `Measure merge-base coverage` —
"refusing to report a ratchet that did not run". ⚠️ Appeared right after a wave
of squash merges, which rewrite history and can put the merge base out of reach
at the workflow's fetch depth. Check the failing **step name** before hunting a
test that does not exist.

See [[cancelled-is-not-failed-and-red-bases]].

- openregister, about 11 Sep 2026: the PHPUnit job runs the suite twice under coverage (head, then the merge-base measurement) inside one 45-minute cap. Once a single run exceeds about 22 minutes, the job cannot pass, and a re-run fails the same way. The step went from 3 to 41 minutes in a day with no relevant commits. The head run passed (19,506 tests); the killed run was unmodified baseline code.
