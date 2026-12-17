---
name: the-five-delta-gates-report-not-applicable-without-a-base
description: "Gates 16, 29, 47, 48 and 61 need `--base`; run locally without one they report NOT APPLICABLE, so a local \"all gates green\" can be five gates short of CI's."
metadata:
  node_type: memory
  type: reference
  originSessionId: cca4decf-4691-4f3d-b405-8aa0e0c27b06
  modified: 2026-09-06T10:02:35.728Z
  hub: hub_gates-scope-and-baselines
  visibility: public
---

`run-hydra-gates.sh` starts with `BASE_REF=""` **deliberately** (the old
`origin/development` default was removed). Five gates are DELTA gates and judge what a
change TOUCHES: **16 spec-coverage, 29 gitignore-then-commit, 47 security-change-has-tests,
48 csrf-cochange, 61 listener-work-placement.**

With no base there is no changed-file set, so each reports

```
NOT APPLICABLE — no delta base was resolved ... saying so is not the same as passing.
```

and the run exits 0.

**Measured on hermiq PR #772, 2026-09-06:**

```
local, no base:   ALL 76 APPLICABLE GATES GREEN   (76 of 90)
CI (has a PR base):  gate-16 FAIL, 17 methods missing @spec   (81 of 90)
```

**🔑 THE COUNT IS THE TELL.** 76 applicable vs 81 applicable means five gates ran there
and not here. This is the same instrument as
[[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]]: compare the COVERAGE numbers,
never just the green verdict.

**Reproduce CI exactly:**

```bash
bash <gates>/scripts/run-hydra-gates.sh --base origin/development
```

(or `HYDRA_GATE_BASE_REF=origin/development`). It reproduced the failure first time.

⚠️ Also run the gates from a checkout matching CI's, extracted with
`git archive origin/main hydra-gates | tar -x -C /tmp/...`. A local checkout 43 commits
behind invented two manifest failures on a setup step **byte-identical to development's**,
because the newer schema knows properties the older one does not.

⚠️ `@spec` on a Vue view means **every** method, computed, watcher AND the `created`
hook. Watchers and lifecycle hooks routinely carry no docblock at all and are the ones
left behind.
