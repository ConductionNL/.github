---
name: 2026-08-09-handover
description: "08-09 handover: what landed, the four decisions blocking progress, and the one structural finding — main has never been measured anywhere in the fleet."
metadata:
  node_type: memory
  type: project
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-12T09:22:36.615Z
  hub: hub_history
  visibility: public
---

Continues [[2026-08-07-dependency-and-playwright-handover]].

## The structural finding — read this first

**`main` has never been measured anywhere in the fleet.** Every gate, every
unpinning, every Playwright suite in this whole programme was measured on
`development`.

| repo | last run on `main` | last GREEN |
|---|---|---|
| openregister | 08-04 failure | none in 20 runs |
| docudesk | 08-04 failure | **2025-12-12** |
| opencatalogi | 08-03 `startup_failure` | none in 20 runs |
| procest | **no runs at all** | — |
| openconnector | **no runs at all** | — |

Root-caused for the two silent ones: their `main` carried a `code-quality.yml`
with **no `push:` trigger**, only `pull_request`. The corrected trigger has
been on `development` for some time; it never reached `main` because the
workflow travels the release train and no release carried it. ✅ Fixed —
procest#773 + openconnector#1199 merged; both went **0 runs → 1**, failing
honestly (procest PHPStan/Psalm · openconnector PHPCS/PHPMD/PHPStan).

Filed as **.github#285**.

## ✅ DECISIONS TAKEN 2026-08-11 — implement these, do not re-ask

1. ~~**`main` IS GATED.** Fix each repo's `main` CI green *before* landing the floor
   PRs (openregister#2392, procest#771, docudesk#406).~~
   ❌ **SUPERSEDED — RESOLVED 2026-08-12, do not redo.** All three floor PRs are
   closed, and correctly: they targeted `main` DIRECTLY, and app repos flow
   `development → beta → main`. openregister#2392 and docudesk#406 were closed
   on 08-09 with that reason; procest#771 closed 08-12 the same way after
   verifying `development` already carries `<nextcloud min-version="32">`.
   🔑 **`main`'s CI cannot be made green in isolation.** It is **5,270** commits
   behind `development` in openregister, 2,012 in procest, 413 in docudesk, and
   the failures are stale-toolchain (openregister's frontend suite dies on
   `ReferenceError: OC is not defined`), not discrete bugs. `main` goes green
   when a RELEASE carries `development` into it — and that route runs through
   `beta`, which is human-gated.
2. **Enable `Hydra Triage` ONLY.** ✅ DONE. Verified safe first: 4 nodes
   (agent-step → route → 2 terminals), **no sub-flow, no workload-step**, scoped
   to `register=hydra, schema=finding` on `object.created`, so it cannot clone or
   push. The two `*/5` crons (dispatch, sequencer) stay OFF — enabling those
   starts unattended fleet-wide GitHub activity, and the push-guard/credential
   chain has never been exercised by a real dispatch.
3. **Add a `comment` FIELD to the Flow entity** (a real column + migration) —
   *not* squatting on the unused `annotations` json column. Today `Flow.php` has
   no such field, so a flow's top-level `$comment` is lost on any DB round-trip:
   90 lines on the lock reaper alone, recording four defects and the reasoning
   that prevents each. Until this ships, **regenerating a flow file from the DB
   must MERGE, never export.**
4. **openconnector#1190 — fix BOTH halves.** (a) the fixture should use an
   **external-shaped** source, not `http://localhost/.../openregister/api/...`;
   pointing a Source at an authenticated local endpoint tests NC's auth
   middleware, not the sync engine. (b) the sync must **reject an HTML login
   page** instead of recording `found:0` — a 200 that is not a success.
   ⚠️ This framing shifted THREE times under measurement ("production defect" →
   "fixture missing `configuration.headers`" → "wrong test design"). It is
   **openconnector**, not hydra.
5. **openconnector#1180** — move the `storage_migrated` work **out of
   `postSchemaChange`**, which never runs when `$schemaOnly=true` on a fresh
   install (`Installer.php:547`). Unblocks 6 quarantined specs.
6. **openconnector#1183** — add tests covering MySQL / MariaDB / Postgres
   **first**, then migrate `getDatabasePlatform()`. ⚠️ `instanceof
   AbstractMySQLPlatform` **also matches MariaDB**, so a naive swap sends MariaDB
   down the Postgres path. 2 of 3 sites are uncovered.
7. **openconnector#1185** — drop `PROPERTY_TWITTER` entirely. ✅ DONE (#1220).

## ✅ STATUS 2026-08-12 — decisions 3-7 shipped

| decision | outcome |
|---|---|
| 3 · Flow `comment` field | ✅ openregister#2439 merged, **live-verified**: column is `text`, and a definition file's `$comment` round-trips through the API |
| 4 · openconnector#1190 | ✅ product half merged (#1227); **fixture half still open** — `sourceType: 'register/schema'` is NOT the escape hatch, reading FROM one is `@todo: implement` |
| 5 · openconnector#1180 | ⏳ implemented (#1224) — see below |
| 6 · openconnector#1183 | ✅ merged (#1226), closed. MariaDB named explicitly; live-verified on Postgres |
| 7 · openconnector#1185 | ✅ merged (#1220) |

Also merged: openregister#2441 (integration leaves 404 not 500), #2442 (rewrite
renamed flow node types), #2444 (newman COVERAGE line).

