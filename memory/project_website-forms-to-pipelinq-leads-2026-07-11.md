---
name: website-forms-to-pipelinq-leads-2026-07-11
description: conduction-website support/partner forms now create pipelinq leads via public OpenRegister create; ticket-supertype merge parked pending approval
metadata:
  node_type: memory
  type: project
  originSessionId: 1b4e5f53-7e03-4596-aaad-102fec13aaa9
  hub: hub_programmes
  visibility: public
---

2026-07-11 session, three asks while browsing pipelinq. Status:

**✅ Rapportage double-render** (nc-vue CnDashboardPage empty-state) — FIXED + live-verified
+ regression test. See [[ncvue-dashboard-empty-state-vs-bodywidgets]]. Fleet: only
pipelinq's 3 rapportage pages affected. Changes LOCAL (uncommitted) in nextcloud-vue + built dist synced to pipelinq.

**✅ Website forms → pipelinq leads** — DONE + tested live end-to-end. The two dead
`<form>`s on `conduction-website/src/pages/support.mdx` (support enquiry + become-a-partner)
now POST to the public OpenRegister lead endpoint via a new `src/components/LeadForm.jsx`
(form-urlencoded, maps fields → lead `title/source/contactName/contactEmail/organisation/message`,
folds extra selects into message). Endpoint from `docusaurus.config.js` customFields
`pipelinqLeadEndpoint` (env `PIPELINQ_LEAD_ENDPOINT`, defaults localhost:8080). Backend
mechanism in [[or-public-object-create-and-anon-ratelimit]]: lead schema granted
`public` create, `@AnonRateLimit` on OR create, new PublicApiCorsMiddleware, PermissionHandler
'authenticated' PHP-layer fix. Changes LOCAL in openregister + pipelinq (register v1.2.0, reimported live) + conduction-website.

**✅ Ticket supertype merge** — user approved FULL merge; IMPLEMENTED + live-verified 2026-07-12.
OpenSpec change `pipelinq/openspec/changes/unify-ticket-supertype/` (proposal+design+spec+tasks).
- Phase 0: `ticket` schema added as `lib/Settings/register.d/99-unify-ticket-supertype.json`
  fragment (ticketType discriminator request|complaint|contactmoment + unioned fields + status
  superset + merged lifecycle). Fragments auto-bump register version → reimport via
  `POST /api/settings/reimport`.
- Phase 1: `lib/Repair/MigrateToTicketSupertype.php` (registered in info.xml, app v0.5.49). Ran
  via `occ maintenance:repair` → **79/79 migrated** (16 req+3 complaint+60 cm). GOTCHAS solved:
  repair steps run as anonymous → `saveObject(..., _rbac: false, silent: true)`; legacy dates
  `Y-m-d H:i:s` fail strict `date-time` → normalise to ATOM. Idempotent via `ticket_migration_map`
  app-config. Old objects LEFT INTACT (retirement = Phase 3, separate). parentTicket/task-FK
  remap = 0 here because seed cm.request refs are DANGLING (404) — faithful, not a bug.
- Phase 2 FULL cutover DONE 2026-07-12: new `lib/Service/TicketService.php` is the single
  resolver (TYPE_* consts, findByType/save, forces ticketType). **25 PHP + 16 Vue + manifest.json**
  all moved off `request_schema`/`complaint_schema`/`contactmoment_schema` → ticket + ticketType.
  Full unit suite GREEN 1514/1514. Nav = one **Tickets** (/tickets) + TicketDetail; legacy
  /requests|/complaints|/contactmomenten routes retargeted to ticket so deep links still resolve.
  `ticket_schema` app-config key wired via SettingsLoadService SCHEMA_SLUGS.
- Gotchas found + fixed: `ReportingService::fetchContactmomenten()` was a STUB returning [] (the
  contactmomenten KPIs were never wired) → implemented vs ticket; now returns real data
  (period=month → 18). CTI telephony overlay (register.d/70-cti.json) + `convert-to-case`
  x-openregister-handoff lived only on the LEGACY schemas → retargeted onto `ticket` or CTI
  lookups/case-conversion silently break. Removed ticketType's `default:"request"` (it's required —
  a create that forgets it must fail loudly, not silently file a klacht as a request).
  Migration made lossless via a passthrough for unconsumed source fields.
- Also fixed pre-existing: pipelinq's RegisterAnnotationsTest calc-operator allowlist had drifted
  from OR's CalculationAnnotationValidator (missing `round` et al) → leadProduct.total failed.
- Phase 3 RETIREMENT DONE 2026-07-12 (no production existed → clean slate, no soak). All 3 schemas
  DELETED from OR (only `ticket` remains) + their 79 objects; register 30→27 schemas; 7 legacy
  manifest pages deleted (65→58); config keys + MigrateToTicketSupertype repair step retired.
  Suite green 1514/1514. Zero legacy refs anywhere (backend/register/fragments/manifest/vue/portal/DB).
- RETIREMENT GOTCHAS (all real, all fixed):
  * register.d FRAGMENTS overlaid the dying schemas — contactsUid(15), slaStatus(56, request+complaint
    identical → collapsed to one), zgwResourceMappings(80), CTI(70). All retargeted onto `ticket` or
    those features silently break. ALWAYS grep register.d when retiring a schema.
  * `contactmoment` carried x-openregister-archival (VNG retention P2Y) — request/complaint had NONE.
    One schema = one archival block, and the retention condition DSL is SINGLE-comparison (no AND) +
    `default` is REQUIRED. Reconciled with ORDERED first-match rules: ticketType=='request'→P100Y,
    ticketType=='complaint'→P100Y (exempt), outcome rules→P2Y/P1Y, default P2Y (contactmoment).
    ⚠️ SCHEMA_ARCHIVAL_IMMUTABLE is SCHEMA-level → tickets can no longer be hand-deleted (was possible
    for request/complaint). Also why deleting the old cm objects 403'd until I nulled its config.
  * PORTAL LEAK: clientComplaints had NO `fields` projection (safe on the narrow schema). Repointing at
    the supertype would have exposed 34 props to external B2B clients (CTI recording_url, phone numbers,
    notes, assignee). Added a projection. Extended the portaliq contract: collections `filter` +
    create-actions `defaults` (server-stamped) — PortalObjectReader/ContributionController.
  * nc-vue CnInteractionFormWidget had no way to stamp a fixed field → added `content.defaults`
    (spread first, mapped fields win) so a create can set a discriminator.
  * Removed ticketType's `default:"request"` — required + no default = loud failure instead of silently
    filing a klacht as a request.
- DEFERRED: task.requestId rename (61 usages, mostly unrelated `requestId` vars; FK resolves fine
  against ticket UUIDs — cosmetic only).
Related precedent: decidesk unify-decision-supertype (still parked).

Nothing committed/PR'd yet — all LOCAL across 4 repos (nextcloud-vue, openregister, pipelinq, conduction-website).
