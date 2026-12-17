---
name: integration-registry-end-to-end
description: Pluggable integration registry (ADR-019) demonstrated end-to-end via decidesk; PRs + the OpenConnector blocker
metadata:
  node_type: memory
  type: project
  originSessionId: e0fb271d-b87d-4050-93a7-26db7b579432
  hub: hub_programmes
  visibility: public
---

The pluggable integration registry (openregister #1307 umbrella + #1326 xWiki leaf, ADR-019) is feature-complete and proven end-to-end as of 2026-05-12.

**Stack of open PRs** (stacked, merge in order):
- nextcloud-vue: #202 (registry) → #204 (widgets) → #209 (surfaces) → #210 (builtins) → (#211 CI gate, #213 xWiki tab/card) → #218 (CnDetailPage manifest `sidebar.useRegistry`). All CI-green. A follow-up fix landed on #218's branch: CnXwikiTab now reads the 503 cause from `details.cause` (was `details.reason`).
- openregister: #1490 (registry docs/CI/scaffold), #1493 (XwikiProvider). Backend providers + OCS capabilities + admin Integrations page + xWiki provider.
- hydra: #268 (ADR-019 refresh + gate-15 `integration-parity` in run-hydra-gates.sh).
- decidesk: **draft** PR #184 (`feature/integration-registry-sidebar`) — `MeetingIntegrations.vue` custom view at `/meetings/:id/integrations`, a CnDetailPage with `sidebar.useRegistry: true`; main.js installs the registry + builtins + xwiki leaf; App.vue's #sidebar slot binds `:use-registry`/`:exclude-integrations`. Draft because it needs a nc-vue beta with the registry.

**Live demo state** (dev container): openregister backend is overlaid on the host `openregister/` checkout (shared submodule on `integration/scholiq-deps-all`) — `appinfo/{info.xml,routes.php}` + `lib/AppInfo/Application.php` modified, plus `lib/Controller/{Integrations,ObjectIntegrations}Controller.php`, `lib/Settings/IntegrationsAdminSettings.php`, `lib/Repair/LogDanglingLinkedTypes.php`, `lib/Exception/{ProviderUnavailable,NotImplemented}Exception.php`, `templates/settings/integrations-admin.php` added. **This overlay must be reverted when done** (parallel-agent safety) — `git checkout -- appinfo/info.xml appinfo/routes.php lib/AppInfo/Application.php` + `rm` the added files; leave `lib/Service/Integration/`, `lib/Capabilities/IntegrationsCapability.php`, `tests/Unit/Service/Integration/` (pre-existing untracked). decidesk in the container has a bundle built against `/tmp/wt-ncv-integration-registry/src` (NOT bind-mounted; deployed via `docker cp` into `js/`).

**Full E2E with real xWiki data is now WORKING** (2026-05-12, second pass). Fixes that got it there:
- **openconnector PR #756** (`fix/755-sourcemapper-find-string-lookup`): `SourceMapper::find()` (+ MappingMapper/RuleMapper/JobMapper/EndpointMapper) crashed on non-numeric string lookups on Postgres (`invalid input syntax for type bigint`); dropped the `eq('id', stringParam)` from the non-numeric branch. Fixes openconnector#755.
- **openregister #1326** follow-ups: `ExternalIntegrationRouter::decodeResponse()` now unwraps the OpenConnector CallLog's `getResponse()['body']` (base64-decoding when needed) instead of serialising the whole CallLog — before this the provider only ever saw CallLog metadata so `list()` returned `[]`. `assertUpstreamOk()` turns a >=400 upstream status into `ProviderUnavailableException` (401/403 → new `CAUSE_PROVIDER_AUTH`). `XwikiProvider` now sends `Accept: application/json` on every call (XWiki REST negotiates XML by default) and `normalizeList()` recognises XWiki's `pageSummaries`/`searchResults` envelopes (+ a `links`-based `url` fallback).
- **nextcloud-vue #218** follow-ups: `CnXwikiTab.degradedMessage()` reads the 503 cause from `details.cause` (was `details.reason`); `CnXwikiTab`/`CnXwikiCard` accept the `{items:[...]}` list envelope (`ObjectIntegrationsController` shape) not just `{results:[...]}`.

Container setup for the demo: OpenConnector source id 1, name/slug `xwiki` (NB: had to `UPDATE oc_openconnector_sources SET slug='xwiki'` — the create-API left `slug` NULL), `auth='basic'`, `username/password = superadmin/system`, `location = http://openregister-xwiki:8080/rest/wikis/xwiki/spaces/Sandbox/pages`. The xWiki `Sandbox.IntegrationTest` page (title "Integration Test Page") was already there. Verified: decidesk `/meetings/:id/integrations` → registry-mode sidebar → Articles tab shows the linked page with breadcrumb "Sandbox" and a working link to `…/bin/view/Sandbox/IntegrationTest`.

**Container overlays that must be reverted when done**: (a) openregister host checkout — `appinfo/{info.xml,routes.php}` + `lib/AppInfo/Application.php` modified + the Integrations*Controller / IntegrationsAdminSettings / LogDanglingLinkedTypes / ProviderUnavailable+NotImplementedException / integrations-admin.php added + `lib/Service/Integration/`, `lib/Capabilities/IntegrationsCapability.php`, `tests/Unit/Service/Integration/` (these last three are pre-existing untracked — leave them, but the `XwikiProvider.php`/`ExternalIntegrationRouter.php` inside have my live edits); (b) openconnector in the container (`/var/www/html/custom_apps/openconnector/lib/Db/SourceMapper.php` patched in place — it's a copy in the `custom_apps` blob mount, not bind-mounted from `apps-extra/`); (c) the `oc_openconnector_sources` row id 1. decidesk's bundle reverts on the next normal deploy (not bind-mounted).

Related: [[ai-chat-companion-end-to-end]] (same kind of cross-repo chain demo).
