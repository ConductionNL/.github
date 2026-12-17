---
name: public-repo-actions-minutes-are-free
description: The GitHub Actions included-minutes meter counts PRIVATE repos only — the fleet's 760k public-repo minutes are $0, so disabling fleet CI to save minutes is a no-op
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

**2026-08-24.** The billing page said "2.899 min used / 3.000 min included" with a week left, and the "Usage by repository" panel named shillinq ($665), openregister ($472), buildiq, pipelinq, integriq. The obvious read — the fleet's `Code Quality` runs are eating the allowance — is **wrong**.

Split August usage by repo visibility (`gh api "/organizations/ConductionNL/settings/billing/usage?year=2026&month=8"`, aggregate `unitType=="Minutes"` by `repositoryName`, join against `gh repo list --json name,visibility`):

| | Actions minutes | Counts against the 3,000? |
|---|---|---|
| 258 **public** repos | **759,923** | **No** — 100% discounted, `netAmount` $0 |
| 19 **private** repos | **2,909** | **Yes** — this IS the meter |

2,909 vs. a meter reading 2,899: that near-exact match is the proof. **Public-repo Actions on standard runners are free and unmetered.** Every repo in the billing panel's top-5 is public — that panel reports GROSS amount, which is fully cancelled by `discountAmount`. Gross $4,576.99, net $0.00.

🔑 **A dashboard panel ranked by gross spend does not rank by the constrained resource.** The five repos it put at the top were exactly the five that could not possibly move the meter.

Private burn was concentrated: **hydra 2,354 min (81%)**, market-intelligence 336 (12%), 17 others 219 (7%). Inside hydra, per-job measurement over all 516 August runs: `Code Quality` ~76% (3,575 jobs — a wide matrix), `Hydra — Build Images` ~17%. Two workflows = 93% of the only burn that mattered.

⚠️ **`/repos/{o}/{r}/actions/runs/{id}/timing` returns `total_ms: 0`** even with `jobs: 4` populated — useless for attribution. Fall back to `/runs/{id}/jobs` and sum `ceil((completed_at - started_at)/60)` per job. That over-counts absolute minutes (~2x here: sub-minute and skipped matrix jobs aren't billed) but the **proportions** are sound — use it to rank, never to quote a total.

⚠️ The classic `/orgs/{org}/settings/billing/actions` endpoint is **HTTP 410 Gone**. The replacement `/organizations/{org}/settings/billing/usage` works with plain `repo` scope; setting a *budget* needs `admin:org`, which the local token lacks.

Overage on private Linux minutes is **$0.006/min** — 8 days of hydra at ~98 min/day ≈ $4.70. Raising the budget is often cheaper than the disruption of disabling CI; price it before proposing an outage.

**Actions taken 2026-08-24** (all API state, no commits, reversible):
- hydra: `Code Quality`, `Build Images`, `Flow Definitions`, `Image Build Paths` → `disabled_manually`
- market-intelligence: `Weekly Intelligence Sync` → disabled. **Its cron `0 2 * * 0` burned 78/75/78/85 min on four consecutive Sundays — one firing was 88% of the 91 minutes that remained.** A weekly job is invisible in a daily average and decisive in a short window; project the CALENDAR, not the mean.
- **11 dormant private repos ARCHIVED** (three old client repos from 2019-2022 and 8 others from June 2026) — they were spending ~142 metered min/month on weekly Dependabot for repos nobody touches. Archiving stops Actions permanently and removes them from future fleet sweeps.

Re-enable script with all of it, plus the Sept 1 ruleset change and a CI-behaviour test: `~/reenable-actions-2026-09-01.sh`. The public fleet's gates were left untouched and remain authoritative throughout.

⚠️ **Disabling a workflow does not disable Dependabot or CodeQL** — those are `dynamic` workflows and do not appear in `gh workflow list` as disable-able. To stop all Actions on a repo: `gh api -X PUT /repos/{o}/{r}/actions/permissions -F enabled=false`, or archive it.

Related: [[the-instrument-reported-success-four-times]], [[a-check-that-reads-the-source-cannot-see-the-artifact]], [[hub_ci-lies]]
