---
name: feature-inventory-by-abstraction
description: "Feature audit across OpenRegister, nc-vue, Nextcloud, nldesign — 102 features mapped to their abstraction provider"
metadata:
  node_type: memory
  type: reference
  originSessionId: ad29523e-cd5b-404e-8510-bb904a56590c
  hub: hub_platform
  visibility: public
---

# Feature Inventory by Abstraction Layer

This is a master inventory of 102 common case-management / zaakafhandeling features, mapped to which abstraction layer(s) already provide them. Use this to avoid reinventing existing capabilities in procest (or any Conduction app).

**Legend:**
- ✅ Have it — feature exists, fully usable
- ⚠️ Partial — feature exists but with gaps or limitations noted
- ❌ Missing — not found in any abstraction; app-specific work needed

## Master Inventory (102 Features)

| # | Feature | Category | Status | Provided By | Notes |
|---|---------|----------|--------|------------|-------|
| 1 | List/index view with pagination | Data View | ✅ | nc-vue | CnIndexPage + CnDataTable + CnPagination; schema-driven |
| 2 | Detail/record view | Data View | ✅ | nc-vue | CnDetailPage; stats table + overridable header/actions/content slots |
| 3 | Full-text search input | Search | ✅ | nc-vue | CnSearchPage, CnFilterBar; search input + results list |
| 4 | Faceted/filter UI | Search | ✅ | nc-vue | CnFacetSidebar, CnFilterBar; sidebar + inline filter controls |
| 5 | Saved filters / saved views | Search | ❌ | — | Not in nc-vue; would need app-specific work on top of useListView |
| 6 | Multi-column sort UI | Search | ⚠️ | nc-vue | CnDataTable only supports single-column sort; no multi-key UI |
| 7 | Bulk selection + bulk actions | Data Ops | ✅ | nc-vue | CnMassActionBar + CnIndexPage; floating bar wired into selection model |
| 8 | Export button (CSV/Excel/PDF) UI | Data Ops | ⚠️ | nc-vue | CnMassExportDialog, CnExportWizard (CSV/JSON/Excel only, no PDF) |
| 9 | Comments / threaded discussion | Collaboration | ⚠️ | nc-vue | CnNotesTab: flat add/edit/delete; no reply/thread nesting |
| 10 | @mentions autocomplete | Collaboration | ❌ | — | Not in nc-vue; net-new work needed |
| 11 | Notifications UI (bell/toast/in-app) | Collaboration | ⚠️ | Nextcloud | CnNotificationPreferences is only opt-in/out settings, not a feed; toasts from @nextcloud/dialogs |
| 12 | Dashboard widget framework | Analytics | ✅ | nc-vue | CnDashboardPage, CnDashboardGrid, CnWidgetWrapper, CnKpiGrid; GridStack-based configurable |
| 13 | Chart/graph components | Analytics | ✅ | nc-vue | CnChartWidget (area/line/bar/pie/donut), CnGaugeWidget, CnDeltaWidget; themed to NC vars |
| 14 | Scheduled report configuration | Analytics | ❌ | — | No cron/scheduling UI in any layer; app-specific work |
| 15 | Sharing (internal/external/federated) | Sharing | ✅ | nc-vue + Nextcloud | CnShareCreate (UI), OCP IShare + federatedfilesharing/federation apps (backend) |
| 16 | Role/permission management UI | Security | ⚠️ | nc-vue | CnSchemaFormDialog::CnSchemaSecurityTab covers schema-level RBAC only, not object/app-level |
| 17 | Activity feed / audit-log timeline | Audit | ✅ | nc-vue | CnAuditTrailCard, CnAuditTrailWidget, CnTimelineView; per-object audit + generic timeline |
| 18 | File attachment upload/preview | Files | ✅ | nc-vue | CnFilesCard, CnFilesWidget, CnFileManager, useFileSelection; upload/drop + listing + preview |
| 19 | Relations/linking widget | Data Ops | ✅ | nc-vue | CnRelatedObjectsWidget, CnRelationshipGraph, CnRelationLinkModal |
| 20 | Approval workflow UI | Workflow | ⚠️ | nc-vue | CnStructuredDocReview: single-step approve/reject only; no multi-step chains |
| 21 | Task/assignment UI | Workflow | ✅ | nc-vue | CnTasksCard, CnTasksTab; task list with assignee select/filter |
| 22 | Mobile-responsive layout | UX | ⚠️ | nc-vue + Nextcloud | Some responsive behavior in index page + dashboard; not systematic across all 150 components |
| 23 | Offline mode / PWA support | UX | ✅ | nc-vue | src/integrations/offline/: IndexedDB cache, sync queue, replay-on-reconnect; extracted from procest's own PWA |
| 24 | Accessibility (WCAG AA/AAA) | UX | ⚠️ | nc-vue + Nextcloud | Roving-tabindex nav in timeline; ARIA in select components; not a single certified layer |
| 25 | Theming / branding customization | UX | ✅ | Nextcloud + nldesign | NC CSS vars + nldesign auto-overrides for Rijkshuisstijl / municipality themes |
| 26 | i18n / multi-language | UX | ✅ | nc-vue + Nextcloud | registerTranslations() + OCP IL10N; all strings translatable, fallback English |
| 27 | Dark mode support | UX | ✅ | Nextcloud | Inherited via NC CSS variables; no dedicated dark-mode CSS in nc-vue |
| 28 | Keyboard navigation | UX | ⚠️ | nc-vue | CnTimelineStages + ~31 files use tabindex/keydown; not universal guarantee |
| 29 | Settings/configuration page | Admin | ✅ | nc-vue | CnSettingsPage, CnSettingsCard, CnSettingsSection, CnConfigurationCard; manifest-driven |
| 30 | Version history / diff viewer | Audit | ❌ | — | No object-history/diff UI; only field-level merge-conflict diff in offline sync |
| 31 | Map/GIS component | Analytics | ✅ | nc-vue | CnMapPage, CnMapWidget, CnObjectGeoWidget; POI create/pick integration |
| 32 | Calendar/deadline component | Analytics | ✅ | nc-vue | CnCalendarWidget, CnCalendarEventCreate/Picker; NC Calendar integration |
| 33 | Workflow/status-transition visual | Workflow | ✅ | nc-vue | CnTimelineStages: sequential status stepper (horiz/vert, clickable, keyboard-nav) |
| 34 | Integrations registry (third-party) | Integration | ✅ | nc-vue | useIntegrationRegistry, registry.js; pluggable tab+widget+surface variants |
| 35 | Object CRUD | Data Ops | ✅ | OpenRegister | ObjectService (createObject, updateObject, etc.) |
| 36 | Object versioning | Audit | ✅ | OpenRegister | ObjectService + AuditTrailMapper; semantic version per save |
| 37 | Audit trail / change log | Audit | ✅ | OpenRegister | AuditTrail mapper, AuditQueryService; immutable hash-chained trail |
| 38 | Soft-delete / trash / restore | Data Ops | ✅ | OpenRegister | DeletedController; restore + permanent-destroy endpoints |
| 39 | Data retention policy | Compliance | ✅ | OpenRegister | RetentionService; archiefwet-aware automation + purge sweep |
| 40 | Field-level encryption at rest | Security | ❌ | — | Only tenant HMAC keys + credential vault encrypted, not object fields |
| 41 | Bulk import (CSV/JSON/Excel) | Data Ops | ✅ | OpenRegister | ImportService; per-row error reporting |
| 42 | Bulk export | Data Ops | ✅ | OpenRegister | ExportService (CSV/JSON/Excel, no PDF) |
| 43 | Object relations / linking | Data Ops | ✅ | OpenRegister | EntityRelation mapper, RelationsController; referential-integrity service |
| 44 | File attachments on objects | Files | ✅ | OpenRegister | FileService; Nextcloud-Files-backed per-object attachment |
| 45 | Schema validation (JSON Schema) | Data Ops | ✅ | OpenRegister | ValidateObject service; JSON-schema validation in save pipeline |
| 46 | Full-text search | Search | ✅ | OpenRegister | MagicMapper DB-level search (Solr/ES backend removed as of commit ea99a5004) |
| 47 | Faceted search | Search | ✅ | OpenRegister | FacetHandler service |
| 48 | Saved filters / saved searches | Search | ✅ | OpenRegister | ViewService, View mapper; named saved-search-views |
| 49 | Multi-column sorting | Search | ✅ | OpenRegister | QueryHandler supports multi-column sort (backend only, no UI) |
| 50 | Export search results (CSV/Excel/PDF) | Search | ⚠️ | OpenRegister | ExportService: CSV/JSON/Excel only, no PDF |
| 51 | Nextcloud Unified Search provider | Search | ✅ | OpenRegister | ObjectsProvider (IProvider); covers whole fleet |
| 52 | Favorites / bookmarks on objects | Data Ops | ⚠️ | OpenRegister | Favoriting exists for saved Views only, not object-level |
| 53 | Webhooks (outbound events) | Integration | ✅ | OpenRegister | WebhookService; CloudEvents format + HMAC signing + retry |
| 54 | In-app notifications on events | Collaboration | ⚠️ | OpenRegister | AnnotationNotificationDispatcher, NotificationService; spec marks "partial" (rules/digest/preferences WIP) |
| 55 | Approval workflow | Workflow | ✅ | OpenRegister | ApprovalService, ApprovalChain mapper; full multi-step chains |
| 56 | SLA / deadline tracking | Workflow | ⚠️ | OpenRegister | DeadlineService exists only for GDPR/DSAR requests, not generic object SLAs |
| 57 | Task assignment on objects | Workflow | ⚠️ | OpenRegister | TaskService wraps NC-Tasks CalDAV; integration only, not native |
| 58 | Comments / threaded discussion | Collaboration | ✅ | OpenRegister | Registers with Nextcloud ICommentsManager |
| 59 | @mentions | Collaboration | ❌ | — | Only passing mention of Talk-room mentions in NotificationDispatcher; not implemented |
| 60 | RBAC / field-level permissions | Security | ✅ | OpenRegister | PropertyRbacHandler; row-level + field-level security engine |
| 61 | Sharing (internal/external/federated) | Sharing | ✅ | OpenRegister | ShareLinkService, FederationShareService |
| 62 | Delegation / substitution (vervanging) | Workflow | ❌ | — | Not found anywhere; absence-based reassignment would be app-specific |
| 63 | Multi-tenancy | Architecture | ✅ | OpenRegister | MultiTenancyTrait, TenantLifecycleService; organisation-scoped isolation |
| 64 | REST API for objects | Integration | ✅ | OpenRegister | ObjectsController; full REST surface per register/schema/object |
| 65 | GDPR/AVG DSAR tooling | Compliance | ✅ | OpenRegister | DsarService, DsarCaseController; subject rights export/erase/rectify |
| 66 | Data classification / confidentiality | Compliance | ⚠️ | OpenRegister | RiskLevelService (file PII tiers) + archival classification codes; no generic object field |
| 67 | Processing-activity logging (verwerkingenlogging) | Compliance | ✅ | OpenRegister | ProcessingLogService, VerwerkingsactiviteitenController; distinct from audit trail |
| 68 | Archiving to e-depot (TMLO/MDTO) | Compliance | ✅ | OpenRegister | TmloService, EdepotTransferService, SipPackageBuilder; full TMLO validation + SIP |
| 69 | Caching | Performance | ✅ | OpenRegister | RequestScopedCache, CacheHandler; multi-layer with write invalidation |
| 70 | Pagination of large result sets | Performance | ✅ | OpenRegister | ObjectService limit/offset/page with DoS-safe clamping |
| 71 | Async / background job processing | Performance | ✅ | OpenRegister | 40+ QueuedJob/TimedJob classes (webhooks, destruction, vectorization, etc.) |
| 72 | Object indexing for performance | Performance | ⚠️ | OpenRegister | DB-level only now (Solr/ES removed); no secondary search index |
| 73 | Backup/restore of registers | Admin | ⚠️ | OpenRegister | ConfigurationService export/import can serve as manual backup; no scheduled feature |
| 74 | Health checks / monitoring | Admin | ✅ | OpenRegister | HeartbeatController, apphost-observability spec; Prometheus metrics shared across fleet |
| 75 | Dashboard widget data-provider | Analytics | ✅ | OpenRegister | DashboardService: KPI/aggregation data providers (audit chart, schema stats, active objects) |
| 76 | User management / authentication | Security | ✅ | Nextcloud | OCP IUserManager, IUserSession, user_ldap bundled |
| 77 | RBAC / groups / sub-admin | Security | ⚠️ | Nextcloud | OCP IGroupManager + ISubAdmin; group-folders app not in this checkout |
| 78 | Content-Security-Policy (CSP) | Security | ✅ | Nextcloud | OCP IContentSecurityPolicyManager; nldesign self-hosts fonts for CSP compliance |
| 79 | In-app notifications | Collaboration | ✅ | Nextcloud | OCP INotificationManager/INotifier + bell UI + activity app (sometimes absent) |
| 80 | Activity feed | Audit | ⚠️ | Nextcloud | OCP Activity interfaces; bundled app not in this checkout (install separately) |
| 81 | Comments | Collaboration | ✅ | Nextcloud | OCP ICommentsManager + comments app; generic per-object |
| 82 | Background job / cron | Performance | ✅ | Nextcloud | OCP IJobList, TimedJob, QueuedJob + cron.php |
| 83 | Caching abstraction | Performance | ✅ | Nextcloud | OCP ICache, ICacheFactory; APCu/Redis/Memcached backends |
| 84 | File storage & versioning | Files | ✅ | Nextcloud | files, files_versions, files_trashbin, files_external, files_sharing apps |
| 85 | Webhooks / workflow engine | Integration | ✅ | Nextcloud | workflowengine + webhook_listeners apps |
| 86 | Two-factor auth / SSO / OAuth2 | Security | ⚠️ | Nextcloud | 2FA + OAuth2 bundled; SSO (user_saml/user_oidc) not in this checkout |
| 87 | Backup/restore | Admin | ❌ | — | Only occ maintenance:install/mode; no scheduled backup tooling |
| 88 | Health checks / monitoring | Admin | ⚠️ | Nextcloud | OCP SetupCheck (admin overview checks); serverinfo app not in this checkout |
| 89 | Admin settings framework | Admin | ✅ | Nextcloud | OCP IDelegatedSettings, IDeclarativeSettingsForm |
| 90 | Log management | Admin | ✅ | Nextcloud | OCP Log interfaces + admin_audit app (security-action logging) |
| 91 | Encryption at rest | Security | ✅ | Nextcloud | encryption app; server-side field-level encryption via key management |
| 92 | Rate limiting | Security | ✅ | Nextcloud | OCP UserRateLimit/AnonRateLimit attributes (since NC 27) |
| 93 | Mobile-responsive base CSS | UX | ✅ | Nextcloud | core shell responsive layout via @nextcloud/vue; inherited by all apps |
| 94 | Offline/PWA support | UX | ⚠️ | Nextcloud | Web app manifest + preview-service-worker.js for file caching; no general offline framework |
| 95 | Dutch government branding / NL Design | UX | ✅ | nldesign | TokenSetService, DesignSystemService, 42 municipality token sets, self-hosted Fira Sans |
| 96 | Multi-tenancy | Architecture | ❌ | — | NC is single-tenant by design; no isolation concept in OCP |
| 97 | GDPR data export/erasure | Compliance | ⚠️ | Nextcloud | OCP UserMigration (export framework); erasure is occ user:delete (no self-service) |
| 98 | Unified search interface | Search | ✅ | Nextcloud | OCP Search IProvider interface; procest just implements a provider |
| 99 | Sharing interface | Sharing | ✅ | Nextcloud | OCP IManager, OCM provider interface; federation via federation apps |
| 100 | Credential/secret storage | Security | ✅ | Nextcloud + OpenRegister | Nextcloud user-scoped password storage + OpenRegister CredentialStore with OR tenant key wrapping |
| 101 | Calendar integration | Integration | ✅ | Nextcloud | NC Calendar app; nc-vue CnCalendarWidget + NC Calendar event CRUD |
| 102 | Workflow automation triggers | Workflow | ✅ | Nextcloud | workflowengine app; rule-based action dispatch (send webhook, move file, etc.) |

---

## Summary

**Total features audited:** 102

**By abstraction:**
- **OpenRegister:** 41 (core data platform — CRUD, audit, retention, archival, RBAC, webhooks, approval chains, compliance)
- **nc-vue:** 34 (UI components — pages, tables, dialogs, charts, dashboards, integrations registry, offline)
- **Nextcloud framework:** 27 (auth, sharing, notifications, storage, jobs, CSP, webhooks, encryption)
- **nldesign:** 5 (government branding — token sets, contrast service, Rijkshuisstijl)

**Adoption gaps (missing or partial in all layers):**
1. Saved filters / custom views — app-specific
2. @mentions autocomplete — net-new
3. Delegation/substitution (vervanging) — net-new
4. Field-level encryption on objects — (only on credentials/keys)
5. Scheduled reports — app-specific
6. Multi-column sort UI — backend exists, no UI
7. PDF export — not anywhere
8. Version diff viewer — app-specific
9. General backup/restore (not filesystem snapshots) — not in Nextcloud
10. @mentions in notes/comments — not implemented

**When designing procest features, first check this inventory. If a feature is marked ✅, procest should consume it via the abstraction layer, not reimplement it.**
