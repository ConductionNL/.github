---
name: gate19-e2e-coverage-rollout
description: Gate-19 Playwright e2e spec-coverage system + fleet rollout status (2026-05-27)
metadata:
  node_type: memory
  type: project
  originSessionId: 2008973d-9be7-4c02-8354-0a8ea3c55e67
  hub: hub_programmes
  visibility: public
---

2026-05-27: stood up **Gate-19 e2e-coverage** and rolled it across the Conduction fleet. Full handover = **ConductionNL/.github#105** (read it before continuing).

**The gate** (`hydra/scripts/lib/check_e2e_coverage.py`, skill `hydra-gate-e2e-coverage`, hydra PRs #347+#349): every `#### Scenario:` AND alt-format `**Scenarios:**` numbered item in `openspec/specs/*/spec.md` must be COVERED by a `@e2e openspec/specs/<spec>/spec.md#<scenario-slug>` tag in a `tests/e2e/**` test, OR `@e2e exclude <reason>` (whole-spec after `## Purpose`, requirement-, or scenario-level; bare exclude fails). `--mode report` for full, gate mode diff-scoped.

**Hard rules:** Playwright = UI ONLY (login/click/fill/assert DOM); API→Newman, units→PHPUnit. NEVER change prod code / add `@NoCSRFRequired` to pass a test (docudesk #277 did → reverted #279). Unbuilt UI → exclude-with-reason, never fake. Reference impl = **openregister #1946**. Run locally vs :8080 (`npx playwright test`); clone submodules fresh ([[submodule-worktree-cross-wire]]); sonnet agents ([[sonnet-for-mechanical-subagents]]).

**Status (fleet rollout COMPLETE 2026-05-27): 17 apps merged gate-green, ~436 real UI tests.**
- Real UI tests (12): pipelinq#588(78), mydash#317(64), openbuilt#154(59), decidesk#294(58), openregister#1946(42), opencatalogi#727(39), docudesk#281(31), nldesign#112(31 ⚠ also fixed 2 real prod bugs — review), openconnector#1014-correction(14), procest#633(9), doriath#52(6), scholiq#173(5).
- Truthfully all-excluded (2): shillinq#355 (v0.1.0 minimal), planix#255 (1 backend spec).
- BROKEN-SPA artifacts, 0 real coverage (3): larpingapp #202, softwarecatalog #322, **zaakafhandelapp #264** (newly found; NOT deprecated — active dev — needs SPA fix not retirement).

**Follow-up batches DONE 2026-05-27**: All 3 broken SPAs fixed (larpingapp #203, softwarecatalog #324, zaakafhandelapp #266) + OR bug fixes (#1970/#1973). Then **fleet local-CI sweep + cleanup**: 19 PRs across 4 waves taking each of the 17 apps to actual CI-green (Actions-independent, locally verified): F1 (CVEs: OR #1983, opencatalogi #743, openconnector #1029, softwarecatalog #325 + Application.php runtime bug; planix #256; hydra #356 gate-7 CORS preflight false-pos), F2 (OR #1984 RBAC test seeding, openconnector #1030, pipelinq #607, decidesk #295, procest #658 — phpcs 3462→0), F3 (doriath #53 gates, docudesk #295, shillinq #366, openbuilt #172, zaakafhandelapp #283), F4 (mydash #342 phpcs 2879→0, nldesign #114 gates+cleanup). Plus hydra #353 (gate-19 bash bug). CnWiki* = ZERO consumers (safe).

**LOOSE END only**: openconnector #1019 (nc-vue bump to `^1.0.0-beta.108` for Table-"—" fix) blocked on nc-vue Release workflow not running (Actions dispatch 500). Cascade to decidesk(beta.101)/procest(beta.40)/pipelinq(beta.66)/zaakafhandelapp(beta.40) after beta.108 publishes. Awaiting infra move tonight. See [.github#105](https://github.com/ConductionNL/.github/issues/105) for full state.