⚠️ **#1224 is the one to pick up.** Its fix WORKS, which is why it is not
merged: setting `storage_migrated` un-skips 6 e2e specs that had never run, and
they found real defects. Four rounds of fixes so far — the openregister 500,
the paginated-list journeys, the two leaf assertions, and an `info.xml` parse
that only fails inside a booted server. → [[a-flag-that-was-never-set-suppressed-6-tests]]

🔴 **openregister#2440 blocks the whole repo's PHPUnit signal.**
`MapNodeTest::testANonNumericReferenceResolvesByRef` is red on `development`
and reproduces ONLY under an installed server — green standalone (16,303
tests, 0 failures) and green with `/usr/src/nextcloud` mounted-but-uninstalled.
While it is red, a genuine new failure on any PR looks exactly like the
baseline.

🔑 **What hydra actually talks to** (measured, settles a recurring confusion):
**19 `openconnector.source-call` nodes → the GitHub API** (`/repos/{{repo}}`,
`/git/blobs`, `/git/commits`, `/compare/…`). The 43 `openregister.*` nodes are
hydra's own control plane — locks, findings, stage records — not "NC API tests".
Hydra **acts on git; it remembers in OpenRegister.**

## Four decisions blocking progress — all need a human

1. **Is `main` meant to be gated?** Everything else on that branch follows.
   Three floor PRs are correct in substance (main advertises `min-version=28`
   while its `<app>openregister</app>` dependency needs 32) but **unmergeable
   on evidence** while the baseline is red-or-absent: openregister#2392 (6
   fails), procest#771 (3), docudesk#406 (14).
2. **openconnector#1180** — `storage_migrated` is never set on fresh installs:
   `Installer.php:547` passes `$schemaOnly=true` and `MigrationService` guards
   `postSchemaChange` behind `if (!$schemaOnly)`. The migration's entire fix
   lives in the one hook that never runs in the scenario it targets. Fixing it
   changes install-time behaviour = product call. Keeps 6 specs dark.
3. **openconnector#1183** — `getDatabasePlatform()` deprecated since NC30, 3
   sites, behaviour-bearing SQL-dialect selection. ⚠️ `instanceof
   AbstractMySQLPlatform` catches MariaDB too, so a naive swap sends MariaDB
   down the Postgres path.
4. **openconnector#1190** — sync fetches OpenRegister **unauthenticated**, gets
   a **200** with a ~322-byte redirect body, reports `found:0` and transfers
   nothing **while succeeding**. Severity depends on whether this can happen in
   production or only in the CI container. Nobody has answered that.

Also: **openconnector#1185** (`PROPERTY_TWITTER`, no replacement constant) and
**#1186** (corrected — the "35 inert `@var`" claim does NOT reproduce; 0 exist;
only a latent tooling conflict remains, itself unverified).

## Landed 08-09

Gate infra (9 PRs) · ADR-040 preludes (openbuild#138, procest#752, scholiq#288)
· **CVE-2026-67434 closed fleet-wide** (petstore#37 was last) · fleet unpinned
(18 repos, 0 pins) · zaakafhandelapp retired, 4 branches rescued — **2 were
reachable ONLY from local tags** · openconnector#1182 (console ^5.4→^7.4, ocp
→^32.0; 12 findings: 7 fixed, 5 deferred, **0 suppressed**) ·
openconnector#1184 (**dropTable data-loss guard** — `countRows()` returns -1
"unsafe to drop" while the caller tested `> 0`) · openregister#2394 (both
schema-cache tables + an **unprefixed raw-SQL** path that a table alone would
not have fixed) · petstore#42 → **beta** (unpublished nc-vue pin + CVE).

