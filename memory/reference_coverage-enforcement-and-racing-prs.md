---
name: coverage-enforcement-and-racing-prs
description: Coverage gate net (gate-16/19/25/26 + ratchet) makes new code self-enforce tests; on actively-built apps direct-push to development is WIPED by the orchestration reset — use PRs.
metadata:
  node_type: memory
  type: reference
  originSessionId: f801a21e-35d1-4e61-8b19-00af087c774e
  hub: hub_quality-coverage-and-tests
  visibility: public
---

2026-06-11: closed the 5 test-coverage gaps fleet-wide (vitest all 15 / CI-live-gating+Newman-slug-preflight / a11y 0 app-level violations / env-quarantined provisioned / visual-regression 23 baselines) AND made coverage SELF-ENFORCING so new functionality can't merge untested.

**THE DURABLE ENFORCEMENT (the real answer to "how do we stay covered"):** diff-scoped hydra gates now cover every layer — **gate-16** (@spec on changed methods), **gate-19** (@e2e on changed openspec scenarios), **NEW gate-25** (a new public/routed endpoint needs a Newman or PHPUnit assertion or `@contract exclude <reason>`), **NEW gate-26** (a new `src/views|pages` .vue or manifest `type:"page"` needs a visual baseline/e2e ref or `@visual exclude <reason>`). gate-25/26 authored in hydra (`scripts/lib/check_{contract,visual}_coverage.py` + run-hydra-gates.sh wiring + skill docs), PR #35. 5 apps had NO gate runner at all (decidesk/openbuild/shillinq/nldesign/zaakafhandelapp) → wired via PRs. Plus a **coverage RATCHET** (`tests/coverage-ratchet.sh` + `.coverage-baseline.json`, fails PR if phpunit/vitest line-coverage drops) on 11/15 apps. So: features going through OpenSpec are forced to bring spec+e2e+contract+visual coverage on every PR.

**⚠️ CRITICAL ORCHESTRATION LESSON — RACING RESET:** a concurrent orchestration process (the user's, "also still building") runs `git reset --hard origin/development` + `git clean` AND force-pushes feature merges (feature/<app>-w<N>/...) to origin throughout. Effect: **any unpushed local commit is wiped, and even already-pushed direct commits get clobbered** on the actively-built apps (pipelinq/shillinq/procest/zaakafhandelapp/opencatalogi/openregister/doriath all hit it; openbuild's visual vanished from origin between two checks). **RULE: on actively-built apps, deliver via PR (branch off origin/development + open PR), NOT direct push to development** — that's how the gate-19 wirings + procest a11y (PR #69) durably stuck while direct-pushed ratchets got wiped. Recovery when wiped: commits survive in reflog + on `test/gap5-visual-regression`-style branches → `git branch -f recon origin/development && cherry-pick <reflog-sha>` then push (or PR). The user said racing is FINE (push-immediately + the work persists in branches/reflog).

**Per-layer coverage reality (this week's lesson):** backend services usually ship WITH unit tests (team writes them; harness-revival makes them gate); the weak layer is **NEW Vue UI** (procest deelzaak/case-email, shillinq 14 adapter UIs, pipelinq forms-leaf shipped without e2e/component/visual). vitest established fleet-wide (stores+calc+validation; component-mount proven on petstore via @vue/test-utils+@vitejs/plugin-vue2+jsdom). 3rd nc-vue lib a11y fix: CnIndexPage `NcLoadingIcon` had empty aria-label → added `loadingText` prop (after CnWidgetWrapper + CnDataTable fixes). GOTCHA: repeated playwright login runs trip NC brute-force → `occ security:bruteforce:reset 127.0.0.1`; agents hit the monthly spend limit repeatedly mid-run (commit-incrementally so kills lose nothing). See [[fleet-behavioral-ui-coverage-2026-06-09]] [[gate19-e2e-annotation-mechanics]].
