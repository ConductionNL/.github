---
name: stand-up-a-throwaway-instance-to-run-the-e2e-suites
description: The dossiq and opencatalogi Playwright suites refuse a default base URL on purpose; the fix is a throwaway compose project, not running them against :8080.
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

Both suites **seed AND DELETE** objects, so their base-url resolvers throw rather
than default. opencatalogi's `tests/e2e/base-url.ts` says it outright: "the old
fallback was http://localhost:8080, the SHARED dev container." It points at an
"isolated opencatalogi-vue3-e2e instance" on :8086 that **does not exist** —
:8086 in `.github/docker-compose.yml` is OpenProject.

🔑 **Stand up your own, on a distinct compose project name and port.** Recipe
proven 2026-09-03 (compose kept at `<scratchpad>/e2e/compose.yaml`):

- `postgres:16-alpine` + `nextcloud:34-apache`, three named volumes, one port.
- `docker compose -p ocw-e2e up -d`, wait for `status.php` to report
  `"installed":true` (~1 min).
- `tar | docker exec … tar -x` the app clones into `/var/www/html/custom_apps`
  (excluding `.git`, `node_modules`), `chown -R www-data`, then `occ app:enable`.
- `PLAYWRIGHT_BASE_URL=http://localhost:8087 npx playwright test …`
- Destroy with `docker compose -p ocw-e2e down -v`.

Two things this buys beyond safety:

1. **A genuinely clean install**, which is the only place a migration's shipping
   can be verified — see [[repairing-the-box-by-hand-then-testing-on-it]].
2. **Real data to run commands against**, which is what found two RBAC defects
   the unit tests could not — see
   [[occ-runs-as-anonymous-so-every-objectservice-call-needs-flags]].

⚠️ `ocdemo` on :8600 looks like a candidate and is **another Claude session's**
(its compose file lives under that session's scratchpad). Check
`docker inspect <name> --format '{{index .Config.Labels "com.docker.compose.project.working_dir"}}'`
before borrowing any container.

⚠️ The playwright config runs a webpack build as its `webServer`, so the first
run costs ~3.5 min before a single test executes. Do not read that as a hang.

## Two things that cost real time on 2026-09-03

🔑 **Keep the compose file OUTSIDE the session scratchpad.** `/tmp` is wiped when
the agent process restarts. It was lost twice while the docker VOLUMES survived
both times, so the instance was always recoverable — but only by rewriting the
file. It now lives at `~/e2e-instance/compose.yaml`, declaring the three volumes
as `external: true` so a restart is `docker start ocw-e2e-db-1
ocw-e2e-nextcloud-1` and nothing is reinstalled.

🔑🔥 **A clone with no `js/` rebuilds the whole frontend on EVERY playwright
run.** `tests/e2e/global-setup.ts` runs `npm run build` when
`js/opencatalogi-main.js` is absent — deliberately, so a fresh checkout works —
and that build is ~3.4 minutes of webpack. It ran on every invocation and
**OOM-killed the agent process twice** (exit 137).

Copying `js/` from a sibling clone took the same single-spec run from **3.7 min
to 13.5 s**. Safe whenever the change touches no `src/` — check with
`git diff --name-only HEAD~1 -- src`. Related: [[a-full-tree-phpmd-run-oom-kills-the-host-and-the-session]].

⚠️ `cmd | tail -N` as a background command writes NOTHING until it exits, so the
output file stays empty and the run looks hung. Redirect to a file instead and
tail that.

## A DEMO RIG IS NOT A GATE, EVEN THOUGH IT RUNS THE APP

Measured 2026-09-03 on dossiq's `dossiq-proof` rig (:8614, built from
`demo-test/dossiq-proof-compose.yaml`). Running the FULL suite against it:

    3 failed   24 skipped   62 did not run   142 passed (38.0m)

**All 3 failures were the rig, not the code** — each one passes on CI:

| failure | on the rig | on CI |
|---|---|---|
| shipped flow imports INERT | `owner: "admin"` | ✓ 495ms |
| deep link survives hard reload | `ERR_ABORTED` (curl says 200) | ✓ 14.1s |
| projected flows are listed | needs `migrate-to-flows` | ✓ 4.4s |

