---
name: hydra-gate-or-abstraction-anti-patterns
description: Detect app-local re-implementations of OpenRegister-owned abstractions (ADR-022) — the seven consume-or-* anti-pattern families (approval chains, audit-trail listeners, tenant classes, RBAC/permission services, workflow engines, direct api.pdok.nl calls) PLUS the ADR-051 §4 data-driven OR-owned-capability rules (app-local AVG/DSAR stacks, MDM sync-queues, archival/e-Depot chains, tenant middleware + Postgres search_path tenancy, app-local SemanticTypeResolver/HandoffService clones). WARN-first with per-family bake-in epochs, then BLOCK. An app-local exception ADR referencing ADR-022's exception clause and naming the affected paths suppresses those findings. Seed corpus (2026-07-05) — pipelinq lib/Service/Avg/* + Mdm/SyncQueueService, procest Archival* chain + TenantIsolationMiddleware. Gate-23 in run-hydra-gates.sh.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, architecture, adr-022, adr-051, openregister]
---

## Purpose

ADR-022 makes OpenRegister the single owner of fleet capabilities (registers/schemas/objects, RBAC, audit, archival + destruction, mappings, relations, tenant boundary, MDM per ADR-045, AVG/DSAR per ADR-047, approval workflow, workflow engine, notifications, semantic references per ADR-048, semantic handoffs per ADR-051). **ADR-051 §4 strengthens that into an exclusivity rule**: an app-local parallel stack for anything OR owns is a defect unless an explicit app-local exception ADR says otherwise. This gate makes both mechanically enforceable.

The 2026-07-05 readiness re-audit found four live violations that are this gate's seed corpus:

- pipelinq — parallel AVG/DSAR stack (`lib/Service/Avg/`, 15 services + `OrGdprBridge`) vs OR's `lib/Service/Gdpr/` (ADR-047)
- pipelinq — MDM sync-queue (`lib/Service/Mdm/SyncQueueService.php` + `MdmSyncQueueProcessorJob`) vs the OR MDM surface (ADR-045)
- procest — archival / e-Depot chain (`ArchivalTriggerService`, `ArchivalBatchService`, `ArchivalSubmissionRetryService`, `EmailArchivalService`, `ArchiefEdepotSeedDataService`) vs OR's archival + destruction workflow
- procest — Postgres `search_path` tenant middleware (`TenantIsolationMiddleware`, `TenantContextMiddleware`) vs OR's tenant boundary

## What it flags

Single source of truth: `scripts/lint-or-abstraction-anti-patterns.sh` **inside the `conduction/hydra-gates` package** (it is no longer in hydra); run against the app's `lib/` by default. Two engines:

### 1. Umbrella anti-pattern families (since 2026-05)

| Rule | Heuristic |
|---|---|
| `shared-pdok-via-openconnector` | `api.pdok.nl` referenced in lib/src PHP/JS/TS/Vue outside openconnector |
| `consume-or-audit-trail-fleet-wide` | `*Audit*Listener.php` / `*Audit*Validator.php` / `*AuditTrail*.php` |
| `consume-or-approval-workflow-fleet-wide` | `*ApprovalChain*.php` / `*ApprovalStep*.php` |
| `consume-or-tenant-fleet-wide` | `Tenant*.php` |
| `consume-or-workflow-engine-fleet-wide` | `*StatusTransition*Service.php` / `*WorkflowEngine*.php` / `*StateMachine*.php` |
| `consume-or-rbac-fleet-wide` | `*Permission*Service.php` / `*Authorization*Service.php` (AuthenticationService excluded) |

WARN until `HYDRA_OR_GATE_BLOCK_AFTER_EPOCH` (default 2026-08-09), then BLOCK.

### 2. ADR-051 §4 OR-owned-capability rules (data-driven, since 2026-07)

`OR_CAPABILITY_RULES` in the script — **one row per ADR-022 abstraction-table capability**; format `key|match-kind|pattern|guidance` with match-kinds `path` (find `-path` glob), `name` (find `-iname` glob), `grep` (content grep over `*.php`). Current rows:

| Capability | Heuristic |
|---|---|
| `avg-dsar-workflow (ADR-047)` | path `*/Service/Avg/*.php` |
| `mdm-surface (ADR-045)` | name `*SyncQueue*.php` |
| `archival-destruction-workflow` | name `Archival*Service.php` |
| `tenant-boundary` | name `Tenant*Middleware*.php` + grep `search_path` |
| `semantic-references (ADR-048)` | name `*SemanticTypeResolver*.php` |
| `semantic-handoffs (ADR-051)` | name `*HandoffService*.php` |

WARN until `HYDRA_OR_CAPABILITY_GATE_BLOCK_AFTER_EPOCH` (default 2026-10-03 — ADR-051 acceptance + 90d), then BLOCK. **When OR gains a new abstraction-table row, extend this gate by adding a data row — never new detection code.** The openregister repo itself is skipped entirely (it owns these capabilities), and any match whose path contains `openregister` is excluded.

## Exception path (ADR-022 exception clause)

A capability finding is **suppressed** when an app-local ADR under `openspec/architecture/*.md` that references `ADR-022` literally names the finding's exact file path or a directory it lives under (path tokens only, matched on whole path segments — naming `lib/Service/Avg/` never suppresses a sibling like `lib/Service/Mdm/`, and a bare word in prose never suppresses). Suppressions are printed as `ℹ️ … suppressed by app-local exception ADR` info lines so reviewers still see them; they never count toward the failure exit code. The exception ADR must name the hard requirement OR cannot satisfy — "we didn't know OR had this" is not an exception.

## How to fix

1. **Migrate** to the OR capability named in the guidance message (the preferred exit): consume OR's service via DI, its schema dialect (`x-openregister-*`), or its REST surface via `@conduction/nextcloud-vue`. See the relevant `consume-or-*-fleet-wide` change or the capability's OR change for the migration pattern.
2. **Or write the app-local exception ADR** (`openspec/architecture/adr-NNN-*.md`) referencing ADR-022's exception clause, naming the hard requirement OR cannot satisfy AND the exact paths kept app-local. Silence is not an option (ADR-051 §4).

Never satisfy the gate by renaming the service to dodge the heuristic — that is a phantom fix and reviewers treat it as a defect.

## When invoked

By the builder before push (Rule 0b), by the reviewer / security reviewer as part of the mandatory mechanical block, and by the fixer during a retry. Wired as gate-23 in the `conduction/hydra-gates` runner and into `scripts/run-quality.sh`. Run standalone from an app repo root, against wherever the package resolved:

```bash
bash vendor/conduction/hydra-gates/hydra-gates/scripts/lint-or-abstraction-anti-patterns.sh lib
```
