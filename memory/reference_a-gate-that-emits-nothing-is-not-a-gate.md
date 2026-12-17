---
name: a-gate-that-emits-nothing-is-not-a-gate
description: "What the hydra-gates package's own invariants enforce on a NEW gate — and the two ways my first drafts failed them"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-16T01:13:21.658Z
  hub: evergreen-refs
  visibility: public
---

Writing gate-83 and gate-84 (2026-08-16) tripped four of the package's own
invariants. Each caught a real defect; none was cosmetic. **Run these locally
before pushing** — they are far faster than a CI round trip:

```
bash hydra-gates/tests/test-hydra-gates-bin.sh              # package invariants
bash hydra-gates/scripts/lib/test_gate_acceptance_matrix.sh # coverage ratchet
bash hydra-gates/scripts/lib/test_gate_errexit_discipline.sh
bash hydra-gates/scripts/lib/test_<your_helper>.sh
```

🔴🔥🔥 **A GATE GUARDED BY `if [ -d x ]` WITH NO `else` EMITS NOTHING WHEN `x`
IS ABSENT — AND A SILENCE IS BYTE-IDENTICAL TO A PASS.** Both my gates did
this. `--require-full-coverage` exits **98** and names them under `GATES THAT
DID NOT RUN`. The fix is a line in the APPLICABILITY DECLARATIONS block near
the summary: `[ -f package.json ] || _declare_na "<reason>" 84`. `_declare_na`
refuses to touch a gate that already reported, so it can only ever explain a
silence.

🔴🔥 **THE ACCEPTANCE RATCHET REFUSES AN UNTESTED GATE**: *"gate-N is DECLARED
by the runner but has neither a planted/clean fixture nor a reasoned row in
UNCOVERED.md. A gate can be added to the runner and never tested; this is that
moment."* Either add
`scripts/test-fixtures/gate-acceptance/<bundle>/{expect.conf,planted/,clean/}`
or a row in `UNCOVERED.md` with one of the CLOSED categories (`needs-diff`,
`needs-external`, `partial-elsewhere`, `no-fixture-yet`, `advisory-only`).
🔑 The planted arm must **NAME its subject** in the finding — a bare count is
not a finding. Keep the two arms identical apart from the planted defect, and
put an unrelated-but-plausible line in `clean/` so a checker that grades the
whole file rather than the setting turns the CLEAN arm red.

🔴 **NEVER `set -e` IN THE RUNNER.** Errexit off is the state it runs in;
restore sites say `set +e`. `test_gate_errexit_discipline.sh` greps for it.

🔴 **ShellCheck SC2015: `A && ok || no` IS NOT if-then-else** — the failure
branch also runs when the check passes and the reporter fails, so ONE assertion
can print both PASS and FAIL. Use a real `if`, or an `expect_rc` helper.

⚠️ Gate numbering is derived from the file (`_pass|_fail|_skip <n> "<name>"`),
so nothing needs updating by hand — but two branches adding a gate to the same
region WILL conflict. Rebase onto the merged one rather than resolving a
three-way conflict in a 10,500-line runner.

🔑🔥 **Prove a new gate on the real event it was written for.** gate-83 was
replayed against `openregister@83e8798a4`, the commit that broke opencatalogi
(42 errors) and decidesk — it named all five shifted methods. A gate validated
only on its own fixtures has never met the thing it exists to catch.

Related: [[stub-must-mirror-the-real-class-method-surface]],
[[dead-gates]].
