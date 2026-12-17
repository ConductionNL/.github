---
name: tables-virtual-register-2026-07-09
description: Nextcloud Tables as read-only virtual registers in OpenRegister — MERGED (PR
metadata:
  node_type: memory
  type: project
  originSessionId: 06cc2046-57f2-4989-b178-d2bdd5ed54dd
  hub: hub_programmes
  visibility: public
---

# Tables virtual register (tables-object-source-provider) — 2026-07-09

✅ **MERGED to development** (Codeberg PR #329; earlier partial branch was auto-merged as #323 before my push — check remote branch state before pushing feature branches, WIP-preserve/another session had pushed + merged the first 6 commits). Change ARCHIVED (#332) → spec at openspec/specs/tables-virtual-register. Debt issues both CLOSED: #325 no-admin-idor (PR #333: 103→0, 14 real IDORs guarded + 29 admin-gated + 60 exempt-tagged), #326 spec-anchors (hydra PR #96: gate-46 now follows archive redirects + task-item anchors, 5352→74).

## CI-equivalent verification (psalm/phpstan baselines)
Host PHP is 8.2; repo requires 8.3 → psalm/phpstan crash on host (platform_check). Use docker image **`or-test-php83`** (`docker run --rm -v <worktree>:/app -w /app or-test-php83 sh -c '...'`) — but git is NOT in it (run git on host). Container lacks some deps (CronExpression etc.) so its error set ≠ CI: **NEVER wholesale-regenerate phpstan/psalm baselines there** (drops CI-needed entries, like the psalm-Imagick trap). To add new baseline entries: `phpstan analyse --generate-baseline=delta.neon` WITH the existing baseline included emits ONLY the delta; merge those entries into the committed baseline (`head -2 base; tail +3 delta; tail +3 base`). Gotcha: `--generate-baseline` to a *different* filename still applies the old baseline → emits delta only; to same filename it would regenerate full set (env-corrupting). phpcbf/phpcs run fine under host 8.2.

- OpenSpec change `openregister/openspec/changes/tables-object-source-provider` (proposal/design/specs/tasks all done). Uses the existing **ObjectSourceProvider** seam (5 read-only methods); auto-seeds a schema per Tables table under a `tables` register (`occ openregister:tables:sync`, repair step, TableDeletedEvent listener); relation cols → deterministic UUIDv5 `tables:<tableId>:<rowId>`; write-back explicitly out of scope.
- Deferred debt issues: openregister#325 (103 no-admin-idor findings), #326 (5352 stale @spec anchors). Psalm baseline needs a CI-equivalent env (host lacks Imagick).

## Tables 2.2.0 internal-API gotchas (mock-untestable; live-verify caught all)
- `ColumnService::findAllByTable(int $tableId, ?string $userId, ?Table $table)` — userId is arg 2, NOT 3.
- `RowService::find(int $rowId)` and `getRowsCount(int $tableId)` take NO userId — RBAC via session user.
- `getViewRowsCount(View $view, string $userId)` needs the View ENTITY (resolve via `ViewService::find(id, skipEnhancement, userId)`).
- `TableService::findAll()` **creates a tutorial table by default** — always pass `createTutorial: false` (4th arg).
- Check cells store `'true'/'false'` STRINGS — `(bool)` cast makes 'false'→true; use `filter_var(..., FILTER_VALIDATE_BOOLEAN)`.
- Tables v1 REST routes are plain app routes (`/index.php/apps/tables/api/1/...`), NOT OCS; column create requires `mandatory` param. No table-created/column-changed events (only Row*/TableDeleted).

## Deploy/test env gotchas
- Main `nextcloud` container bind-mounts openregister from the apps-extra checkout (branch ci/composer-auth + WIP) — do NOT deploy branches there. **`ocdemo-nextcloud` (localhost:8081, admin:admin) is the isolated deploy target** (plain volume). Bump deployed info.xml version above installed (was 2.0.0-beta.9) so `occ upgrade` runs repair steps.
- NEVER ship the dev `vendor/` into a live instance — `nextcloud/ocp` stubs shadow core → `#[\Override]` fatals; build `composer install --no-dev` vendor (needs full project copy).
- Repo already commits `js/openregister-push-client.js`, so `cp -r $M/js js` nests bundles into `js/js/` → blank app page with 0 console errors. Tables app not on the NC appstore mirror the dev env uses; install from `github.com/nextcloud-releases/tables` tarball.
- SettingsControllerTest suite-hang (fixed on development now): `IResult::fetch() !== false` loops spin forever on stubbed null — [[reference_or-unit-suite-hang-iresult-fetch]] pattern; if a phpunit run burns >90 CPU-min at ~98%, it's a loop, not slowness.
