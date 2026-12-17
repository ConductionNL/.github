---
name: gate-16-takes-its-base-from-an-env-var-not-a-flag
description: "check_spec_coverage.py reads its base from HYDRA_GATE_BASE_REF and ignores --base, so the wrong invocation inspects nothing, prints count=0 and exits 0."
metadata:
  node_type: memory
  type: reference
  originSessionId: 365c3c40-3880-4386-af4f-3e012b91d330
  modified: 2026-09-07T11:22:31.602Z
  hub: hub_release-and-branch-protection
  visibility: public
---

CI's gate-16 said **"1 changed method missing @spec"** and named no method (the
detail goes to a `/tmp` file inside the runner). I ran the checker locally:

```
python3 check_spec_coverage.py --base origin/development
→ # count=0     exit 0
```

Clean. Twice. So I went looking for a gate-version difference, diffed the
checker against `origin/main` (identical), and checked whether `development`
had moved (it had not).

🔑 **The checker takes its base from the `HYDRA_GATE_BASE_REF` ENVIRONMENT
VARIABLE and a POSITIONAL path.** It has no `--base` flag, and it does not
reject one — the unknown argument is simply ignored, the diff comes out empty,
and it reports a clean `# count=0` having inspected **nothing**.

```bash
# WRONG — passes, checks nothing
python3 .../check_spec_coverage.py --base origin/development

# RIGHT — what run-hydra-gates.sh actually does
HYDRA_GATE_BASE_REF=origin/development python3 .../check_spec_coverage.py .
```

Invoked correctly it reproduced CI exactly, first try:
`lib/Service/Flow/Nodes/FilterNode.php::validateConfig — missing @spec`.

🔴 **`# count=0` from a delta gate means "nothing was inspected" just as often
as "nothing was wrong".** The runner knows this — it treats a missing `# count=`
marker as a WIRING failure and an empty scope as NOT APPLICABLE, deliberately,
"because an empty scope must never be reported as a pass". My local run
produced the empty scope and I read it as the pass.

Related: [[the-five-delta-gates-report-not-applicable-without-a-base]] is the
same failure from the other side — there the count was the tell, here the count
was zero and I believed it. In both cases **the number of things inspected is
the thing to check first**, before the verdict.

The gate scripts live in `ConductionNL/.github` at `hydra-gates/scripts/`; the
per-gate checkers are under `hydra-gates/scripts/lib/`. Read
`run-hydra-gates.sh`'s invocation of a gate before running it by hand — see
[[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]].
