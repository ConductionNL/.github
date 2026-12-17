---
name: hydra-gate-runner-aborted-on-unset-pr-body
description: "hydra's run-hydra-gates.sh had TWO silent defects — 9 gates reported PASS WITHOUT RUNNING (cwd-dependent helper lookup), and unset HYDRA_GATE_PR_BODY aborted it so gates 49-57 never ran. Any pre-2026-07-17 gate run is near-worthless as evidence."
metadata:
  node_type: memory
  type: reference
  originSessionId: f584e432-3024-4494-9693-cc738874b5f4
  hub: or-gotchas
  visibility: public
---

**Verified + fixed 2026-07-17 — hydra PR #116** (`wip/gate-runner-unbound-pr-body`).

## Defect 1 — nine gates reported PASS WITHOUT RUNNING (fail-open)

🔥🔥 Every helper lookup re-derived its path from `${BASH_SOURCE[0]}` **at point of use — AFTER the `cd` into the app at :56**. The documented `cd hydra && bash scripts/run-hydra-gates.sh <app>` gives a RELATIVE BASH_SOURCE ⇒ post-`cd` it resolved against the **APP** dir ⇒ helper not found:

```
[gate-6] WARN: check_orphan_auth.py not found at /lib — gate-6 skipped
[gate-6] orphan-auth: PASS
```

Literal **`/lib`** = the tell (cd failed → empty string). **WARN→stderr, PASS→stdout**, so anything reading verdicts saw a clean pass. Affected: **6 (orphan-auth), 7 (no-admin-idor), 9 (semantic-auth), 15, 16, 19, 25, 26, 27**.
- gate-17 = **mirror image**: false `FAIL — 0 pass-through method(s)` on a count of zero.
- `_filter_preexisting` (:176) same bug ⇒ silently no-op'd under `--scope-to-diff`.
- ⇒ **the verdict depended on how you invoked the runner** (larpingapp: relative "8 failed", absolute "7").

🔑 `SCRIPT_DIR` (:42, **pre-`cd`, absolute**) was correct and sitting unused. Fix = one canonical `HYDRA_LIB_DIR` from `${SCRIPT_DIR}` + `_helper_missing()` that **aborts (99) instead of WARN-then-PASS**.
🔑 gate-53 (newer) already stated the rule — *"unresolvable Ajv FAILs the gate — never a silent pass"* — and used `${SCRIPT_DIR}/lib`, so was never affected. The `:557` comment proves the class **had already bitten once**: the flat-container layout got a probe added, leaving the relative-path bug untouched. **Symptom fixed, resolution not.**

## Defect 2 — abort on unset HYDRA_GATE_PR_BODY

`set -u` is active (`scripts/run-hydra-gates.sh:33`). Three gates deref `${HYDRA_GATE_PR_BODY}` **bare** for their opt-out check:
- `:2643` schema-change-has-tests · `:2684` csrf-cochange · `:2803` controller-exception-translation

The var is **never assigned in the script and not exported by any workflow** — the ONLY external lacking a default (`APP_DIR`/`BASE_REF`/`CHANGED_FILES`/`SCOPE_TO_DIFF` are all initialised at `:42-64`). ⇒ `unbound variable` ⇒ runner dies.

🔥 **Self-concealing three ways:**
1. The derefs sit inside `if [ -s "${_log}" ]` — reached **only when a gate has findings**. Clean app = all 57 gates pass. Dirty app = dies at gate 48. **The suite worked right up until it had something to report.**
2. Abort **exits 1** — indistinguishable from an ordinary gate failure. "gates failed" was true; that 49-57 never ran was invisible.
3. The `[hydra-gates] N gate(s) failed` summary prints after the last gate, so it never appeared — absence reads as ordinary truncation.

Measured (larpingapp): stock → last gate **48**, exit 1. Patched → gate **57**, `7 gate(s) failed`, exit 7.

🔥 **Nine gates never ran, incl. gate-56 (register-handler-resolution) + gate-57 (orphaned-write-capability)** — the two built to catch [[orphaned-capability-defect-class]]. **The enforcement layer had the defect class it existed to detect.**

⚠️ **Consequence (BOTH defects): a pre-2026-07-17 gate run is near-worthless as evidence** — gates 49-57 never ran at all, AND gates 6/7/9/15/16/19/25/26/27 reported PASS without running under the documented relative invocation. Between them that is the auth/IDOR gates AND the orphaned-write gates. **Never cite an old "gates green".** Re-run anything load-bearing.

🔥 **The meta-lesson: the gates built to catch [[orphaned-capability-defect-class]] were themselves orphaned, in exactly the circumstance they existed for.** A verification layer needs its own verification — "the checker ran" is a claim, not a given. Ask what a PASS actually proves.

**Testing lesson:** the first regression test I wrote **passed against the stock runner** — its fixture had findings, but not in a deref-site gate, so it never reached the bug. A fixture must trip **gate-49 specifically**. Always prove a regression test FAILS against the unfixed code; a test that cannot fail proves nothing. (Same family as `check:strict` theatre — a private note.)

Related: [[orphaned-capability-defect-class]] · [[fleet-mcp-adoption-lessons]]
