---
name: a-rerun-does-not-pick-up-a-main-workflow-fix
description: "gh run rerun re-uses the original run's resolved reusable workflow, so a fix merged to .github@main never reaches it — only a fresh run does."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-19T09:03:16.949Z
  hub: hub_ci-stale-world
  visibility: public
---

**A RERUN RE-USES THE ORIGINAL RUN'S WORKFLOW DEFINITION.** Measured
2026-08-19.

Apps call `uses: ConductionNL/.github/.github/workflows/quality.yml@main`. The
reflex "merge the workflow fix, then `gh run rerun --failed`" **does not
work**: the rerun replays the workflow as resolved when the run was first
created, so a fix merged to `@main` in between is invisible to it.

Proof, not inference:

1. `.github#508` added `timeout-minutes: 10` to `Install Playwright` and was
   merged to `main` (verified by reading `main`'s own `quality.yml`).
2. hrmq's run was then re-run with `gh run rerun --failed`.
3. Its `Install Playwright` step ran **17.4 minutes and counting** — past a
   bound that is demonstrably live on `main`.

⚠️ **The verification itself nearly lied.** Grepping `main`'s quality.yml for
`timeout-minutes` matched the *comment* I had written explaining the fix
("cancelled at its `timeout-minutes: 45` bound") before matching the real
directive. Print every match, and read which is the declaration — the same
family as [[an-expression-of-a-pattern-matches-the-pattern]] and the fix's own
comments making a fixed repo look unfixed.

**To pick up a `@main` workflow change you need a NEW run:**

- `gh workflow run code-quality.yml --repo ConductionNL/<app> --ref <branch>` —
  a `workflow_dispatch` run, which gives a real verdict for the branch without
  a junk commit (and exercises the same path the Friday drift sweep uses); or
- a new commit on the branch, if the PR's own checks must go green.

🔑 Corollary for gate work: **"I fixed the gate and re-ran" is not a
measurement.** See also [[gates-that-lie-about-their-own-subject]], where a
rerun ALONE turned `gate-4 composer-audit` green — the opposite error, a rerun
changing a verdict it should not have.