🔑 **The rig installs RELEASE TARBALLS and never runs the CI workflow's seed
step.** Specs depending on that seeded state fail whatever the code does. A
tarball also ships no `src/`, so you cannot diff its manifest against a checkout
to measure drift — `docker cp …/src/manifest.json` returns nothing.

🔴 **`62 did not run`: the suite hit its 2280s global timeout.** A partial run
reports a passing-looking tail (`142 passed`) and the unrun count sits ABOVE it
in the summary. Read the whole block, never the `N passed` line alone. Same
family as [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

🔑 **A spec that seeds its own fixtures IS valid on a demo rig.** The targeted
`case-create-form.spec.ts` run passed there and matched CI exactly. Scope a
local verification to self-seeding specs, or seed the instance properly.

⚠️ **Check the app version before AND after.** The rig read
`0.3.11-unstable.20260901211251` at 11:5x and `0.3.12-unstable.20260903103449`
forty minutes later: another session upgraded it mid-task. Deploying over it
would have clobbered their work, and the newer version would have refused the
older build anyway.

## TWO TRAPS WHEN THE RIG IS `nextcloud:*-apache` RATHER THAN CI's `php -S`

Both measured 2026-09-03 building a seeded dossiq gate on :8620. With them
fixed the suite ran COMPLETE: 181 passed, 0 real failures, 0 "did not run".

🔴🔥**`firstrunwizard` IS ENABLED IN THE DOCKER IMAGE AND EATS EVERY CLICK.**
Its welcome modal overlays the page, so Playwright reports the target as
*"visible, enabled and stable"* and the click still never lands:

    - element is visible, enabled and stable
    - <div id="firstrunwizard" class="first-run-wizard modal-mask modal-mask--opaque">
      subtree intercepts pointer events        (322 retries, then 180s timeout)

The error line reads `locator.click: Test timeout` — indistinguishable from a
renamed selector or a broken dialog. **The tell is the LAST line of the call
log, not the error.** Fix: `occ app:disable firstrunwizard`. CI never hits this
because its instance does not enable that app.

🔑 **`ci-seed.sh` runs INSIDE the container, so its base URL is the INTERNAL
one.** Passing the host's mapped port gives
`curl: (7) Failed to connect to localhost port 8620 after 1 ms` — connection
refused, not an app fault. Use `http://localhost` (port 80) in the `docker exec`,
and keep the mapped port for Playwright on the host.

## READING THE RESULT

- **`1 flaky` is a PASS on retry, not a failure.** dossiq's archival-immutability
  test flaked purely on time (30s budget holding two 15s polls; CI does it in
  11.1s, a cold Apache rig does not). Its `403 ARCHIVAL_IMMUTABLE` assertion is
  the FIRST statement, so a genuine immutability break fails loudly there rather
  than timing out. Check WHICH assertion failed before calling a timeout a defect.
- **The `[visual]` project is NOT part of CI's gate** — zero `[visual]` lines in
  the E2E job log. Its 3 committed baselines are environment-specific, and a rig
  seeded with `skip-demo-data` renders different content (53333 px, ratio 0.06).
  Do not report those as regressions.

## `force=true` on configurations/import DUPLICATES every schema (2026-09-06)

`ci-seed.sh` skips the HTTP import when the register already exists, and says why:
an unconditional import "was actively harmful". Doing it by hand anyway, to pick
up a schema rename the instance predated, proved the point.

`POST /apps/openregister/api/configurations/import` with `force=true` returned
200 and created a SECOND copy of every schema:

```
select slug, count(*) from oc_openregister_schemas group by slug having count(*)>1;
  TimeEntry|2   Onboarding|2   EmploymentContract|2   Roster|2   … (most of 54)
```

The visible symptom is not an error. `SchemaMapper` logs "Identifier 'TimeEntry'
matches more than one schema; resolving to #38", picks one, and the app renders
a page whose create affordance is simply absent. It reads exactly like a
regression in whatever you last changed.

🔑 **Do not force-import to repair a stale instance.** An instance that predates
a schema rename is faster to destroy and rebuild (`compose -p <name> down -v`)
than to reconcile. 🔑 **Before believing an e2e failure, check whether the page
is byte-identical to `development` and whether development's own E2E job passes**
— that separates the instance from the change in one step.

## THREE MORE TRAPS ON A FRESH DOSSIQ RIG (2026-11-16, livepass-dossiq on :8098)

- 🔴 **No background service account = every queued dossiq job requeues forever.** `AcknowledgementDispatchJob` and friends run as the account in app config `background_service_account`; with none set they log "no usable background service account" and put themselves back, so woo-requester-notices waited 150 s for a duty that never came. Fix: `occ user:add dossiq-bg`, `occ group:adduser dossiq-background-service dossiq-bg`, `occ config:app:set dossiq background_service_account --value=dossiq-bg`. `tests/e2e/ci-seed.sh` does this since dossiq #6616.
- **`docker compose up` failed with "all predefined address pools have been fully subnetted".** Give the compose default network an explicit `ipam.config.subnet` (10.198.98.0/24 was free); check `docker network inspect` subnets first.
- **`tar --exclude=src` drops every `vendor/*/src`.** openregister then 500s on every request (missing `openai-php/client/src/OpenAI.php`). Anchor excludes: `--exclude=./src`. And copy only `lib/` back after a `composer install` with dev deps, or dev vendor lands in the container.

The same pass found two real defects that only a live rig shows (unit fakes modelled the wrong openregister shapes): `SlaCalculator::add` takes an `SlaAddition`, and `FileService::addFile` returns an `OCP\Files\File` (`getId()`, no `getFileId()`). Ledger: `~/sig-lanes/livepass/dossiq-LEDGER.md`.

## FOUR MORE ON A FRESH PORTALIQ RIG (2026-11-17, livepass-portaliq on :8094)

- 🔴 **The first cron.php after `occ app:enable` can delete every background job of the new app.** NC's `JobList::buildJob` removes a row whose class "does not exist", and a cron.php already running when the app was enabled cannot load it: portaliq, dossiq and integriq each lost ALL their jobs (log: "failed to create instance of background job"). Check `oc_jobs` after enabling; re-add with `IJobList::add()` for each `getAppInfo($app)['background-jobs']`. A job "that never runs" on a rig may simply be gone.
- 🔑 **Portal sessions need OpenRegister organisations.** portaliq reads/writes as the session's organisation and an unknown one reads nothing (REQ-PAO-002): dev-login mints a token, `GET /portal/api/session` answers 401. Create `dev-org` and `e2e-org` via `POST /apps/openregister/api/organisations {name,slug}` (portaliq ci-seed does it since #2546).
- **OpenRegister refuses `[]` on an object property** ("expects object but got empty"). PHP `[]` and JSON `{}` both arrive as an empty array, so never write an empty map; leave the key out (portaliq #2546).
- **OpenRegister reads an unset property as `null`, not absent.** A unit fake that leaves the key out hides `isset`/`array_key_exists` bugs (portaliq MediaUsage, #2546).

Also found there: dossiq's AdminSettings factory passed 5 of 6 args, so every `/settings/admin/*` page 500s with dossiq enabled (dossiq#6622), and dossiq's Zuiddrecht example-set fragment is refused on a fresh instance (stale lookups). Ledger: `~/sig-lanes/livepass/portaliq-LEDGER.md`.

## TWO MORE ON A FRESH STACKIQ RIG (2026-11-17, livepass-stackiq on :8091)

- 🔴 **Apache children segfault on every request after you copy code over a running rig** (`nextcloud:34-apache`, PHP 8.5.12): `curl: (52) Empty reply`, apache log `child pid N exit signal Segmentation fault`, no PHP log line. The same request through `php -S` inside the container returned 201. `apache2ctl graceful` cleared it. 🔑 end every deploy script with `docker exec <c> apache2ctl graceful`.
- 🔑 **A failed SQL probe on postgres aborts the whole transaction (25P02)**, and every later query in the request then fails with "current transaction is aborted": read the db container log (`docker logs <db>`) for the FIRST non-25P02 ERROR, that is the cause (openregister#10618: CacheHandler probing a `naam` column).
Ledger: `~/sig-lanes/livepass/stackiq-LEDGER.md`.

- 10 Oct 2026: for the sibling apps, use their unstable development release tarballs (sha256 checked) rather than local production builds, which OOM this machine.
- dossiq does not enable on SQLite ("unknown database type json"), so use Postgres 16.
- The `install-demo-data` action stored 477 of 501 objects. Tear down with `down -v`.
