---
name: fleet-feature-reeval-2026-06-11
description: Fleet feature re-evaluation results + product decisions (unified search = OR-central; openconnector requires OR) + 14 authored changes
metadata:
  node_type: memory
  type: project
  originSessionId: f3ac9efc-8a28-4a84-89fd-0e17b93aeb6f
  hub: hub_programmes
  visibility: public
---

2026-06-11 fleet feature re-evaluation: 18 apps evaluated (description vs specs vs in-flight changes); reports in `apps-extra/FEATURE-REEVALUATION-2026-06-11/` (00-FLEET-SUMMARY.md + per-app).

**Product decisions (Ruben, 2026-06-11):**
1. **NC Unified Search is provided centrally by OpenRegister, NOT per leaf app.** Never author per-app search-provider changes (pipelinq/procest/planix suggestions superseded). OR already has `lib/Search/ObjectsProvider.php` + a dead `Schema.searchable` column; change `openregister/unified-search-provider` hardens it.
2. **OpenConnector is no longer standalone — it requires OpenRegister.** README fixed same day; don't restore standalone claims or spec a degraded mode.
3. **Same requirement in multiple apps ⇒ abstract ⇒ belongs in OpenRegister.** First application: AVG processing register (procest+docudesk+scholiq all authored it) → NEW `openregister/processing-activity-register` (Art. 30 entity + x-openregister-processing dialect + read-access log + export + VNG API; OR already had a partial Verwerkingsactiviteit baseline — extended); the three per-app changes reworked to thin consumers (catalogue+UI only, BLOCKED_EXTERNAL). Exempt: apps whose data is NOT OR objects (app-versions=NC installer, doriath=E2E secrets) keep local audit trails. ALSO: changes-dir residue rule — dirs with only applier.json/builds/pipeline-logs/reviews = orchestration debris, delete; dirs with specs/discovery/hydra.json/context-brief = real content, never blind-delete (10 such flagged, listed in 00-FLEET-SUMMARY.md).

**65 changes authored + COMMITTED + PUSHED to development across 18 repos** (wave 1 = 14 promise-gap changes; wave 2 = 51 category-driven changes, ~3/app; full table in apps-extra/FEATURE-REEVALUATION-2026-06-11/00-FLEET-SUMMARY.md). One `openspec: propose <name>` commit per change. Reconcile-branch repos (openregister/shillinq/openbuild=recon2/3, zaakafhandelapp=reconcile, nldesign=recon, opencatalogi on a test branch) were pushed via temp worktrees onto origin/development WITHOUT touching the checked-out branch; their working trees still hold untracked duplicate copies of the change dirs (may cause checkout-overwrite warnings later — content is safely on development). zaakafhandelapp push needs explicit `refs/heads/development` (tag with same name exists).

**New OR engine gap surfaced + change authored:** notification engine `scheduled` trigger has flat-equality filters only (no date-threshold/`withinNext`) and per-rule (not per-object) dedup → `openregister/notification-engine-scheduled-conditions` authored+pushed; planix `due-date-reminder-dispatch` + zaakafhandelapp `zaak-termijn-monitoring` depend on it. CORRECTION to [[fleet-notification-rollout]]: the field-changed condition on `updated` triggers is ALREADY implemented+specced in OR (AnnotationNotificationDispatcher::fieldChangeConditionMatches) — that gap list is stale.

Other wave-2 verification corrections: pipelinq KTO/NPS core shipped+archived (docs "Planned" was stale); OR already has lib/Search/ObjectsProvider.php (unified-search change hardens it); openconnector `processRetries()` had ZERO callers (event retries never ran — retry-hardening change fixes).

Biggest finding class fleet-wide = docs/description over-claims ("Beschikbaar" with zero code); changes-dir residue (no proposal.md) in decidesk/launchpad/openbuild/scholiq still to sweep. GOTCHA confirmed again: concurrent orchestrations sweep untracked files into their own commits (wave-1 dirs in 4 repos landed inside foreign "GAP-5 visual-regression" commits).
