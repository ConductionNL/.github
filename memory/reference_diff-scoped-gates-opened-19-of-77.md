---
name: diff-scoped-gates-opened-19-of-77
description: My local `--scope-to-diff` gate run passed 19 gates; CI forces a full-repo run of 77 and failed. Same tree, different verdict.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

`run-hydra-gates.sh --scope-to-diff --base origin/development` on a dossiq branch:

```
COVERAGE: 19 of 86 declared gates reported a result — ALL 19 APPLICABLE GATES GREEN
```

CI on the same commit:

```
COVERAGE: 77 of 86 declared gates reported a result
[gate-53] effective-manifest-crossref: FAIL
```

Both statements are true. Diff scoping (ADR-020) restricts every gate to changed
files, so a gate whose subject matter is the ASSEMBLED manifest — cross-references,
menu removals, route reachability — has nothing in scope and never runs. CI forces
the full run.

🔑 **Before pushing, run it the way CI does:**

```bash
HYDRA_GATE_BASE_REF=origin/development bash .../run-hydra-gates.sh .   # no --scope-to-diff
```

⚠️ **Some gates need a delta base even in full-repo mode.** gate-53's
orphan-promotion half asks whether THIS CHANGE removed the last reference to
something; without a base it prints its findings as advisory WARNs and passes.
With `HYDRA_GATE_BASE_REF` set they become errors. A run with no base is not the
same gate.

⚠️ **`--scope-to-diff` with an unresolvable base exits 99 rather than passing** —
the runner refuses, saying an empty changed-file set "would let every gate pass
without inspecting anything". Trust that refusal; do not paper over it.

Related: [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
