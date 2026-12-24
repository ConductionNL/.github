---
name: actions-queue-stalls-with-zero-in-progress
description: GitHub Actions can queue every run with ZERO in progress for an hour while the status page says "operational" — count in_progress, not your own runs
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

# "Queued" with zero runs in progress is an infra stall, not your backlog

2026-08-19, decidesk PR #722. Every check read `pending` for ~53 minutes.
The tell that it was NOT my pushes: `gh run list --status queued` showed
~30 runs across 20 branches — including **14 dependabot runs** — while
`gh run list --status in_progress` returned **0**.

- Repo is **public** (unlimited free minutes) ⇒ not a quota block.
- `runs-on: ubuntu-latest` ⇒ GitHub-hosted, not dead self-hosted runners.
- githubstatus.com reported **Actions: operational** the whole time — the
  status page does not reflect partial/regional capacity crunches.

**Diagnosis recipe (cheap, in this order):**
1. `gh run list --status in_progress -q length` — zero means the pool, not you.
2. `gh run list --status queued` grouped by branch — other people's/bot runs
   queued too ⇒ infra-wide.
3. repo visibility (public = no minute quota) + `runs-on` (hosted vs self).
4. status page LAST; it is the weakest signal.

**Consequence for a merge-gated goal:** when CI physically cannot run,
"wait for green" is not a plan. Run the equivalents locally — unit suite,
diff-scoped hydra-gates, lint/format/stylelint, l10n, manifest validation,
**and the Playwright e2e suite against the local instance** — then state
plainly which checks were local and which CI never executed. Never report
a local pass as a CI pass. See [[decidesk-back-to-six]].
