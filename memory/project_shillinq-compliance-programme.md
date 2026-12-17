---
name: shillinq-compliance-programme
description: "Shillinq audit results (2026-08-19) + programme plan — nav 29/6 over budget, payroll duplicates hrmq, begroting feature gaps, ADR scorecard"
metadata:
  node_type: memory
  type: project
  originSessionId: 29f93596-af13-4f74-9c72-47b315316fa2
  modified: 2026-08-19T20:16:39.844Z
  hub: hub_programmes
  visibility: public
---

# Shillinq compliance + begroting programme (APPROVED 2026-08-19)

## User decisions (2026-08-19)
- Wave order as listed (0→4); 6-cluster taxonomy approved; Wave 0 starts immediately.
- **NEW GATE to build: one schema must not have multiple index pages in the same app** (hydra-gates in ConductionNL/.github).
- **Contracts ownership REVERSED vs audit recommendation: shillinq OWNS contracts; pipelinq consumes shillinq as (optional) leaf.**
- Docudesk-as-leaf replaces PhpWord entirely (no PhpWord dependency should remain).
- Goal directive: continue until all tasks done, all pre-existing debt done (scoped to touched repos), all merged to GitHub development (admin merge authorized), all tested via Playwright e2e. Done phrase: "i'm done session can be clossed".

## Env/version hazard (2026-08-19)
- shillinq checkout on :8080 = branch `docs/openspec-change-proposals` @ info.xml **0.9.23**; origin/development was RESET to **0.2.1-unstable.*** by shared release.yml convergence (#905). Switching checkout to development = version DOWNGRADE in NC's eyes → app may refuse to load. Check `installed_version` in appconfig before deploying development to env; may need to bump or occ tinkering.
- Spec/ff work happens in clone at `/home/rubenlinde/shillinq-prog/repo` (development), NOT on the shared checkout.

Baseline measured on branch `docs/openspec-change-proposals` (= development + docs commit), live on :8080.

## Nav (ADR-097)
- **Effective manifest: 595 pages, 29 top-level, 358 nav items, 57 gear entries** (base manifest.json alone: 228 pages/16 top). Budget = 6 ceiling / 4 target. No menu fix in last 24h.
- Role-lens duplication measured: 276 index pages over 239 register+schema pairs; **27 schemas >1 index page = 64 duplicate index pages** (Subsidie ×6, InventoryStock ×4).
- `src/menu-layout.json` relocations only re-home; `removals:[]` — withdrawn because **140 of 160 removals were the ONLY entry reaching their route** (`_removals_note` = the post-mortem). ADR-044 requires per-id reachability proof before any removal.
- e2e covers 69/595 pages = **11.6%**, 42 test.skip/fixme, 3 `networkidle` — nav restructure MUST ship with a reachability gate first or it repeats the 140-orphan failure at 29→6 scale.
- `check:manifest-budget` headroom: **2,911 B (0.26%)** — next fragment fails the BUILD. Begroting pages can't land without freeing bytes (dedupe index pages) or raising budget.

## Overlap (owners)
- **Payroll: ~85% of shillinq's payroll surface duplicates hrmq** — 2nd NL gross-to-net engine (~3,342 LOC PHP, 556-line PayrollCalculator, LoonStrook/Werknemer/LoonPeriode/LHAfdracht schemas, 21 pages). Contract already written in hrmq specs (`payroll-glpost-shillinq`, `payroll-sepa-netpay-shillinq`): **hrmq computes → pushes draft JournalEntry+PaymentRun → shillinq posts**. Shillinq keeps: GL wage mapping, IB47/opdrachtgeversverklaring (non-employee), tax half of expenses. ⚠️ hrmq refactor programme is in flight — coordinate.
- **Integrations**: 14 adapter ports are dormant log-stubs (sound), but 14 per-adapter admin pages duplicate openconnector Source admin and only **1/14 slugs registered** in `lib/Settings/openconnector-sources.json`. `integration-leaves-consume` change (proposed, 0 tasks) covers OR leaves only — **openconnector-boundary change does not exist yet**.
- Hours ×3 places: hrmq Timesheet (owner), shillinq UrenRegistratie, pipelinq intake; **hrmq `timeentry.approved` event has NO consumer**. Expenses duplicate hrmq. Contracts: 2× internal `Contract` schema + pipelinq owns renewal lifecycle (ADR-051 kind). `abstract-order-primitive` BLOCKED on 3-way Order slug collision. `inventory-pos-decrement` = the model two-repo change.

## Begroting building blocks vs gaps
- HAVE: `TrialBalanceLine` + `trialBalanceByAccountPeriod` aggregation (per-account-per-period actuals fact table), `BbvProgrammeBudgetCalculator` (budget/spent/remaining/cumulative trendFor), `BegrotingswijzigingStacker` (base + dated deltas), `CashflowRecurring` (validFrom/validTo null=open-ended, indexationRule, GL-linked), `CashflowScenario.aanpassingen[]` (typed modifiers, week-anchored, NO default flag, NO evaluator), ApexCharts 4.7 via CnChartWidget, statement manifests `accountRange` = config-only verzamelposten.
- MISS: Verzamelpost register object; generic multi-year Begroting (only BBV MeerjarenBudget, no UI); budget lines (post × period phasing); **2 conflicting `Budget` schemas share one name** (provincie vs verplichtingen fragments); 12-mo-growth projection engine (none exists); past=actuals/future=projection splitter; per-account time series; tree table (none in app); chart on ChartOfAccountsDetail; date-anchored generic scenarios + evaluator; Contract→GL link + payment-schedule expander. ⚠️ several aggregations still reference pre-rename Dutch fields (`eindSaldo`, `weeknummer`) — verify before trusting (live-rows lesson).

## ADR scorecard: 20 compliant · 41 partial · 17 violation (101 ADRs in hydra/openspec/architecture/)
Top violations: (1) ADR-097 nav 29/6; (2) ADR-005/023/055 **64 unguarded #[NoAdminRequired] incl. CBSSubmissionController destroy/create/update** + 29 `$e->getMessage()` leaks + 0 `requireAction` in whole lib/; (3) ADR-075/087/090 **PhpWord loaded from openregister/docudesk vendor dirs, not in composer.json** — 5 statutory report generators; (4) ADR-007/057 **setup wizard entirely Dutch** + en/nl 53-key parity gap; (5) ADR-074 e2e 11.6%. Also: ADR-064 0 credentialRef (secrets in IAppConfig unflagged), ADR-061 prod source maps + 12.4MB main bundle, ADR-069 lib/Cron+lib/Job still exist, ADR-015/026 hand-rolled `src/store/modules/object.js`, 34 direct @nextcloud/vue imports.

Execution model per user: sonnet agents write/ff/validate/apply/test openspecs; I only manage/judge. Related: [[decidesk-back-to-six]] (nav template), [[hrmq-refactor-programme]] (collision risk).
