---
name: app-versions-fixture-forge-and-3-install-bugs
description: "app-versions: a fixture-forge e2e harness caught 3 install/security bugs no unit test or UI check had — incl. OC_App::setAppTypes removed = EVERY install crashed on NC34"
metadata:
  node_type: memory
  type: reference
  originSessionId: 2ea3af86-c541-4be0-b92f-4cd9176f521b
  modified: 2026-07-25T19:48:44.128Z
  hub: hub_gates-tests-e2e-and-coverage
  visibility: public
---

🔥🔥 **Driving a REAL forge install end-to-end (not mocked) is the only thing that
found these — because nothing before had ever completed a full install to
finalize on NC 34.** app-versions PR#111.

## The 4 bugs (all latent behind green e2e + green unit tests) — PR#111 (1-3), #112 (4)
1. **`OC_App::setAppTypes()` removed in NC 34 → EVERY install crashed** in the
   shared `InstallFinalizer` (both App Store signed path AND forge path). Fix:
   replicate the `types` app-config write via public API (`AppManager` still
   reads `getAppConfig()->getValues(false,'types')`; `files`/`dav` store
   `types=filesystem`). See [[nc-l10n-placeholder-params-and-fake-drift]]
   — same "removed core API" family.
2. **Finalize caught `Exception`, the fatal was an `Error`** → restore/
   installed-but-broken path bypassed, app left half-swapped. Catch `\Throwable`.
3. **TOFU sha-pinning bypassed by explicit `--source`/API `source` override** —
   override built a fresh binding with no recorded digests, so a rewritten
   release reinstalled via one-off override skipped enforcement (security). Fix:
   `resolveBinding` carries stored digests when the override id == stored id.
4. 🔥 **`GET /api/pats` + PatResolver 500 the moment ANY token exists.**
   `shared_with_admins` column was `notnull=>false` with NO default; NC's QBMapper
   **omits a field from INSERT when it equals the entity default** (`false`), so
   every PAT row stored **NULL** there → reading it fatals (`Pat::$sharedWithAdmins`
   is a non-nullable `bool`). Breaks the ENTIRE PAT feature on every DB; latent
   because no test created-then-read a PAT live. Fix: migration V1004 backfills
   NULL→false + sets DB `default false`+NOT NULL. 🔑 the QBMapper-omits-default
   trap is general — any typed non-null entity prop whose column lacks a DB default
   can end up NULL and crash on read.

Every one caught ONLY by driving real flows with real persisted data through the
fixture; each sat behind a fully-green unit suite. Same lesson as
[[nc-l10n-placeholder-params-and-fake-drift]] and
[[appstore-catalog-30mb-and-appconfig-blob-trap]].

## The fixture forge (the enabling harness) — `tests/e2e/fixtures/forge/`
A Forgejo/Gitea-shaped Node HTTP double: serves `/api/v1/repos/{o}/{r}/releases`
(+ `security-advisories`, `/user`), static app tarballs from `artifacts/`, and a
`/control/*` plane to rewrite/delete assets and force 404/429. Two product seams
made it bindable (both default to public host → prod unchanged):
- `ForgeRegistry` reads `forge.{id}.{api_base,web_base}` app config (also = GHE /
  self-hosted Forgejo support).
- 🔑 the 4 forge/PAT fetches HARDCODED `allow_local_address=>false`; changed to
  read NC's `allow_local_remote_servers` system switch. Without this a local/
  docker-network fixture is UNREACHABLE (SSRF guard blocks RFC1918/loopback).
- download URL comes FROM the release JSON (`browser_download_url`) → fixture
  fully controls it. Tarball must be single-root `{appid}/appinfo/info.xml`.

## Gotchas that ate hours
- 🔥 **Web-triggered install `opcache_reset()` under mod_php 503s the instance
  persistently** (opcache poisoned; needs container restart). `opcache.enable_cli
  =Off` so **drive install tests via `occ`, not the HTTP API.** Both call the same
  `InstallerService`.
- 🔥 **App migrations don't run on a redeployed app that NC thinks is
  "installed"** → `oc_app_versions_pats` missing → every PAT-querying web path
  500s. Force via: set `installed_version` low + `occ upgrade` (then restart to
  clear opcache).
- 🔥 **Reinstalling the SAME version is a no-op** (`updateType:none`, no
  re-download) → TOFU/tamper tests must move away then back.
- 🔥 **Recorded sha map lives in the binding config and LEAKS across tests** →
  reset it (rebind clean) in `beforeEach`, or a tampered digest recorded earlier
  makes a later tamper "match".
- 🔥 `docker cp $W/lib ct:/…/app/` unpacks lib's CONTENTS to app root (no `lib/`
  wrapper) → autoload dead. Deploy the whole app tree, not sub-dirs.
- first-run wizard modal re-enables after `occ upgrade` → intercepts clicks;
  `occ app:disable firstrunwizard` before each run.

## Coverage state — gate-19 100% reached (PR#112, 2026-07-25)
**219/219 scenarios annotated** — ~120 driven by real `@e2e` tests, ~99
reason-bearing `@e2e exclude`. NO blanket exclusions; every exclude is a
specific true not-e2e reason (TimedJob behaviour, fault injection, real-external
deps like GitHub scope headers / private repos / unreachable App Store,
multi-admin ownership, internal invariants — all unit/vitest-covered). 86
Playwright specs across 13 files; installs via `occ`, fixture control plane
rewrites/deletes assets + serves advisories + rejects a revoked token. 🔧
reusable scratchpad scripts: `tag.py` (idempotent `@e2e <file>` / `@e2e exclude
<reason>` tagger), `coverage.py` (per-spec scenarios with no `@e2e` before the
next heading — a gate-19 proxy). ⚠️ retries=1 on the serial forge specs
(state-isolation races, not product bugs; 5/86 flaky-recovered). See
[[isolated-nc-container-live-verify-recipe]],
[[app-versions-market-deepdive-2026-07-23]].
