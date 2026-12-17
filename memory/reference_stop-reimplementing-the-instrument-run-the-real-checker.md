---
name: stop-reimplementing-the-instrument-run-the-real-checker
description: "three consecutive wrong counts of dangling spec anchors (420, 2955, zero) all came from hand-rolled resolvers; every correct number came from running the repo's own checker"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-probe-design
  visibility: public
---

🔴🔥**EVERY WRONG NUMBER CAME FROM A REIMPLEMENTATION OF THE CHECKER. EVERY
RIGHT ONE CAME FROM RUNNING IT.** dossiq spec anchors, 2026-09-09, one agent,
three published figures, all wrong:

| claim | how it was measured | why it was wrong |
|---|---|---|
| ~420 dangling | `os.path.exists()` on the literal path | the gate resolves by CAPABILITY across 3 homes, not by path |
| 2,955 dangling | same, re-run wider | same error, bigger sample |
| **zero** unresolved | a hand-rolled resolver imitating the gate | missed the flat `openspec/specs/<cap>.md` spelling, and **never checked fragments at all** |

**Run properly with `check_spec_anchors.py`: dossiq has 28 unresolved `@e2e`
anchors**, every one `anchor not found` — the file resolves, the heading was
never written.

🔑 **The technique when the real checker does not cover your case:** rewrite the
tags into the form it DOES read, in a probe file **outside** the repo, and run
the real helper with cwd set to the app. Exact, and it touches nobody's checkout.

## What nothing was checking

Gate 46's pattern is `@spec\s+(openspec/...)`, so **`@e2e` anchors are checked by
nothing.** Fleet-wide: **1,964 `@e2e` anchors, 194 dangling** (procest 46, zaakafhandelapp 43,
pipelinq 36, decidesk 29, scholiq 12, openregister 10) against **55,720 `@spec`
anchors with 1 dangling**. The gate works; it does not look at a fifth of the
corpus. It also enumerates only `lib src tests`, so `appinfo/` and `scripts/` are
never opened (52 anchors; 8 of openregister's 9 in `routes.php` dangle).
Filed as ConductionNL/.github#726 and #727.

⚠️ **The worked example is self-inflicted.** The same agent's archive PR
renumbered two scenario ids and left two citations naming the old ones. The
tests kept running and kept reporting green while citing scenarios that no
longer existed, **across 49 passing checks, twice**.

🔑 A citation that resolves is worth less than one that does not, if it resolves
to the WRONG thing: it reads as verified coverage and passes the gate →
[[a-guard-test-must-be-mutation-checked]].
