---
name: fleet-notification-rollout
description: Fleet-wide plan to give each Conduction app schema-declared notifications via the OR engine
metadata:
  node_type: memory
  type: project
  originSessionId: feada750-8274-4027-a57b-ca06764d3621
  hub: hub_programmes
  visibility: public
---

2026-05-26: The OpenRegister notification engine (schema-rule source + override-only user-config prefs) **MERGED to openregister `development` in PR #1921** (engine + field-change condition together). Verified dialect: top-level `x-openregister-notifications` on `components.schemas.<Schema>` with `trigger.type` (created|updated|transition|scheduled|threshold|calculatedChange), `channels[]`, `recipients[]` (kinds: users/field/groups/object-acl/relation/expression), per-locale `subject{nl,en}`. Rendered by `AnnotationNotifier` (object subjects) — NOT `Notifier` (which keeps configuration_update_available); the two are mutually exclusive by subject.

**Engine-gap CLOSED:** the `updated` trigger now supports an optional non-numeric field-change `condition` (`{"field","operator":"changed"|"equals","value","from"}`), fail-closed when old/new data absent, back-compat for condition-less rules (change `notification-updated-field-change-condition`, in #1921). So status/assignee-change rules ARE now expressible via `updated`+condition.

**App rollout MERGED (real `x-openregister-notifications` in each register JSON):** pipelinq #559 (lead/contact→sales), procest #610 (case/task→assignee), openconnector #978 (call/job/sync failures), softwarecatalog #302 (vulnerability/contract/version/review), opencatalogi #689 (catalog-stable/listing-sync-failed), decidesk #267 (meeting/action/motion/decision/consultation/budget), docudesk #263 (signing/objection/correspondence), openbuilt #147 (export/version transitions), scholiq #159 (**legacy→verified dialect migration**, 9 schemas), larpingapp #180 (character/event; approval action is `approve` not `approved`; ownerUid still a prereq). nextcloud-vue #446 = CnNotificationPreferences pane on `beta`. openregister #1921 = engine + field-change condition + `openregister-system-notifications` change request (system schemas need `kind: code` engine bridge — not yet implemented).
**Blocked-item resolution (2026-05-26):** doriath #49 **CLOSED** (won't-implement — secrets are DB-backed in `lib/Db`, notifications stay imperative via NotificationService/IManager; OR-register model doesn't fit). zaakafhandelapp #254 **CLOSED** (superseded by merged procest #610 + pipelinq #559; deprecated). shillinq #347 **kept DRAFT, now properly chained**: re-targeted onto the REAL financial schemas — `ARInvoice` (state field=`state`, dueDate), `APInvoice` (`approvalState`), `PaymentRun` (`state`), `PurchaseOrder` (`status`, real `requester` uid) — Contract rule DROPPED (no Contract schema exists). `depends_on: [notification-updated-field-change-condition, add-shillinq-accounts-receivable-core, add-shillinq-accounts-payable-core, bookkeeping-purchase-order-3way]`. Recipients use object-acl/groups (no owner uid except PurchaseOrder.requester); status rules use `updated`+condition. Stays blocked until those AR/AP/PO changes merge.
NB the merged per-app rules carry several `enabled:false` defaults (sync-failed, job-overdue, contract-expiry) + deferred operational confirmations (group existence, scheduled date-filter engine support, transition-action wiring); these are noted unchecked in each tasks.md.

NB openregister's `feat/global-registry-bootstrap` working tree still holds my notification edits uncommitted ALONGSIDE the unrelated `universal-shared-integration-registry` WIP — those notification edits are now redundant (merged to development); the integration-branch owner syncs development. Do NOT discard that working tree.

Fleet rollout plan + per-app "what to notify" analysis for all 15 product apps (excl. deskdesk/planix/nldesign) lives at **`hydra/openspec/fleet-notification-plan.md`** (committed in hydra #338).

**Hydra hardened so builders/reviewers build notification features correctly (hydra #338, merged):** ADR-031 now has a canonical **`x-openregister-notifications` dialect** section (full grammar: triggers incl. `updated`+`condition`, recipient kinds, channels, `subject{nl,en}`, field→uid rule, push-automatic, override-only prefs, "don't hand-roll NotificationService"). New mechanical gate **`notification-dialect` (gate-18)** in `scripts/run-hydra-gates.sh` + `scripts/lib/check_notification_dialect.py`: HARD-FAILS on legacy-dialect tokens in a register (block-scoped JSON parse), WARNS on imperative dispatch in leaf apps (engine app skipped via AnnotationNotificationDispatcher.php marker). NB the gate runner has 17→18 gates (skill docs previously misstated "13"). Builder Rule-1 reference example `decidesk/lib/Settings/decidesk_register.json` now holds correct verified-dialect blocks (decidesk #267).

Key facts:
- **Engine gap (prerequisite):** the `updated` trigger has NO field-changed condition (only numeric `calculatedChange`). Status/assignee-change rules need `transition` (named lifecycle actions) or `threshold`/`created`+filter until a field-change condition is added to `notificatie-engine`. This is the highest-leverage next change.
- **scholiq** already ships notifications in a LEGACY dialect (`channel`/`recipient`/`@self.`/`lifecycleEnter`/`calculated`) — must be migrated to the verified dialect; its expiry rules need numeric calculatedChange/scheduled.
- **mydash** → NO notifications (owns no business data; alerts belong on source registers). **shillinq** blocked (only `Account` schema modelled). **larpingapp** blocked on adding a structured `ownerUid` to `character`. **zaakafhandelapp** is deprecated — confirm before wiring.
- Secondary gap: external-recipient email (data subjects, partner orgs, participant emails are strings not uids) — `field` resolves uids only.

Chain follow-ups still PAUSED: pipelinq + procest schema annotations, and the nextcloud-vue preferences pane (CnAppRoot, consumes GET/PUT /api/notification-preferences, branch off `beta`).
