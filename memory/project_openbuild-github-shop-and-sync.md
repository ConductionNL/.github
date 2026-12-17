---
name: openbuild-github-shop-and-sync
description: "OpenBuild GitHub shop + publish/pull round-trip — built, live-verified with a real PAT, 3 PRs open to development (2026-07-09)"
metadata:
  node_type: memory
  type: project
  originSessionId: 56daf4d2-e729-448b-b8bc-7a43ddcb6a9d
  hub: hub_programmes
  visibility: public
---

OpenBuild can now read its shop from GitHub and publish/pull apps to/from GitHub repos, with the PAT held in Doriath custody and every call routed through the OpenRegister credential broker (secret never reaches OpenBuild). Built + live-verified end-to-end 2026-07-09 against a real GitHub PAT (`rubenvdlinde`, credential "OpenBuild app deployment", allowedApps=[openbuild]).

**Repo format** (round-trippable): `openbuild-app.json` (metadata + credentials[]) + `manifest.json` + `schemas/*.json` + README, discovered by GitHub topic `openbuild-app`. `AppRepoSerializer`/`AppRepoParser` (strict all-or-nothing).

**Flows verified live (via API + UI):**
- Publish (`POST …/applications/{slug}/github/push`): serialize → create repo (PUBLIC by default — `"private": false`, overridable `visibility` param; a private repo is invisible to anonymous shop search) → set topic → Git Data API blob→tree→commit→`PATCH refs`. Repo + contents + topic confirmed.
- Shop search (`GET …/shop/github/search`): anonymous by default; **broker-upgrade** when a `credentialId` is passed (sees private repos). Card built from `openbuild-app.json`.
- Install (`POST …/shop/github/install`): parse → `ApplicationsController::installFromTemplateArray` seam → new app.
- Pull (`POST …/applications/{slug}/github/pull`): new **draft** ApplicationVersion in an isolated register — production never touched.
- Status/link, owner-RBAC (403 on non-owned, no admin bypass), secret-never-leaks all confirmed.
- Frontend: GitHub source tab in the template gallery (+ install dialog); GitHub section in app-detail **Actions menu** → `GitHubSyncModal` (credential picker, Link/Publish/Pull, feature-detected).

**In-process broker call pattern (the seam the feature uses):**
`\OCP\Server::get(\OCA\OpenRegister\Service\Credential\CredentialBrokerService::class)->request($credentialId,'openbuild',$method,$path,$headers,$body,$actingUserId)` → `['status','headers','body']`; lazy-resolve (`class_exists`+`Server::get`). Pass `actingUserId` for the owner-guard on session/background calls. Returns the secret NEVER.

**PRs open to `development`** (Codeberg, 2026-07-09): openbuild#122 (backend+frontend), openregister#328 (6 widened github allowRules, catalogue v1.2.0 — search/user/user-repos/orgs-repos/git-refs PATCH/topics PUT), portaliq#35 (NC34 registerRepairStep fix). openbuild#122 depends on openregister#328.

**GOTCHA — stub-vs-real signatures:** OpenBuild bundles an OpenRegister stub (`tests/stubs/openregister-stubs.php`, loaded by `tests/bootstrap-unit.php`; also the `autoload-dev` `OCA\OpenRegister\ => tests/Stubs/` map). Code written against the stub passed `composer check:strict`/psalm but 404'd at runtime because real `ObjectService::searchObjects` has NO `register:`/`schema:` params (use `searchObjectsBySlug(registerSlug, schemaSlug, filters)` or the `@self`-embedded numeric-id `query`, like `ApplicationsController::listMine`). FIXED the stub signatures to match real OR so this class of bug now fails static analysis. Always verify OR calls against the real `openregister/lib/Service/ObjectService.php`, not the stub. [[openbuild-deploy-path-and-cachebust]] (openbuild is NOT bind-mounted — deploy lib/js via the tar route + restart for opcache; `js/` is gitignored). [[credential-broker]] [[apphost-blank-settings-nc34-load-order]].

Left on the dev instance: real repos `rubenvdlinde/openbuild-pet-store` (private) + `openbuild-mcp-demo` (public, shows in shop). Session-broker route gap noted: deployed OR has `CredentialController::sessionBrokerRequest` but NO route (`session-request` 404s) — in-process path unaffected.

**Follow-up 2026-07-09 (PR openbuild#126 MERGED to development):** store made **GitHub-only** (TemplateGallery drops Local + Registry tabs; "App store" lists only topic:openbuild-app repos). Added `TemplateRepoSerializer` (seeded application-template → openbuild-app repo files, byte-identical to AppRepoSerializer so AppRepoParser round-trips) + `GitHubAppSyncService::publishTemplate()` (create+commit extracted from push() into shared helpers) + occ command `openbuild:templates:publish --credential=<uuid> [--org] [--user] [--slug] [--visibility] [--dry-run]`. LIVE-verified: command published incident-reporter → public openbuild-app repo, shows in the GitHub-only store. GOTCHA: install-from-template creates an app with NO ApplicationVersion → the app-push path 404s version_not_found (why publishTemplate serializes the template directly, not install-then-push). **BLOCKED:** seeding built-ins to ConductionNL org → GitHub 403 "need admin access to the organization" (rubenvdlinde token lacks ConductionNL repo-create). Awaiting org-access grant, then run the command with --org=ConductionNL. 7 seeded templates: crm-starter, documentregister, aanvragenportaal, permit-tracker, stakeholder-consultation, employee-onboarding, incident-reporter.

Migration tracked in **issue openbuild#127** (publish built-ins to ConductionNL once the token has org repo-create rights). Merged #126 needed a fast-forward merge (not force-push — blocked by block-fleet-force-push.sh): worktree at branch tip → merge development → resolve TemplateGallery (only conflict) → push FF. Force-push is hook-blocked even in the main session; always fetch+merge+FF.
