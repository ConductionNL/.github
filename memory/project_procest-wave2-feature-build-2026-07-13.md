---
name: procest-wave2-feature-build-2026-07-13
description: Wave-2 market-gap build COMPLETE — all 14 features from the 108-feature research workup merged across procest/nc-vue/openregister/openconnector
metadata:
  node_type: memory
  type: project
  originSessionId: ad29523e-cd5b-404e-8510-bb904a56590c
  hub: hub_programmes
  visibility: public
---

# Procest wave-2 feature build — COMPLETE 2026-07-14 ~01:00

Follow-up to wave-1 /goal (5 procest changes + 2 cross-fleet, all merged). User asked for the FULL
workup of all researched features → `procest docs/research/market-feature-workup-2026-07.md`
(procest PR #199): 108 features classified (35 already in procest, ~30 by abstraction, 7 wave-1,
14 wave-2, ~15 deferred). All 14 wave-2 features are now MERGED:

## procest (development)
- zaaktype-copy **#198** — duplicate case type (6 sub-schemas re-parented) + draft-only delete
- libresign-besluit-signing **#201** — real LibreSign adapter, IAppManager fallback to mock
- woo-publication-via-opencatalogi **#202** — publications = OR objects w/ publicatiedatum; DIWOO=17 cats → infocat014; redacted-only enforced
- iv3-case-cost-reporting **#204** — taakveld list (BBV, ~55 codes) + case.kosten + quarterly CSV
- werkvoorraad-intelligent-queue **#205** — urgency scoring (tiers+business-days+priority+age), coordinator workload
- bag-register-adapter **#206** — Kadaster BAG IB v2 (X-Api-Key, log/test/live tiers); PDOK services don't do structured postcode+huisnummer
- workflow-editor-integration **#207/#208** — canonical WorkflowEditor.vue; deleted vue-flow duplicate; real engine validation; publish endpoint not flag-writes
- (docs) market-feature-workup **#199**

## nextcloud-vue (beta)
- multi-column-sort-ui **#202** — shift+click ≤3 keys; OR `_order` = JSON object, insertion order = priority
- notes-mentions-autocomplete **#207** — reused NcRichContenteditable Tribute autocomplete; @userId / @"user id" tokens
- saved-views-ui **#215** — CnSavedViewsControl/CnSaveViewDialog on OR /api/views
- version-diff-viewer **#216** — CnVersionHistory; OR has NO snapshots, only per-field audit deltas → fold-based range compare

## openregister (development)
- export-pdf-format **#371** — dompdf already vendored (zero new deps); 5000-row cap → 400
- scheduled-report-jobs **#387** — plain QBMapper row (PushSubscription precedent, NOT an OR object); hourly TimedJob, catch-up-safe; IUserSession impersonation NOT runAsSystem

## openconnector (development)
- notifynl-sms-channel **#145** — SmsProviderInterface + NotifyNL JWT client; ICrypto-encrypted key (broker can't sign per-request JWTs)

## Lessons (evergreen)
- 🔥 **Phantom-ticked tasks.md AGAIN**: workflow-editor's first builder checked off every task but had only implemented the deletion; the finisher had to diff tasks.md against actual code. Never trust a checked box — verify each claimed artifact exists.
- Stuck-PR fix: PRs created against base `main` fail merge 422/405 → PATCH the PR base (beta/development) then merge. Org = `Conduction` (NOT ConductionNL).
- procest PHPUnit can't run on host (vendor/nextcloud/ocp symlink → /var/www/html) → php:8.3-cli container recipe, documented in openspec/changes/archive/2026-07-13-libresign-besluit-signing/design.md.
- Codeberg HTTPS intermittent 504/408 → SSH git@codeberg.org always worked.
- Sonnet builders stall two ways: delegate-to-child-then-idle, and "wait for background build" stops; both fixed by SendMessage resume with "do not stop until merged:true". Killed builders resume cleanly from worktree state — record branch/dirty/unpushed per worktree before resuming.

## Leftovers
- Worktrees under /home/rubenlinde/w2-wt/ (12+) all merged — safe to `git worktree remove` when convenient.
- Fast-follows filed in specs: BAG location.source=bag save-path validation (tasks.md 4.1), IV3 2023 Wmo/Jeugd taakveld refinement, subsidie-settlement auto-population of case.kosten, email delivery for scheduled reports.
- Consumers still need nc-vue version bumps to get the 4 new beta features (sharing only pays off if consumers get bumped).
- Deferred waves (workup doc §deferrals): DSO/SWR, DMN, CMMN, process mining, iWMO/iJW, FSC, KISS, migration packs, Dutch AI assistant, field-level encryption, Haven/K8s, WCAG audit, BRK/WOZ.
