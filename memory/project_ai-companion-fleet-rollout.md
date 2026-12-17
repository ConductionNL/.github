---
name: ai-companion-fleet-rollout
description: "2026-05-12 — 8 MVP issues filed + 6 per-app IMcpToolProvider skeleton PRs opened; OR#1466 orchestrator still pre-merge with red PHPUnit."
metadata:
  node_type: memory
  type: project
  originSessionId: fc5c3de6-f965-4d82-8801-9f4d589342d7
  hub: hub_programmes
  visibility: public
---

2026-05-12: fanned the AI Chat Companion ([ADR-034](#)) out to the fleet. See [[ai-chat-companion-end-to-end]] for the proven decidesk pilot, [[ai-companion-fleet-rollout]] is the rollout state.

**MVP issues filed (one per app, "implement the IMcpToolProvider MVP"):** pipelinq#342, procest#416, decidesk#181 (expand the pilot 5), opencatalogi#550, scholiq#36, openbuilt#13, openregister#1488 (expand built-ins), nextcloud-app-template#30 (ship a template example). All reference ADR-034 + ADR-035 + the decidesk `DecideskToolProvider` exemplar.

**Per-app skeleton PRs opened (2 read-only tools each, stub interface, DI alias `OCA\OpenRegister\Mcp\IMcpToolProvider::{appId}`, unit test of the catalogue):**
- procest#418 — `procest.listProcesses`, `procest.getProcessDetails`
- opencatalogi#551 — `opencatalogi.searchCatalog`, `opencatalogi.getPublication`
- pipelinq#343 — `pipelinq.listRequests`, `pipelinq.getRequest`
- openbuilt#14 — `openbuilt.listApps`, `openbuilt.getAppManifest`
- scholiq#39 — `scholiq.listCourses`, `scholiq.getCourseDetails` (privacy: only non-PII course tools in MVP)
- nextcloud-app-template#31 — `app-template.ping`, `app-template.describeApp` (heavily-commented copy-me example) — `Closes #30`

**Why:** ADR-035 makes a per-app provider the fleet expectation; this seeds every app with a working skeleton + an issue tracking the full tool set.

**How to apply / gotchas:**
- The real `OCA\OpenRegister\Mcp\IMcpToolProvider` interface lives in OR PR #1466 (not merged). Until then apps ship `tests/Stubs/Mcp/IMcpToolProvider.php` (copied from decidesk; `interface_exists` guard) + `autoload-dev` PSR-4 `OCA\OpenRegister\` → `tests/Stubs/` in composer.json + load it from `tests/bootstrap*.php` + suppress `UndefinedClass` for it in psalm/phpstan config. So those skeleton PRs depend on #1466 landing.
- Widget mount: `CnAppRoot` (from `@conduction/nextcloud-vue`) auto-renders `<CnAiCompanion />`. `CnAiCompanion` isn't in any *published* nc-vue release yet (it's on the `beta` branch, future `beta.31`); apps tracking `^1.0.0-beta.x` pick it up automatically when `beta.31` ships. opencatalogi pins old `^0.1.0-beta.18` + has no `CnAppRoot` → its widget mount is deferred to a separate modernisation task. openbuilt/scholiq got a dep bump to `beta.31`/`beta.30`.
- Provider auth design (copy decidesk): `invokeTool()` validates args → runs per-object/per-schema authorisation BEFORE business logic (no unconditional `return true`, no `catch(\Throwable)` swallowing the verdict) → delegates to existing services → returns `['error' => ['code'=>..., 'message'=>...]]` on any failure → NEVER throws. Tool ids namespaced `{appId}.{toolName}`.

**OR PR #1466 (`ai-chat-companion-orchestrator`) state as of 2026-05-12:** phpcs/eslint/composer-license green; merged `development` in (resolved 7 docblock/license conflicts taking dev's side); PHPUnit still red — ~112 errors + 1 failure. Of those: **63 are `McpToolsServiceTest`** (the service was refactored to `(array $providers, LoggerInterface)` provider-aggregator; the old 63-test suite that tested the inline registers/schemas/objects logic still constructs the old signature — needs rewriting/relocating to the new `lib/Mcp/BuiltIn/*ToolProvider` classes; this is PR-scope cleanup the author didn't do). The other ~50 (`ReferentialIntegrityServiceTest`, `RelationHandlerTest`, `TmloExportTest`, etc.) are pre-existing on `development`'s own CI (dev baseline ≈80 errors + 4 failures). Already fixed in #1466: AuditTrailControllerTest (constructor +2 args), ObjectServiceTest/DeepTest (`setSchema` rethrows `DoesNotExistException` by design), PermissionHandlerCacheTest (match-rule schemas bypass the cache → 4 delegations not 2).
