---
name: shillinq-backlog-closeout-2026-07-22
description: shillinq had 18 open OpenSpec changes; cleared 16 to archived (2857b34b), 2 left legitimately open. Most "0/x" and "done" changes were already built in prior sessions but never archived — verify-before-archive. Verify-loop recipe + key defects found.
metadata:
  type: project
  node_type: memory
  originSessionId: f584e432-3024-4494-9693-cc738874b5f4
  modified: 2026-07-23T15:25:41.218Z
  hub: hub_programmes
  visibility: public
---

**2026-07-22 — cleared the shillinq change backlog: 18 active → 16 archived+merged, 2 legitimately open. Dev `2857b34b`.** shillinq is **codeberg-only** (no GitHub remote).

## The pattern (fleet-wide, not shillinq-specific)
Almost every change — whether `0/x` or `8/8` — was **already built in a prior session but never task-marked/archived** (same as doriath). A few were **genuinely dead despite `[x]`**. So the work was 80% VERIFY-before-archive, 20% real build. Never trust the checkbox in either direction.

## Verify-loop recipe (shillinq)
- Host PHP 8.2 too old (needs ^8.3) → run in `nextcloud:34.0.0-apache` (has the ext). `composer` is NOT on the image PATH — shim it (`/usr/local/bin/composer` → `php composer.phar`) or `check:strict`'s nested `composer $CMD` calls all fail "not found".
- `composer.phar install --ignore-platform-req=ext-xsl --ignore-platform-req=ext-soap` (image lacks those two).
- 🔥🔥 **`check:strict` was THEATRE ×4, not ×1** — `test:all`, `test:unit`, `phpmd`, `psalm`, `phpstan` all ended `... || echo 'skipping'`, swallowing exit codes → only `lint`+`phpcs` actually gated (hrmq#80 class). Fixed (#507): test/psalm/phpstan gate for real; phpcs(100 err)+phpmd debt made explicitly *tolerated-with-known-debt-message*, not swallowed (→#506). ALWAYS run `vendor/bin/phpunit -c phpunit-unit.xml --no-coverage` for a real exit code. Green baseline 3819 → 3893.
- 🔑 **phpunit exits 1 WITHOUT `--no-coverage`** when no coverage driver is present ("no coverage driver" = a PHPUnit Warning → `failOnWarning` → exit 1) even with 3893/3893 passing. The `--no-coverage` flag is load-bearing in CI test scripts.
- Fixed pre-existing baseline break: #481 switched InitializeSettings to `loadConfiguration()` but left the test asserting `loadConfigurationForced()` (4 fails).

## 🔥🔥 Phantom-listener bug (reusable fleet pattern, caught by making psalm honest)
`Application.php` registered `AnnualReportSignoffRequestListener::class` (delegation-via-events) **without a `use` import** → PHP resolved `::class` to the CURRENT namespace `OCA\Shillinq\AppInfo\AnnualReportSignoffRequestListener` (non-existent) → the event registration pointed at a phantom class → **the listener NEVER FIRED**. Unit tests missed it (they `use`-import the class directly; the registration doesn't). This is [[orphaned-capability-defect-class]] via a missing import. 🔑 **A registered `::class` with no `use` import is a silent phantom** — psalm/phpstan catch it, which is exactly why swallowing them is dangerous. Audit event/listener registration blocks for unqualified `::class` without imports.

## Real defects fixed (dead features, not bookkeeping)
- **ap-push-notifications**: deeplink 404 (`accounts-payable` vs real `ap-transactions`); the stub-signature mismatch is *why* it shipped untested.
- **signing-via-events / delegation-via-events**: transport built but `requestSignature()`/`requestSignoff()` had ZERO callers → built `ACMReportSignTransitionListener` / `AnnualReportSignoffRequestListener` on `ObjectTransitionedEvent`. [[orphaned-capability-defect-class]]
- **first-time-setup**: `administration_id` silently always fell back to literal `'ADM-001'` (seed method never returned the key).
- **abstract-order-primitive**: 🔥 caught a LIVE `Grant`-schema **slug collision** — a prior partial build's `zz-order-extensions.json` Grant merged into the real WBSO Grant via `deepMergeConfig`. Removed it. [[or-cross-app-schema-slug-collision]]
- **revive-declarative-calc**: "nothing to backfill" was false (real seed data) → built + wired a repair step.

## The 2 left open (with follow-up issues)
- **abstract-order-primitive** — Phase 1+2 shipped (Order schema + orderType + type-gated lifecycle + collision fix + audit). 🔴 **FoldIntoOrder data migration is HELD (un-registered from info.xml)** — non-destructive/idempotent/fail-soft but fixture-tested only; do NOT auto-run on real financial rows until live-verified. Phase 3 UI + Phase 4 compliance pending. → shillinq#503.
- **inventory-pos-decrement** — real proposal written; BLOCKED, two-repo feature: **pipelinq POS is stock-unaware**, no producer event exists. Needs a companion pipelinq `PosStockMovedEvent`. → shillinq#504. Don't build the shillinq listener first (orphan).
- **migrate-notif-dialect** — archived narrowed (38/48 rules); overdue-notification has NO impl (job deleted, declarative replacement blocked on missing schema field / calc op). → shillinq#505.

## 🔥 shillinq IS live on 8080 — live-verified 07-22 (I wrongly deferred it first)
An agent claimed "shillinq not installed on 8080"; **false — always check yourself.** shillinq is enabled on 8080 (mounted from `openregister/custom_apps/shillinq`, a stale+dirty+www-data-owned checkout). Deploy-dev process = same as openregister: chown 1000 via container-root → preserve dirty work on a branch → `git checkout development` → chown back www-data → `occ upgrade` (heavy, ~5min; don't restart mid-run or it 503s "needsDbUpgrade") → restart for web opcache.
- ✅ **Phantom-listener fix (#507) LIVE-CONFIRMED**: real `OCA\Shillinq\Listener\AnnualReportSignoffRequestListener` resolves from container; phantom `...\AppInfo\...` absent.
- 🐛 Live-only findings (unit tests mock OR, so miss these) → shillinq#508: `InitializeSettings` auto-configure does array-access on an OR **ObjectEntity** ("Cannot use object of type ObjectEntity as array"); repair seeders run as **Anonymous → RBAC denies create** (need system-operation context); seed fixtures missing schema-required props.
- 🐛 abstract-order `Order` schema did NOT import → OR case-normalizes slug `Order`→`order`, **collides with pre-existing `order` (id 1585)**; must verify on a CLEAN instance before enabling the held FoldIntoOrder migration (→#503).

## 07-23 remaining-work wave — all 5 open issues built/tested/merged (dev e2e66752, dual-remote synced)
🔑 **shillinq + pipelinq are now DUAL-REMOTE** (origin=GitHub primary, codeberg=mirror; the openregister/custom_apps/shillinq deploy checkout is codeberg-only). Merge to one, mirror to the other, verify both SHAs. Mirroring pipelinq even pulled its codeberg up to a concurrent session's AVG work.
- #505 overdue-notification (#510) — awardDate + declarative isOverdue calc + onOverdue rule; caught invalid `channels:["in-app"]` (not in VALID_CHANNELS → never rendered; should be `nc-notification`) → #509 for 2 sibling files.
- #508 auto-configure+seeding (#511) — **live-verified on 8080**; ObjectEntity-as-array normaliser, `runAsSystem()` on 2 seeders, missing seed props. Surfaced openregister#478 (MagicMapper getUuid-on-null when a create-listener re-find()s a just-inserted row).
- #503 Order→**OrderPrimitive** (#512) — averted an INSTANCE-WIDE OVERWRITE of decidesk's live `order` schema ([[or-cross-app-schema-slug-collision]]). Migration still HELD (8080 has 0 real Subsidie/PO/DBA rows).
- #504 inventory-pos (shillinq#513 + pipelinq#648) — two-repo: pipelinq `PosStockMovedEvent` producer + shillinq `PosStockDecrementListener`. Caught that design named the WRONG COGS collaborator (`InventoryGlAdjustmentPoster` = valuation, would double-post; real path = `CogsPosterService` via `StockMoveTransitionedListener`). Change stays OPEN — live cross-app run pending.
- #506 phpcs 100→0 + phpmd 1602→0 (#514) — **`check:strict` now fully gates** (removed the #507 `|| echo` tolerance; calibrated phpmd.xml). 🔥 200-file style branch rebased onto the 4 feature merges with **0 git conflicts BUT verify anyway** (union-merge-drops-modifications) — confirmed all 4 features retained + fixed the 1 phpmd ElseExpression the #504 notifier carried in after #506's pass.
🔴 **Incident**: a #506 agent `docker kill`ed the shared `nextcloud` (8080) container mistaking it for its own `--rm` container → ~20s downtime, `docker start` recovered it, no data touched. Parallel agents on a shared instance must scope docker ops to exact `--name`, never `docker ps | kill`.
- 2 changes remain OPEN BY DESIGN: abstract-order-primitive (Phase 3/4 UI + held migration, needs real rows) and inventory-pos-decrement (needs live cross-app POS→decrement run).

## Coordination lessons (multi-agent)
- Agents branch off dev then dev moves → **rebase each before merge**; conflicts were openspec specs — resolve as a UNION (both requirement sets), never drop. ⚠️ diff against `origin/development`, NOT the local `development` ref (107 commits stale — the stale-checkout trap bit ME on a review diff).
- 🔥 An agent **parked on a background monitor** and lost its uncommitted work → every build brief MUST say "work synchronously, commit+push before finishing, no monitors."
- MCP adoption: ADR-063 = declarative `x-openregister-mcp` dialect block, NOT a hand-written Provider class (see [[fleet-mcp-adoption-lessons]]).
