---
name: gate-19-count-returned-as-exit-status
description: gate-19 returned its finding count as a process exit status — a byte — so 266 findings reported as 10 and 256 would have reported PASS
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-07T12:21:10.936Z
  hub: hub_gates-detection-logic
  visibility: public
---

2026-08-07. `check_e2e_coverage.py`'s `run_gate()` ended with `return count`, and
`run-hydra-gates.sh` reported `$?`.

**An exit status is one byte.**

| findings | exits as | gate said |
|---|---|---|
| 266 | 10 | "10 scenario(s) missing @e2e" |
| **256** | **0** | **PASS** |

openconnector's real gate-19 number was **266**. Every run for months had
reported 21, then 11, then 10 — and each time I treated the small number as the
work remaining. The helper was printing `266 scenario(s) without a running e2e
test` on the very same run whose summary said 10.

🔑🔥 **When a tool reports a count, check whether the count travelled through a
channel that can hold it.** An exit status holds 0–255. So does a shell `$?`,
and so does anything that ends up in `exit`/`return` in C, PHP, Python or bash.
Any multiple of 256 becomes a silent PASS.

🔑 The tell was free and I nearly walked past it: the helper's own stdout
disagreed with the gate's summary line on the same run. **Two numbers for one
measurement means one of them came through a lossy channel.**

✅ .github#209 — helper clamps to 255 and never wraps to zero while findings
exist; the bash gate reports the number the helper PRINTED, falling back to the
status only when the summary line is absent. Test asserts 256 findings exit
non-zero AND still say 256; the control asserts a clean spec still exits 0.

Related: [[dead-gates]], [[fleet-cicd-truthfulness-programme]].
