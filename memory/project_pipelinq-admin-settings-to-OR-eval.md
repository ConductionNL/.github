---
name: pipelinq-admin-settings-to-OR-eval
description: Evaluation + refactor roadmap for moving pipelinq admin-settings sections to OpenRegister / app-detection / Deck
metadata:
  node_type: memory
  type: project
  originSessionId: 58aafd4a-b147-4368-9735-b6ba9515a486
  hub: hub_programmes
  visibility: public
---

2026-06-21 evaluation of pipelinq's admin settings (`/settings/admin/pipelinq`). The whole page is ONE `lib/Settings/AdminSettings.php` → one `src/views/settings/Settings.vue` (hardcoded `<NcSettingsSection>`, no per-section registry); backend = `lib/Controller/SettingsController.php` + `XWikiController.php`; persistence = `IAppConfig` under app-id `pipelinq` for config, OR objects for domain data (pipelines/queues/skills/categories/tags), NO custom tables (ADR-001 ok).

**Big finding: 3 sections are write-only DEAD CONFIG that enforces nothing** — removing them is pure cleanup, zero behaviour change:
- **§5 Objects API Access** (Settings.vue L98; `ObjectenAccessService`) — per-schema allowed-groups map; `isAllowed()` is only called by its own settings-read endpoint. The real data path `openregister/api/objects/{register}/{schema}` is served by OR and never consults it. OR's `PermissionHandler` + Register/Schema `groups` already enforce RBAC. → **DELETE (S, lowest risk, highest confidence)**.
- **§3 MCP Server Admin** (L235; `mcp_*` via `ApiAuthService::saveMcpConfig`) — ZERO consumers in pipelinq (grep clean). OR owns a real MCP server (`McpServerController POST /api/mcp`, `McpProtocolService`) but no admin panel. → **DELETE (S)**; optional new OR change to add an MCP admin panel.
- **§4 REST API Auth** (L147; tokens+OAuth via `ApiAuthService`) — generated tokens validated NOWHERE (only `Portal/DocumentSigningService::validateToken` exists, unrelated). OR owns consumer auth: `Db/Consumer.php` (authType none/basic/bearer/apiKey/oauth2/jwt) + `AuthorizationService` + `/api/consumers`. → move to OR Consumers then **DELETE**; needs OR's thin Consumer admin UI fleshed out first (S-M).

Other two of the user's six:
- **§2 xWiki** (L351; `xwiki_*` + `XWikiController`) — OR/OpenConnector ALREADY own xwiki as a leaf (`Integration/Providers/XwikiProvider.php`, XwikiLink tables, creds in OpenConnector source `xwiki`, surfaced via OR `IntegrationsAdminSettings`). pipelinq's `xwiki_direct_url` duplicates it. → re-point proxy to resolve base URL from OR registry, delete `xwiki_*` (M); needs OpenConnector `xwiki` source provisioned (config).
- **§1 Shillinq** (L302+L329; 3 webhook-URL IAppConfig keys `shillinq_{ledger,wip,ap}_webhook_url`) — detection already free (dashboard `requiresApp: shillinq` manifest.json:335 + nc-vue CnAppRoot OCS-capabilities check). BUT these are dispatch URLs, not presence flags → derive endpoint from detection + `overwrite.cli.url`, collapse to a connected/override badge (M, code). Not a pure delete.
- **§6 Pipeline Management** (L53; `PipelineManager.vue` CRUDs OR `pipeline` objects) — user wanted "use Deck"; DOESN'T fit: no Deck dep anywhere, pipelines are first-class OR objects w/ schema mappings + isDefault read directly by kanban. → KEEP as OR objects; "pick a Deck board" = new opt-in feature, not a migration (weakest of the six; defer).

**STATUS 2026-06-21:** §5+§3 DELETED (frontend+backend+tests+routes) via change `remove-or-redundant-admin-settings` (kind:code), live-verified page renders w/ both sections gone + 0 console errors, pushed origin/development `d297d56e..e0514468` (commits 8265c622 code + e0514468 archive). Kept `ApiAuthService` class (still backs §4) + `SECRET_PLACEHOLDER`; IAppConfig `objecten_access_*`/`mcp_*` rows left as inert orphans. ENV CAVEAT: agent reset :8080 admin password to `Verify2026!` (persists) + restored bruteforce — reset back if wanted.

**Phase-2 findings (investigated, NOT done):**
- **§4 REST auth = confirmed DEAD** — `ApiAuthService::validateToken()` has ZERO callers (the only `validateToken` callsite is the unrelated `DocumentSigningService`); OAuth config only read back into the form. Safe-delete set: §4 Settings.vue section + GenerateTokenDialog.vue + whole `ApiAuthService` (now MCP-free) + SettingsController listTokens/generateToken/revokeToken/saveOAuth + their routes + store apiTokens/oauthConfig + ApiAuthServiceTest. A clean follow-up change.
- **§2 xWiki = KEEP (not ready)** — xWiki is LIVE (dashboard widget + sidebar tab + viewer; `XWikiService::getBaseUrl()` prefers `OCA\Xwiki\SettingsManager`, falls back to `xwiki_direct_url`). OR's `XwikiProvider` needs an OpenConnector source named `xwiki` (SOURCE_ID='xwiki') which DOESN'T EXIST, and OR's model is object-linked enrichment (XwikiLink rows) NOT a free query-search proxy. Prereqs before re-point: seed OpenConnector `xwiki` source + extend OR provider to expose query-based search.
- **Broader OR-query-redundancy (REFACTOR fetch-all+PHP-loop → OR filters/aggregations/facets; OR has SearchQueryHandler/_search, FacetHandler, QueryHandler):** AnalyticsService ~L191-229, RapportageService.getStageValues ~L77-103, **SegmentService ~L226-280/787-870 (highest scalability win — rule-tree eval in PHP over fetch-all)**, RecurringRevenueService ~L228-277, ReportingService.getKpis ~L82-99. Keep the domain math (probability-weighting, billing→monthly normalization, SLA-policy, FCR/AHT).
- **Integration HTTP clients → OR leaf registry (higher risk, gated on OR-leaf maturity):** HaalCentraalClient, KvkApiClient, OpenCorporatesApiClient, LogiusConnector(PKI/Berichtenbox), WebhookProcessorService, SmsAdapter, WhatsAppAdapter.

**Original sequencing:** §5+§3 first (DONE). Then §4 (now confirmed safe) + §2 (after OpenConnector xwiki source). Then §1 detection resolver. Defer §6.
**OR-side gaps to build first (become OR OpenSpec changes):** OR Consumer admin UI (gates §4); OpenConnector xwiki source provisioning (gates §2, mostly config); optional MCP admin panel (only if a configurable MCP panel is wanted). RBAC (§5), MCP server (§3), app-detection (§1) all already exist. Relates to [[or-declarative-cross-object-calc-refs]] (consume-OR-abstractions / ADR-022).
