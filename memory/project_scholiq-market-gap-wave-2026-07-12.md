---
name: scholiq-market-gap-wave-2026-07-12
description: Scholiq deep-research → 621 features classified; 3 waves (15+21+2) built+merged+archived across 4 repos (2026-07-12/16)
metadata:
  node_type: memory
  type: project
  originSessionId: 0f0b25d4-0819-4c06-94ef-4d391d3bf322
  hub: hub_programmes
  visibility: public
---

Scholiq market deep-research + full opsx build wave, 2026-07-12/13. Specter DB enriched (added domains 257 k12-education, 258 higher-vocational-education; +90 sources, +48 insights, +58 stories, +243 competitor_features → scholiq now 224 sources/69 insights/126 stories/650 comp-features/53 competitors). Gap analysis → 12-item routed shortlist (`canonical_features`+`insights` tagged `gap-2026-07-12`).

**15 changes written (opsx-ff, all strict-valid), applied by Sonnet, merged to `development`, archived (2026-07-13):**
- scholiq (11, PRs #63-74, archived #76): grade-visibility-scheduling, bpv-praktijkovereenkomst (NEW `bpv` spec), parent-evening-planner (NEW `parent-conferences`), secure-exam-test-mode, verzuim-report-composer, bsa-study-progress-guard (NEW `study-progress`), exam-board-case-handling (NEW `exam-board`), zorgvraag-swv-tlv-chain, delegate-ooapi-to-opencatalogi, lti-tool-placement, eudi-wallet-credential-push.
- openregister (#354, archived): notification-delivery-windows — durable QueuedNotification table, quiet-hours/digest, critical bypass; **deleted dead in-memory NotificationDigest/BatchNotificationJob**.
- opencatalogi (#119, archived): ooapi-catalog-publication — OOAPI v5 channel mirroring the DCAT channel pattern.
- openconnector (#135 LTI, #136 EUDI, archived): lti-13-platform (LTI 1.3 Advantage adapter), eudi-wallet-credential-issuance (OpenID4VCI).

**Leaf routing worked:** scholiq stays wire-protocol-free; openconnector owns LTI+EUDI+OSO/SBB wire; opencatalogi owns the public OOAPI endpoint; scholiq leaves (lti-tool-placement, eudi-wallet-credential-push, delegate-ooapi) delegate over REST via `DataExchangeRunHandler::callOpenConnector()` (`scholiq.openconnector_api_token` bearer) — NOT ADR-041 events (openconnector shipped REST, so the eudi-push delta spec had to be **reconciled from events→REST at archive time** before it would archive without merging a false requirement).

**Strategic wedge (from research, in Specter insights):** NC app-store education slot is EMPTY (scholiq = first full suite); national NC education deployments (FR apps.education.fr 330k+, DE dBildungscloud 4000 schools) = zero-CAC channel gated only on fr/de l10n; DK/DE DPA rulings make US school clouds structurally non-compliant; SIVON OCW-funded OSPO = NL opening. Sharpest unserved wishes: grade-visibility scheduling (neither Magister nor SOMtoday has it), EU-only data processing (FTM proved Magister routes via US infra), ≤3-click teacher tasks.

**Deferred follow-ups filed:** openconnector #137 (LTI REST wrapper for LtiLaunchService), #138 (EUDI consumer-JWT + wallet-claim trigger), #139 (OOAPI materialization Synchronization), #140 (SBB leerbedrijf adapter), #141 (OSO/SWV named connection ~#753); scholiq #75 (OOAPI publish auto-queue listener).

**Wave 2 (2026-07-16, 21 changes, PRs merged to `development`, archived #103):** after the user pushed back ("only 15? expected dozens"), classified ALL 621 features into shipped 253 / abstraction 217 (nextcloud 111, openregister 52, openconnector 22, opencatalogi 10, nc-vue 7, docudesk 4, pipelinq 4, hermiq 3) / gap→built. Coverage-matrix artifact published. Built the 21 highest-value gaps (competency-framework, timetabling, cmi5-xapi-lrs-ingest, course-package-import, portal-identity/parent/contribution, etc.). Test image `scholiq-phpunit-zip:local` (bare php:8.3-cli lacks ext-zip; declared `ext-zip` in composer.json — genuine defect).

**Wave 3 (2026-07-16, 2 WHITESPACE changes, PRs #105+#106, archived #107):** features a competitor-driven pass structurally CANNOT find (DB query returns zero) — they exist only because scholiq is NC-native + EUPL + OR-schema-driven:
- **sovereign-ai-guarantee** (#105): SovereigntyPolicy (on-premises-only|eu-hosted-allowed|third-country-allowed); AiLocalityClassifier DERIVES locality from credential-broker host-locking (openai/anthropic/fireworks provable; ollama/NC-TaskProcessing/self-hosted = unverified). The honest asymmetry: can PROVE a third-country VIOLATION and fail closed, but CANNOT emit a VERIFIED on-premise claim — **unverified NEVER renders green**. Respects the Specter counter-insight "sovereignty PRESSURE gets relieved (DPIA remediation)" → build only what a school can PROVE, not what we claim.
- **portable-learning-record** (#106): inverts record ownership — today OSO moves a dossier school→school (learner is the object). This gives the LEARNER a held/exportable/verifiable record (signed dual ELM+native bundle WITH honest coverage report, time-boxed revocable share, public verify page, import on Application intake). **The crux, built for integrity: learner can hold/share/export but CANNOT delete the school's statutory BRON copy** — every source schema keeps `hardDelete:false` and `LearningRecordImportService` has NO ObjectService dependency at all (structurally cannot write elsewhere — stronger than a mock-assert). 875 tests. Also fixed a pre-existing fleet-wide phpstan/psalm ActionAuthService gap (8 controllers).

🔥 Archive reconciliation (wave 3): a delta framed `## MODIFIED Requirements` named a requirement ABSENT from the canonical spec — `--strict` PASSES (it never cross-checks MODIFIED headers against canonical), but `openspec archive` misfires. Reframe MODIFIED→ADDED when the header is genuinely new. See [[scholiq-market-gap-wave-mechanics]] and [[union-merge-register-drops-modifications]].

🔥 Codeberg HTTPS git-push governor 504s under this wave's volume → push via SSH (`git push ssh://git@codeberg.org/Conduction/scholiq.git <br>:refs/heads/<br>`); scripts `land-change-ssh.sh` in ~/scholiq-goal2/. Admin-merge: API POST pulls → poll mergeable → merge `{"Do":"merge","force_merge":true}`.

See [[scholiq-market-gap-wave-mechanics]] for the pipeline gotchas.