**Playwright: genuinely green and sentinel-proven in 6 of 16.** procest,
hermiq, openregister, openconnector, opencatalogi, docudesk. decidesk/openbuild
/scholiq merged deliberately RED; shillinq peer-owned.

🔑 None of the four suites fixed on 08-09 was *red* — all reported `success`
while hiding a retry-masked flake, a guard probing a DELETED route (404 →
fallback → `false`, reporting the opposite of the truth), and two tests that
could never run behind a false stated reason.

## What NOT to redo

- **Build-toolchain → devDependencies**: measured **zero** benefit (nothing
  installs production-only; apps ship a committed `js/`). 16 repos of lockfile
  churn for nothing.
- **gate-19 guarded-skip fix**: already on `main` via the #275-#282 overhaul.
- **The "232 disabled e2e declarations" figure**: the ~174-unconditional part
  is WRONG — 118 call sites, **114 guarded**, 4 real. See
  [[my-own-measurements-outran-their-evidence]].

## Is hydra running on hermiq? — measured 08-10

**The port is structurally COMPLETE. Hydra is simply switched OFF.**

✅ **hermiq's node types ARE registered in OR's engine** — `hermiq.agent-step`
and `hermiq.workload-step` appear in `FlowNodeRegistry` alongside
`openconnector.*` and `openregister.*`. That is ADR-065's premise, verified not
asserted. **All 12** node types the hydra flows reference resolve against the
**19** registered (set-diff: zero unresolved).

✅ The engine executes: **520 lock-reaper runs**, most recent minutes ago.
Scheduler → node resolution → OR read/write works end to end.

❌ **9 of 12 hydra flows have `enabled = false`**, including ALL THREE automatic
entry points: `Hydra dispatch` (cron `*/5`), `Hydra sequencer` (`*/5`),
`Hydra Triage` (`object.created`). Only `Hydra lock reaper` (`*/10`),
`hydra-file-findings` (manual) and `hydra-record-stage` (manual) are enabled —
and the two manual ones have **0 runs** because only the disabled flows invoke
them. Chain: intake off → orchestrator off → dispatch off → nothing downstream
is ever reached.

🔑🔥 **`1,014 runs / 915 completed` supports either conclusion.** The
discriminator is **`itemsIn`/`itemsOut` per transition** in the run log. The
reaper's latest: `find-locks itemsIn:1 itemsOut:0` · `release itemsIn:0
itemsOut:0` · `status: completed`. **A heartbeat over an idle pipeline, not a
pipeline.** Read the per-step item counts, never the run status.

⚠️ **Never actually EXECUTED**, so unproven under load: `hermiq.agent-step`,
`hermiq.workload-step` (the reaper uses neither), and the whole
pushGuard/credential-broker chain.

⚠️ **Enabling is a PO decision** — the two `*/5` schedules would start hydra
acting on the fleet unattended (clone/branch/push/PR). If enabling, start with
`Hydra Triage`: it is `object.created`, so blast radius is bounded by what you
feed it, unlike the two crons.

📦 Sync: hydra **skills 118 on disk = 118 committed = 118 on origin/development**,
0 untracked. hermiq clean (its 8 "unpushed" tips are all squash-merge false
positives). ⚠️ hydra had **2 branches existing ONLY on disk** — one a real gate
fix (`fix/gate31-resolve-ref-by-slug`) — now on `wip/preserve-*-2026-08-10`.
⚠️ The local hydra checkout sits on `docs/adr-079-step2-done`, **31 commits
behind origin/development**, with OLDER skill content — do not read it as truth.

## Environment

⚠️ Disk hit **100%** (748MB free); recovered to ~11GB by clearing
`node_modules`/`vendor` under `gate19-worktrees` (still ~45GB, other sessions').
A full disk breaks tooling with `errno=28` **that reads exactly like a lint
failure**. ⚠️ packagist's advisory API was returning 502/timeouts — composer
prints its **usage text after a network error**, which reads as an
invalid-argument bug; the real cause is ~8 lines further up.
