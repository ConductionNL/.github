---
name: hydra-full-chain-first-run-findings
description: "First complete builder→reviewer→security→applier run (2026-07-29) — the chain worked and found three bugs in itself, two of which made stages pass without checking anything"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-07-29T15:39:25.871Z
  hub: hub_platform
  visibility: public
---

2026-07-29. First time all four hydra stages ran on one change: EU AI Act
disclosure banner into `@conduction/docusaurus-preset` (design-system #37 → #38,
merged `550c32f`). Builder 211 turns / Rule 0b PASS, reviewer PASS, security PASS
(0 findings), applier exit 0.

## 🔑🔥 The chain's value was finding its own green-but-dead paths

**Gates passed having inspected NOTHING** (hydra#399, fixed `d44b5950`).
`--scope-to-diff` swallowed an unresolvable base with `2>/dev/null || … || true`,
so `CHANGED_FILES` stayed empty, every gate iterated an empty set, and the suite
reported "0 failing gates" — indistinguishable from a real run. design-system's
mainline is `main`, so the default `origin/development` didn't exist there.
Fix: try `refs/remotes/origin/HEAD`, else **exit 99**; a genuine zero-file diff is
now reported as its own distinct outcome. Verified: 29 files on the real branch,
where before it was 0.

**applier `--read-only` was broken** (hydra#400, fixed `d44b5950`). The task
insisted reasoning about the flag was not sufficient — correct. Two write paths
had no tmpfs: `/home/claude/.config` (gh host config → **fatal**, exit 1 before
the prefetch, because the preceding `mkdir` carries `|| true`) and
`.claude/session-env` (EROFS ×3, degraded but non-fatal).
🔑 **`scripts/dev-run.sh` has no `applier` stage** — that's *why* it was never
smoke-tested. No dev path existed; the container posture had to be replicated by
hand.

**Builder base image unbuildable for 2 months** — see
[[dependency-bump-no-build-exercises]].

## Operational facts worth keeping

- The builder opens its PR as a **draft**; promotion is the applier's job on a
  GO. Hand-dispatching stages skips it, so the PR must be `gh pr ready`'d before
  it can merge.
- `dev-run.sh` stages: `builder | reviewer | security` only.
- Per-repo base ref: set `HYDRA_GATE_BASE_REF=origin/main` for repos whose
  mainline isn't `development` (now auto-detected, but explicit is cheaper).
- Task 7.3 stays UNPROVEN: dispatching via `dev-run.sh` writes **no
  `hydra.json`**, so no stage records exist — and "the stage records prove it"
  is the acceptance bar, not the log line.

## Related silent-fallback found the same day

hermiq falls back to ollama when the Anthropic credential can't be resolved —
`200` with an answer from a different model, no log line, which makes the
personal-scope assertion meaningless in practice (hermiq#65, open). Truth table:
broken-cred + ollama-up = 200; broken-cred + ollama-down = correct 503.
🔑 To prove *which* provider served a turn, break the other one.
