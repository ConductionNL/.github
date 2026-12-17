---
name: three-ratchets-are-registered-and-never-run-because-their-base-is-scope-gated
description: "hydra gates 52, 68 and 69 pass their delta base to the checker only under --scope-to-diff, which no workflow ever sets, so ADR-100's custom-page ratchet has printed PASS while counting nothing since 2026-08-21"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-scope-and-baselines
  visibility: public
---

🔴🔥**A RATCHET CAN BE REGISTERED, GREEN, AND COUNTING NOTHING.** Gates **52, 68
and 69** hand their base to their checker only inside:

```sh
if [ "${SCOPE_TO_DIFF}" = "1" ]; then ...
```

`--scope-to-diff` appears in **no workflow file**, and full scope has been the
default since ADR-020 was superseded. So the base is always empty and the
ratchet half is silently skipped.

## The proof, from a real run

dossiq #1985 added `FeaturesRoadmap` and took custom pages **11 → 12**:

```
[hydra-gates] Delta base: origin/development ($HYDRA_GATE_BASE_REF) = fa09f5837
[hydra-gates] SCOPE-MODE: full
[gate-69] page-type-discipline: PASS
```

🔑 **The base was resolved and printed on the line above.** The gate's own wiring
threw it away. dossiq's custom-page count rose 11 → 12 **twice** since gate-69
landed on 2026-08-21 (#1677, #1985) and neither run said anything.

⚠️ Gate-52 at least prints a line admitting its ratchet did not compute. **68 and
69 print a bare `PASS`**, which is indistinguishable from a real one.

## 🔑 The arm every ratchet needs

**With no base, a ratchet must NAME the half that did not run, never print
PASS.** Gate-114 (`header-action-budget`) is wired the correct way — base off
the delta channel unconditionally, like gates 16/29/47/48/61 — and carries that
arm, mutation-proved.

⚠️ **Do not just reconnect 52/68/69.** All three are BLOCKING, so fixing the
wiring turns three dormant blocking ratchets on across 21 repos the same minute,
against however much debt they were supposed to prevent → a new gate ships
`_warn` first, see [[a-new-gate-ships-as-a-warning-first]]. Filed as
ConductionNL/.github#725.

🔑 Registration is not execution. `check_gate_numbers_unique.sh` and the declared
inventory read only `_(pass|fail|skip)` call sites, so a `_warn`-ONLY gate is
invisible to both: register via `_pass`/`_skip` as well.
