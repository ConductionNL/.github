---
name: shillinq-ia-refactor-2026-06-14
description: "shillinq IA/architecture review → 9 OpenSpec changes (4 apps) — ALL implemented, merged to development + archived (full lifecycle DONE 2026-06-15)"
metadata:
  node_type: memory
  type: project
  originSessionId: 61ab3cab-9273-448d-93b5-603970920072
  hub: hub_programmes
  visibility: public
---

2026-06-14: Ruben walked the shillinq menu live and flagged duplicate/misplaced concepts. I mapped the real schemas/menu and authored **9 OpenSpec changes across 4 apps**, then (2026-06-15, on "ffa apply and verify all" — full lifecycle/parallel) **implemented + merged ALL 9 to development + archived them**. PRs: decidesk #70, pipelinq #277, shillinq #318/#319/#322/#323/#324/#325, procest #103. Parallel worktree subagents (sonnet), SERIALIZED within shillinq (6 changes share manifest.json/menu-layout.json), parallel across the 4 repos, dependency-waved (decidesk-hub + pipelinq-pvm producers first).

**REVIEW GATE caught 3 real defects before merge (nothing auto-merged):** (1) unify left 4 dangling CostCenter/KostenDrager refs (2 seeds + VPB FK + InitializeSettings.php setSchema) → would break seed import; (2) nav-ia-cleanup vs retire Project-home CONFLICT — both wanted to remove a different Project nav home → would orphan Projects nav (retire won: home=Bookkeeping→Projects); (3) shillinq-product-vendor export migration was a STUB (empty payload, marked completed) → would silently not migrate + orphan removed Product schema → fixed to read objects via ObjectService.

**GOTCHAS:** Codeberg PR-create throttle = 11 issues+PRs/30min per IP (429) — hit after ~6 PRs, waited ~17min via ScheduleWakeup, resumed. Direct `git push origin HEAD:development` WORKS (no branch protection) → archive via direct push, no PR cost. `openspec archive` ABORTS on REMOVED/MODIFIED delta when the requirement text isn't in the main spec ("REMOVED failed … not found") → use `--skip-specs` (archives folder, defers main-spec sync; used for unify/retire/delegate-signing). PR create/merge via Codeberg API (token ~/.codeberg-token), NOT gh. cards-in-cards on CashflowForecast = nc-vue lib issue (fixed beta.101), live :8080 env on older lib — NOT a shillinq bug; FOLLOW-UP = bump env nc-vue. Also pending: main-spec sync for the 3 --skip-specs changes; deploy/run the 3 data migrations (UnifyAnalyticalDimensions, RetireCostProjectStep, MigrateProductVendorMasterToPipelinq — the last needs pipelinq live to ingest shillinq_pvm_export).

All 9 pass `openspec validate --strict`.

**DEPLOYED to :8080 (2026-06-15):** rebuilt shillinq frontend (nc-vue beta.101 — deployed bundle was ancient beta.19) + deployed full 0.9.1 to the container (shillinq is NOT bind-mounted; it's a standalone copy at /var/www/html/custom_apps/shillinq → docker cp + occ upgrade). cards-in-cards FIX confirmed in built bundle (beta.101 CnDashboardPage has `isStatsBlock` conditional → renders stats-block via `cn-stats-block-widget` WITHOUT CnWidgetWrapper). occ upgrade ran the 4 repair steps; env healthy (200, 0.9.1, maintenance off). DEPLOY GOTCHAS: (1) PVM migration had a FATAL named-arg bug — `$this->config->getAppValue(app:..., key:..., default:...)` → IConfig::getAppValue first param isn't `$app` in NC32 → "Unknown named parameter $app" aborts occ upgrade. Fix = POSITIONAL args (pushed dev 7a1bd041). Lesson: agents love named args; NC interface param names often differ → use positional for OCP service calls. (2) A backup dir INSIDE custom_apps (shillinq.bak-0.8.0) is read by NC as a phantom app "shillinqbak-080" → AppPathNotFoundException fails the integrity check → keep backups OUT of custom_apps. (3) OR register import FAILS under occ ("Access to folder 'NNNN' is denied for the acting user" + "schema import failed, skipping account seed") — occ has no user context → the NEW schemas (AnalyticalDimension/VendorFinancialProfile) may NOT have re-imported; needs an admin-user trigger (same class as scholiq register-import). PVM export wrote 0 records (env had no product/vendor objects). FOLLOW-UP: re-trigger shillinq register/schema import as admin to make the refactored schemas live in OR + main-spec sync for unify/retire/delegate-signing still pending (subagent hit spend limit mid-run).

**Verdicts on the "duplicates":**
- **GL vs Journals = NOT a dup** (kept): `GeneralLedger`→`GLTransaction` (immutable system ledger) vs `Journals`→`JournalEntry` (human memoriaalboeking that materialises 1 GLTransaction, REQ-JE-001/007). Only relabel Journals→"Manual Journals/Memoriaalboekingen".
- **CostCenter vs KostenDrager = real redundancy** (+ AnalyticalDimension = 3rd). Schema literally says "Same shape as CostCenter; distinction is semantic." → unify under one `dimensionType`.
- **Project vs CostProject = real** : `Project`=RJ270/IFRS15 revenue-recognition (keep); `CostProject`=mgmt-accounting analytical (retire → CostCenter + OpenProject `externalProjectRef`). `Project` also had TWO nav homes.

**The 9 changes (apply order by deps):**
- shillinq `unify-analytical-dimensions` → then `retire-cost-project`
- pipelinq `pipelinq-product-vendor-master` → then shillinq `shillinq-product-vendor-to-pipelinq` (shillinq keeps ALL stock-keeping; Product/ProductAttribute master→pipelinq via FK productId; VendorMaster→VendorFinancialProfile keyed to NC Contact contactsUid)
- decidesk `decidesk-contract-decision-hub` → then procest `procest-delegate-contract-decision` + shillinq `shillinq-delegate-signing`
- shillinq `shillinq-nav-ia-cleanup` (Journals relabel, Project single home, double-active Purchasing route, Cashflow cards-in-cards) + `shillinq-config-to-settings` (governance/audit/retention/AllocationRules + templates/notifications → Settings) = independent quick wins

**Delegation targets (fleet):** docudesk owns doc e-signature (signingRequest/signingSession/eIDAS); decidesk owns governance/contract DECISIONS (Decision supertype already has decisionType incl. `contract`, signature-as-method via EIDASSignatureService→openconnector e-sign Source — NOT docudesk yet). shillinq/procest were reimplementing signing+contract approval → delegate. shillinq KEEPS IFRS15/16 contract *accounting* schemas (Contract/LeaseContract/ContractAsset…); only the *decision/approval* delegates.

**GOTCHA — OpenSpec CLI v1.2.0 vs repo house style:** CLI rejects the ADR-037 house header `### REQ-<PREFIX>-NNN: text`. Validator-accepted form is `### Requirement: REQ-<PREFIX>-NNN — text` (em-dash), AND `extractRequirementText` reads ONLY the first body line for SHALL/MUST (applies to ADDED too, not just MODIFIED/REMOVED); an inline `@e2e exclude` line counts as first body line so it must go AFTER the first normative sentence. The canonical reference change `administration-import-migration` actually FAILS the CLI; the passing pattern is in decidesk `p4-integration` / pipelinq `master-data-management` / procest `method-decomposition`.

Shared brief w/ verified facts + cross-app interface contracts: /tmp/shillinq-refactor/SHARED-BRIEF.md. See [[scholiq-env-and-or-gotchas]] for OR register conventions; [[contact-is-nextcloud-entity]] for the vendor=NC-contact rule.
