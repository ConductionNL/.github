---
name: hub_gates-tests-e2e-and-coverage
description: "Test suites, Playwright, Newman, seeds and coverage gates that pass vacuously or never execute, and the can-fail controls that expose them"
metadata:
  type: reference
  node_type: hub
  hub: dead-gates
  visibility: public
---
# Gates: tests, e2e and coverage

**Belongs here:** test tiers that report green without testing: Playwright specs that never execute, Newman collections asserting one thing, seeds that silently fail, skip guards that blame the instance, coverage thresholds that never gate, mocks more permissive than the real collaborator; plus the controls that prove a suite can fail (bundle truncation, planted mutations, flake vs regression).

**Not here:** general unit-test traps outside the gate programme → [[hub_tests-that-cannot-fail]] · e2e build and dependency setup → [[hub_build-deps-e2e]] · CI output reading → [[hub_ci-lies]] · the product defect a suite was hiding → [[hub_gates-defects-behind-green]]

Part of [[dead-gates]].

## Contents

- ⚠️🔥🔥 2026-08-09 — COVERAGE ITSELF CAN BE A GREEN OVER NOTHING (3 new shapes)
- 🔴🔥🔥 Variant 24 — `composer test:unit` printed `SKIPPED:` and exited **0** having run nothing
- 🔴🔥🔥🔥 Variant 25 — 105 Playwright spec files across 11 repos NEVER EXECUTE
- ✅ Un-skipping finds real bugs immediately
- 🔥🔥 1525 PASSING TESTS missed a FATAL undefined-property — `php -l` caught it
- 🔴🔥🔥🔥 Variant 29 — a seed bug INVISIBLE because the job never ran AND setup swallowed it
- 🔑 The diagnostic tell that separates WIRING from the APP
- 🔴🔥🔥 A stub loaded BY NAME shadowed core — exit 255, ZERO tests, invisible for years
- 🔴🔥🔥🔥 `htaccess.IgnoreFrontController` — ONE flag explained ~100 e2e failures in TWO repos
- 🔴🔥🔥 `trace: on-first-retry` next to `retries: 0` captures NOTHING
- 🔴🔥🔥🔥 A guard that SKIPS ON ITS OWN BROKEN FIXTURE — and blames the instance
- 🔴🔥🔥 A control that tested the SUITE when it meant to test the GATE
- 🔴🔥🔥🔥 A GREEN RUN THAT NEVER RAN THE SPEC — nearly used as proof of innocence
- ✅ How to tell a FLAKE from a REGRESSION — three independent signals
- ✅✅ THE BEST DEAD-TEST DETECTOR YET: truncate the app bundle to 0 bytes and see what still passes
- ✅ DECLINING to cut a timeout, on measurement
- 🔴🔥🔥🔥 Variant 34 — VALIDATION counts recursively, EXECUTION globs flat
- 🔴🔥🔥 FOUR "green" Newman gates assert exactly ONE thing
- 🔴🔥🔥 A TEST THAT PASSED BECAUSE OF A BUG
- 🔴🔥🔥🔥 THE SPEC PASSED ONLY WHEN IT SAVED A FLOW WITH NO STEPS
- 🔑🔥 "THREE DIFFERENT FAILURE POINTS = FLAKE" WAS THE WRONG READ
- 🔴🔥🔥 CI WAS BLIND TWICE OVER, in ways that compound
- ✅ The truncate-the-bundle control, reused and it held
- 🔴🔥🔥🔥 A CONTROL THAT COULD NOT DETECT ITS OWN FAILURE — the deepest instance yet
- 🔴🔥🔥🔥 `eval ${{ inputs.playwright-seed-command }}` IS UNQUOTED — a failing seed exits 0
- 🔴🔥 `playwright-coverage-threshold` has NEVER gated — three ways at once
- 🔴🔥🔥🔥 A SKIP GUARD THE SAME LOG DISPROVES — "I could not look" reported as "it is broken"
- ⚠️ `trace: 'on-first-retry'` + `retries: 0` — confirmed in a FOURTH repo, with the silencer named
- ✅ A truncation control built so it CANNOT lie
- 🔴🔥🔥🔥 A TEST ASSERTING THE ERROR THE BUG PRODUCES — no client could ever get a token
- 🔴🔥🔥 `OCSMiddleware` turns an `OCSController` 403 into HTTP **200**
- ⚠️ RSA-4096 keygen on a 5-second test timeout
- 🔴🔥🔥🔥 A COLLECTION ERROR ZEROED THE ENTIRE SUITE — and looked like an ordinary red job
- 🔴🔥🔥 NOTHING WAS EVER SEEDED — and 62 tests skipped BLAMING THE INSTANCE
- ⚠️ A LOUD FAILURE IS ONLY LOUD IF IT IS WRITTEN WHERE SOMEONE CAN READ IT
- ⚠️ A truncation control that is only PARTIAL — say so
- ⚠️ A green assertion over a store the collection could never WRITE to
- 🔑 "Missing required" does NOT predict a 400 — missing-required-WITHOUT-A-DEFAULT does
- 🔴🔥🔥🔥 A MOCK MORE PERMISSIVE THAN THE REAL COLLABORATOR hid a total write failure
- 2026-08-08 — the 81 unimportable seeds, CATEGORISED (shillinq). 39 structural + 42 incomplete
- 2026-08-08 — an unquoted `eval` meant A FAILING SEED EXITED 0 — and there were THREE seed steps
- 2026-08-08 — a test GREEN LOCALLY and RED IN CI: NC installs an XML entity loader
- 2026-08-08 — the 122 NEVER-RUN Newman assertions, actually run. THREE vacuous-pass mechanisms.
- 2026-08-08 — `EXIT=1` while stdout said `OK` — the byte was a MISSING COVERAGE DRIVER
- 🔑🔥🔥 2026-08-10 — TWO PLAYWRIGHT CONFIGS: CI ran one, gate-19 read the other
- 🔑🔥🔥 A COMBINED MUTATION RUN CANNOT SEE A PAIR THAT CANCELS
- 🔑🔥 `assertEqual(x, [])` PASSES WHEN NOTHING HAPPENED
- 🔥🔥🔥 A Newman collection that RUNS in CI — with ~70% of it SKIPPED BY CONSTRUCTION
- 🔑 An endpoint reading raw `php://input` is UNCOVERABLE BY CONSTRUCTION
- ⚠️ RECONCILES the Newman cookie-jar contradiction
- ⚠️🔥 launchpad's NEWMAN job has NO FRONTEND BUILD STEP
- ⚠️🔥 A regex built from a route string is a LATENT FALSE-PASS
- 🔴🔥🔥🔥 Newman + Playwright ran to completion against a box with NO OpenRegister
- ⚠️🔥 portaliq's "all 58 green" carries a LATENT FALSE-GREEN in its tests
- 🔴🔥🔥🔥 A test named "RSA-4096" PASSES AT 2048 — lowering a key floor was silently green
- ✅ An invariant NO API-shape test can see: offline-cache eviction
- ⚠️🔥 `storageState: undefined` is NOT an empty jar
- 🔑🔥🔥🔥 THE THESIS: a green assertion is worth only what its FAILURE MODE is worth

## ⚠️🔥🔥 2026-08-09 — COVERAGE ITSELF CAN BE A GREEN OVER NOTHING (3 new shapes)

Found by app agents *after* all 64 gates were proven — proving a gate fires says
nothing about whether its **subject** is real.

1. **`playwright-test-path` scopes CI to ONE directory — anchors outside it never
   execute** (✅ `launchpad#82`). launchpad: `playwright-test-path: tests/e2e/ci`
   ⇒ CI ran **`4 tests`** while **~107** existed. **117 gate-19 anchors: 9 inside
   the executed dir, 108 outside.** So **of 117 scenarios reported COVERED, 9 had
   a test CI actually runs.** 🔑🔥 **The red count is visible debt; this is
   INVISIBLE debt** — spec → test → "covered", and nothing executes. Fixing it
   honestly makes gate-19 go **UP**. ⚠️ Do NOT repoint the path to "fix" it —
   docudesk showed repointing a glob can **de-select the suite that does run**;
   move the files instead.
   🔁 **RECURRED in hermiq 08-10** (✅ `hermiq#176`): `playwright-test-path:
   tests/e2e/spec-coverage` ⇒ **14 files / 62 tests at `tests/e2e` ROOT have
   never run, on any branch.** Caught only because I added 2 e2e tests and the
   E2E job went green **without ever opening the file** — `grep -c
   flow-builder-dialect` over the whole 1728-line job log = **0**. 🔑🔥 **The job
   PRINTS its own scope** — `Found 7 Playwright test file(s) in <dir>` — so the
   check is free and needs no repo knowledge: read that line, and grep the log
   for YOUR filename, before citing a green E2E as evidence for your change.
   ⚠️ Repointing is not the fix here either: these tests address a flow by a
   **local dev-instance UUID** while CI seeds a different one, so collecting them
   would fail for reasons unrelated to the code. Per-file triage: *make runnable*
   / *mark local-only in its header* / *not a test at all* (capture scripts).
2. **gate-45 has NEVER read a stylesheet** (✅ `.github#287`). The whole a11y
   family scans **markup only**: nldesign has 3 CSS files declaring motion and
   **zero** `prefers-reduced-motion` guards — and gate-45 says **PASS**. Every
   gate-45 green in the fleet is therefore a statement about markup, not CSS.
3. **gate-19's count means "no slug-level `@e2e` anchor", NOT "no test exists"**
   — nldesign had **7 spec files with 24 real, passing tests carrying only
   FILE-level anchors** (`dark-mode.spec.ts`: 3 passing tests, 25 scenarios
   counted missing). ⚠️ **But it does not generalise**: launchpad's audit came
   back **0 of 258 anchorable**. Treat it as a hypothesis to measure per repo.

⚠️ Also seen: a spec file whose header **claimed** "the `@e2e` annotations are
retained so the gate-19 traceability check still registers these scenarios as
covered" — **and the file contained none.** A comment asserting coverage is not
coverage.

⚠️ `.github#290` — **gate-6's caller corpus is `lib/` + `src/` only, so
`appinfo/routes.php` is never opened**: a router-invoked action can never match
`->method(` and reads as orphaned while being routed, called and unit-tested.
Fleet-wide for any `validate*`/`check*`/`is*` action. **Grep the routes file
before acting.** · `.github#288` gate-44 matched `email` inside a CSS class
name · `.github#297` proposes the structural gate-7 fix: **a routed method with
ZERO parameters has no IDOR attack surface.**

## 🔴🔥🔥 Variant 24 — `composer test:unit` printed `SKIPPED:` and exited **0** having run nothing

planix's `composer test:unit` detected no server tree, printed `SKIPPED:`, and **exited 0**. A
green test command that ran zero tests. Fixed to fall back to `phpunit-unit.xml`.

🔑 **A test runner that can decline to run is a dead gate unless its decline is a FAILURE.** Same
shape as the `if [ -f vendor/bin/phpmd ] … else echo 'not installed, skipping' fi` swallow.

⚠️ Underneath it, the suite had **80 errors** because `tests/bootstrap-unit.php` never registered
the OCP/NCU stubs its own `nextcloud/ocp` dev dependency ships. After fixing: **111 tests, 0 skips,
assertions 245 → 473** — same test count, nearly DOUBLE the assertions, because the 80 erroring
tests now actually execute. 🔑🔥 **An erroring test asserts nothing; an assertion-count jump with a
flat test count is the signature of a suite that was only pretending to run.**

✅ Proven not to leak: stubs registered on the PHPUnit process's `ClassLoader` only, inside the
`$ncLoaded === false` branch, **appended** so a real class always wins, `composer.json` autoload
untouched. Negative-controlled by mutating a constant → exactly 1 failure.

## 🔴🔥🔥🔥 Variant 25 — 105 Playwright spec files across 11 repos NEVER EXECUTE

`enable-playwright` unset ⇒ the job never runs, while the specs sit committed and look like
coverage. **shillinq 39, openbuild 30, app-versions 15.** And the mirror image: **doriath has the
job ENABLED with ZERO specs** — a green e2e leg that runs nothing. Filed openbuild#128 / .github#105.

🔑🔥 **This closes an escape hatch.** "Just write a real e2e spec instead of an `@e2e exclude`"
does NOT satisfy gate-19 in a repo whose CI never executes specs — it makes an unverified claim
look verified, which is *worse* than an honest exclude. **Enabling the job is a prerequisite for
that whole class of fix.**

## ✅ Un-skipping finds real bugs immediately

`.github#170` stopped gating `newman` on `php-quality`. doriath's Newman went **skipped → ran** with
phpmd still red: **2 collections, 71 requests, 111 assertions, 19 FAILED** — including a genuine
`Undefined array key 1` in Nextcloud's `ControllerMethodReflector`. It had been skipped in every run
for days. 🔑 **A job wired behind an unrelated gate is a dead gate; its failures accrue silently.**

⚠️ Two "documented blocker" rationales for keeping Newman off are now **STALE**: procest's SBOM one
(the workflow gained `--ignore-npm-errors`) and the "no URL rewrite under `php -S`" one (the
workflow now ships `ci-router.php`; `/apps/<app>/` went 404 → index.php). **Re-measure a documented
blocker before honouring it.**

⚠️ openbuild's E2E fails at seed on `database: sqlite` vs OpenRegister's
`information_schema.columns` query — the default is `pgsql`.

## 🔥🔥 1525 PASSING TESTS missed a FATAL undefined-property — `php -l` caught it

Rebasing two burn-down branches produced genuine conflicts where one branch **deleted** a
suppression while the other wrote a **reason** for it, and silently left a stale
`$this->widgetPlacementService` reference. The full suite (1525 tests / 3877 assertions) passed;
only `php -l` found it.

🔑🔥 **A green suite does not prove a file even parses on the paths it does not execute.** Lint
after every conflict resolution, and treat a rebase between two refactor branches as a
correctness event, not a bookkeeping one.

## 🔴🔥🔥🔥 Variant 29 — a seed bug INVISIBLE because the job never ran AND setup swallowed it

openbuild's `seedHybridExample()` had been broken since `HybridMetadataLockListener` shipped:
the listener locks slug/name/description/productionVersion **on update**, and the seeder did
create → create → **update-to-attach-productionVersion** → `A hybrid app's description is
read-only`.

🔑🔥 **TWO layers hid it simultaneously**: the Playwright job had never executed in the repo's
history, and `global-setup.ts` **swallows seed failures as warnings**. Either alone would have been
survivable; together the bug was unreachable by any signal.

✅ Fixed by minting the Application UUID up front and writing the app in **one create** carrying
identity + production pointer — the lock satisfied **by construction**, not bypassed.

⚠️ **OpenRegister DOES NOT RUN ON SQLITE** — `no such table: information_schema.columns` from
`MagicTableHandler`. `pgsql` is the shared workflow's own default; openbuild was overriding it.
Any repo setting `database: sqlite` with openregister in `additional-apps` fails at seed with
**0 tests collected**. (Likely also kills the Newman `no such function: REGEXP` blocker.)

## 🔑 The diagnostic tell that separates WIRING from the APP

openbuild: `builder-host.spec.ts` **passes** — the SPA mounts and renders the seeded fixture —
while every failure is on manifest-driven shell pages. **One passing spec through the same stack
proves the harness works**, which converts "everything is red" from a wiring question into an
app question.

Two candidates it recorded, both worth chasing fleet-wide:
- the applications list reads with multitenancy+RBAC ON while the seed writes `_multitenancy:
  false` — **the orphan-row shape**, cf. [[seeded-row-invisible-org-scoped-read]];
- **`OpenRegister AppHost\Bootstrap is not autoloadable` logged on EVERY occ call in CI**, though
  `lib/AppHost/Bootstrap.php` exists on OR `development` — so the generic controllers never
  register. ⚠️ If real, this is fleet-wide.

## 🔴🔥🔥 A stub loaded BY NAME shadowed core — exit 255, ZERO tests, invisible for years

openconnector's four PHPUnit legs died at bootstrap:
`Declaration of OC\Files\Node\LazyFolder::listen(...) must be compatible with OC\Hooks\Emitter::listen(...)`.
`tests/stubs/OC/Hooks/Emitter.php` shadowed core's real interface with a **stricter typed
signature**.

🔑🔥 **The `class_exists()` / `interface_exists()` guards in `tests/bootstrap.php` CANNOT prevent
this** — they run *before* `lib/base.php`, so core's autoloader is not registered yet, **every probe
answers false, and the stub always wins.** Invisible for years because **the PHPUnit job had never
been switched on**, and a bare checkout has no core `LazyFolder` to collide with.

✅ After the fix: 0 tests / exit 255 → **2098 tests / 7572 assertions, 4/4 legs green.**

## 🔴🔥🔥🔥 `htaccess.IgnoreFrontController` — ONE flag explained ~100 e2e failures in TWO repos

Found independently by two agents. When the flag is false, `generateUrl()` prefixes `/index.php`,
so the vue-router base becomes `/index.php/apps/<app>` while specs navigate to `/apps/<app>/…`.
Nothing matches, **the page never settles into a stable execution context**, and `locator.count()`
blocks until the test timeout — presenting as *"the renderer is unresponsive"*.

**decidesk: 36 tests. openbuild: 67 of 68.**

🔑 openbuild's diagnosis is the model: the only UI passes were `builder-host` 1–2, whose inner
router is based at **exactly** the URL the spec opens; its third test — the one needing a sub-path —
failed with the other 67. **The pass PATTERN identified the cause**, not the error text.

✅ Set it in the seed, and **read it back** rather than assuming the write took.

## 🔴🔥🔥 `trace: on-first-retry` next to `retries: 0` captures NOTHING

A dead diagnostic hiding in plain sight — the two settings are individually sensible and jointly
useless. decidesk switched to `retain-on-failure`: traces artifact **15.5 MB → 195 MB**, and its
sidebar fix was only diagnosable because of it. 🔑 **Audit any Playwright config that sets
`retries: 0` for a retry-conditioned artifact setting.**

## 🔴🔥🔥🔥 A guard that SKIPS ON ITS OWN BROKEN FIXTURE — and blames the instance

Two decidesk specs used `test.skip(!createResp.ok(), 'Could not seed …')` while the fixture sent an
**out-of-enum value**. The 400 skipped the tests and attributed it to the environment. ~26 more
*"not deployed on this instance"* guards in that repo deserve the same audit.

🔑🔥 **A conditional skip converts your own bug into someone else's absence.** Distinguish "the
feature is genuinely absent" from "my request was malformed" — they produce identical skips.

⚠️ Related: **gate-19's `@e2e` traceability is satisfied by `test.skip(true)`.** decidesk carries 4
tests with empty bodies and a hardcoded skip — traceable, counted, and asserting nothing. Deleting
the skip would make them pass *vacuously*.

## 🔴🔥🔥 A control that tested the SUITE when it meant to test the GATE

`ci-seed.sh` gated on the bundle being `application/javascript` — but **a 0-byte bundle still serves
`200 application/javascript`**, so the gate could not fail. The truncation control that was supposed
to prove otherwise **truncated AFTER the gate ran**, so it demonstrated the *suite* could fail and
never exercised the *gate*.

🔑🔥 **Ask what your control actually intercepts, and where in the sequence it acts.** A control
placed after the thing it tests proves something adjacent and reads as proof of the thing.

## 🔴🔥🔥🔥 A GREEN RUN THAT NEVER RAN THE SPEC — nearly used as proof of innocence

An agent was about to exonerate its PR with *"my earlier heads passed E2E and already contained the
loop fixes."* It then diffed and found **`flow-controls.spec.ts` arrived as +191 lines with a later
`development` merge** — those green runs had **never executed the spec**.

🔑🔥 **A passing run is evidence only about the tests that were IN it.** Before citing a green run as
proof a change is safe, confirm the relevant spec **existed and executed** in that run. This is the
session's core lesson pointed at an alibi rather than at a gate — and the agent caught itself.

## ✅ How to tell a FLAKE from a REGRESSION — three independent signals

The question was whether a PR broke `flow-controls.spec.ts`. It had not, and the proof did not rest
on one argument:

1. **Three runs failed at THREE DIFFERENT assertions** (`toBeVisible`, line 185 "Run now did not
   produce a run", line 155 `waitForURL` off `#/flows/new`). One defect fails at one place;
   **scattered failure points mean instability.**
2. **Margin, not correctness**: `development` passes the spec in **5.5s**, every failure is a **20s
   timeout expiring** — a 4× margin crossed under runner load.
3. **The decisive control — a DOCUMENTATION-ONLY PR failed the identical spec twice** (23.9s,
   20.7s). Documentation cannot affect flow execution, so the cause is in no PR's diff.

🔑 And the suspect was cleared by **caller tracing, not assertion**: the three
`CountInLoopExpression` sites are unreachable from flow code (`grep` over `lib/Service/Flow/`,
`FlowRunsController`, `FlowsController` returns zero references), and each collection is replaced
wholesale per iteration and never mutated in the body — so a hoisted `count()` is exactly what the
condition read.

⚠️ **Widening the 20s waits was refused, correctly** — it would hide a real slowness signal and is
close to weakening an assertion. Root-cause dispatched instead.

## ✅✅ THE BEST DEAD-TEST DETECTOR YET: truncate the app bundle to 0 bytes and see what still passes

shillinq: **74 tests pass with the app JS truncated to 0 bytes.** 12 are legitimate API tests, 11
unclassified, and **51 are dead BROWSER tests whose names claim rendering.**

One copy-pasted root cause: `expect(page.url()).toContain('/apps/shillinq')` — satisfied by the
catch-all redirect — plus `toHaveTitle(/shillinq/i)`, where **the title is SERVER-rendered** and the
comment claiming otherwise is false.

🔑🔥 **This is a whole-suite positive control.** It answers "which of my tests are evidence about the
app?" in one run, and it needs no per-test reasoning. Adopt it anywhere a browser suite is claimed
as coverage.

⚠️ Related dead assertions found the same way: **two smoke specs asserting
`[200, 302, 401, 412]`** — *an allowlist that accepts the failure it exists to catch*. And ~25 more
tests reference `data-testid="fda-*"` selectors with **zero occurrences anywhere in `src/`** — the
modals are real, the buttons that open them were never marked. Worst: **11 tests skipped with the
FALSE reason "not available for this administration."**

## ✅ DECLINING to cut a timeout, on measurement

Asked to tighten timeouts, the agent refused for shillinq: slowest **passing** test is **31.3s at 4
workers** (18.7s at 1 — the earlier 5-worker figure was contaminated by contention it had itself
created). 45s is only 1.44× against an observed **8.4s run-to-run swing**.

> *"Cutting it to look diligent would manufacture red — the same sin as manufacturing green."*

🔑 Exactly right, and worth generalising: **a tightening is a change to the instrument and needs the
same evidence as a loosening.** Also note the self-caught contamination — its own worker-count
change had inflated the very number it was about to tune against.

⚠️ **`mode: 'serial'` was unmeasuring 45 tests** (three failures cascading across three files);
removing it introduced no concurrency because `fullyParallel: false` already ordered them, and
**39 of the 47 newly-reporting tests pass.**
⚠️ **A per-file `retries: 3` silently defeats a repo-level `retries: 0`** (`order-primitive.spec.ts`).
⚠️ **`trace: 'on-first-retry'` + `retries: 0` wrote ZERO traces** — measured 0 traces against 53
screenshots as the positive control; `retain-on-failure` gave **0 → 53**.

## 🔴🔥🔥🔥 Variant 34 — VALIDATION counts recursively, EXECUTION globs flat

The "Validate Newman collections" step counts collections with `find` (**recursive**); the run step
globs them **flat** (`for collection in *.postman_collection.json` after `cd`).

🔑🔥 **A `newman-collection-path` that satisfies validation can then execute NOTHING and still report
success.** The validator's job is to prove the runner has work — and it is measuring a different
set than the runner uses. Live right now in **docudesk**, which has a second collection at
`tests/newman/` that CI never executes.

🔑 Generalise: **whenever a "validate" step and a "run" step both enumerate, prove they enumerate
the SAME set.** Divergent globbing is invisible in both logs.

## 🔴🔥🔥 FOUR "green" Newman gates assert exactly ONE thing

**hermiq, petstore, portaliq, nextcloud-app-template** each execute **1 request / 1 assertion** —
three still running the untouched `app-template.postman_collection.json` **placeholder**. They pass
because they assert nothing. (decidesk carries that same placeholder as one of its 13.)

🔑 A per-repo "Newman: success" in a fleet dashboard is worthless without the **request and
assertion counts** beside it. Always report five numbers: collections, requests, assertions, passed,
failed.

## 🔴🔥🔥 A TEST THAT PASSED BECAUSE OF A BUG

`waterschappen`'s Add-CTA locator was a page-wide `getByRole(…).first()`. **It only ever matched the
right button because the filter block above it was rendering nothing** — a separate defect. Fixing
that defect broke the test.

🔑🔥 **A green test can depend on a bug.** Expect a fix to *surface* failures, and treat a newly-red
test after an unrelated fix as evidence about the test, not necessarily about the fix.

⚠️ The rendering defect itself: `#header-actions` on `CnIndexPage` — **no such slot exists, and Vue
drops unmatched slot content SILENTLY**, so an entire filter block rendered nowhere with no warning.

## 🔴🔥🔥🔥 THE SPEC PASSED ONLY WHEN IT SAVED A FLOW WITH NO STEPS

openregister's `flow-controls.spec.ts` was called an unstable flake by two agents and by me.
**Wrong — and the wrongness was the clue.** Instrumenting what Save actually POSTs, over 14 runs:

| POST `/api/flows` | outcome |
|---|---|
| `400`, `name=""` | red — a race |
| `201`, `nodes=1` | red — `POST …/run` → **500** |
| `201`, **`nodes=0`** | **GREEN** |

🔑🔥 **Every run that genuinely persisted the step FAILED; every green run was green BECAUSE a race
had already thrown the step away.** A one-node `set-fields` flow cannot run at all — since #2354 a
path must end deliberately and only `StopNode` is terminal. The 20 s poll dressed that up as
*"Run now did not produce a run"*.

## 🔑🔥 "THREE DIFFERENT FAILURE POINTS = FLAKE" WAS THE WRONG READ

I endorsed that inference. The CI evidence: **attempt 1 failed at the SAME place (`waitForURL`) on
6 of 8 runs, always at 23.9–24.6 s** — ~4 s of work plus a 20 s timeout **expiring in full**.

> **A wait that always expires in full is not a slow round-trip; it is something that was never
> going to happen.**

So there was never a slowness signal, and nothing to hide by widening. ✅ The timeouts were
**deleted**, not widened — replaced by response assertions plus 5 s waits against a measured worst
case of **92 ms**. Before: 9/10 red locally, 6/8 first-attempt red in CI. After: **20/20 green
locally, green first-attempt in CI on three separate branches.**

🔑 Scattered failure points are evidence of instability only when the *first attempt* scatters.
Retry-order effects manufacture the appearance of scatter.

## 🔴🔥🔥 CI WAS BLIND TWICE OVER, in ways that compound

1. Traces were written to `test-results-ci/`, which **the shared upload step does not glob**.
2. `trace: 'on-first-retry'` captures the **retry** — so for a flake that passes on attempt 2,
   **every trace on disk was of a GREEN run.**

🔑🔥 Two independently reasonable settings that jointly guarantee you can never see the failure.
✅ `retain-on-failure` + the globbed path.

## ✅ The truncate-the-bundle control, reused and it held

openregister: bundle truncated to 0 bytes → **9 of 13 specs go red**. The 4 survivors are
`object-sharing.spec.ts`, **API-level by declaration**. No blind browser tests in that suite —
which is what makes the 9 credible.

## 🔴🔥🔥🔥 A CONTROL THAT COULD NOT DETECT ITS OWN FAILURE — the deepest instance yet

pipelinq shipped a **"bundle truncation control"** (PR #677) reporting **107 passed / 61 failed** — a
credible-looking result that "proved" the suite could fail. **It never truncated anything.**

Two independent reasons, either alone fatal:
1. Its seed was an `&&` chain; `ci-seed.sh` failed on an unmet `organisation` step, so the
   `truncate` never ran — the run tested a **full bundle on a half-seeded instance**.
2. **Its own readback could not catch that**: both `$(stat …)` calls sit inside the
   `echo "Running seed command: …"` line, so "before" and "after" both printed `3299693`
   **by construction** — and a *successful* truncation would have printed the **identical line**.

🔑🔥 **The control's verification was incapable of distinguishing success from failure.** A negative
control that cannot fail is worth less than none, because it launders confidence.

✅ How to build one that cannot lie: never chain onto the seed; read back **in the same shell, after**
the truncate; best of all **`curl` the SERVED asset and assert `content-length: 0`**; and print the
two numbers so they can be seen to differ.

## 🔴🔥🔥🔥 `eval ${{ inputs.playwright-seed-command }}` IS UNQUOTED — a failing seed exits 0

The shared workflow's seed step evaluates the input **unquoted**, so a seed written as an `&&` chain
is parsed by the step's own shell. Bash's `set -e` **exemption for `&&` lists** then means a failing
first stage skips the whole tail, **exits 0**, and prints `Seed command completed.`

Proven minimal: `bash -e -c 'false && echo TAIL; echo done'` → **exit 0**, TAIL never printed.

🔑 So every repo whose seed is an `&&` chain has been running e2e against a **half-seeded instance**
while the log said the seed succeeded. Filed `.github#192`.

## 🔴🔥 `playwright-coverage-threshold` has NEVER gated — three ways at once

Filed `.github#189`: it emits `::warning::` with **no non-zero exit** (pipelinq sits at **28%**
against a declared **75%** with no effect); the metric is **`testCount / scenarioCount`**, not line
coverage, and never checks that any test *matches* any scenario; and **zero scenarios scores 100%**.

## 🔴🔥🔥🔥 A SKIP GUARD THE SAME LOG DISPROVES — "I could not look" reported as "it is broken"

openbuild's `automations-rbac.spec.ts` skipped 2 tests claiming *"the automation schema slug
collides… CREATE/SAVE 400s regardless"*. **In the very same run, SEVEN tests behind a copy of the
same helper passed**, composing and saving real automations.

The discriminator: `test.use({ storageState: { cookies: [], origins: [] } })` made the `request`
fixture **anonymous**, and the probe's `if (!resp.ok()) return false` converted an **auth failure**
into a **feature-absence verdict**.

🔑🔥 **A probe that returns a boolean cannot distinguish "denied" from "absent".** Make the probe
**authenticate and THROW** on non-OK. And when a skip reason asserts something is broken, check
whether anything else in the same run does that exact thing successfully — the disproof is often
already in the log.

⚠️ Same family, third repo tonight: shillinq skipped 11 tests as *"not available for this
administration"* (the wizard had moved routes) and decidesk skipped two on a **malformed** fixture.

## ⚠️ `trace: 'on-first-retry'` + `retries: 0` — confirmed in a FOURTH repo, with the silencer named

openbuild had never written a single trace. And the reason nobody noticed: **the upload step ran,
matched nothing, and stayed quiet under `if-no-files-found: ignore`.** 🔑 An artifact step configured
to ignore an empty match is a silence generator. ✅ Also confirmed by two agents independently:
**the upload GLOBS ARE FINE** (`test-results/` and `tests/e2e/test-results/` both covered) — the
path was never the defect, and I recorded that wrongly earlier.

## ✅ A truncation control built so it CANNOT lie

After the pipelinq control that never truncated, the correct shape: put the truncation **inside
`ci-seed.sh` under `set -euo pipefail`**, **after** that script's own served-bundle check has already
proven ≥100 KB of `application/javascript`, with `ls -l` **before and after in the same shell**.
🔑 Never chain a control onto a seed with `&&`; assert the **served** asset, not the file on disk;
and print two numbers that can be seen to differ.

⚠️ Honest labelling that goes with it: if the truncated run hits the `globalTimeout`, report it as
*"K passed of N reached"* — never as a complete sweep of N.

## 🔴🔥🔥🔥 A TEST ASSERTING THE ERROR THE BUG PRODUCES — no client could ever get a token

doriath's `ApplicationTokenController::exchange(string $grantType)` — **NC's dispatcher binds
parameters by EXACT name**, so RFC 7523's snake_case **`grant_type` never bound**. `$grantType` was
always `''`, and the endpoint answered **`400 unsupported_grant_type` to every request**. **No client
could obtain a machine token, ever.**

🔑🔥 It hid behind a **passing test asserting `unsupported_grant_type`** — which is exactly what a
wholly broken endpoint returns **for any input**. ✅ The fix ships 7 regression tests, **4 of which
fail against the old controller**.

🔑 Generalise: **an assertion on an error string is satisfied by any failure that produces it,
including total breakage.** Ask of every negative-path test: would this still pass if the endpoint
did nothing at all?

## 🔴🔥🔥 `OCSMiddleware` turns an `OCSController` 403 into HTTP **200**

Measured: `POST /secrets → 200, 181 bytes, ocs.meta.statuscode 403`. A permission refusal is served
as a success envelope, so a collection asserting HTTP status sees a pass and a caller sees nothing
wrong. This is why doriath's Newman collection had **never** met a live app despite "passing"
assertions.

🔑 **For any OCS endpoint the verdict is `ocs.meta.statuscode`, never the HTTP code.**

## ⚠️ RSA-4096 keygen on a 5-second test timeout

`generateKeyPair()` is a **random prime search with unbounded runtime** — measured **105–681 ms over
10 idle samples** against vitest's 5000 ms default, and it lost that coin flip under 42-way CPU
contention. ✅ Fixed with **committed** PKCS#8/SPKI key material imported via `importKey`, so the
4096-bit chunking is still exercised; keygens on the timed path **8 → 1**. Suite 31.8 s → 18.6 s.
🔑 A test whose runtime is a random search is a latent flake even when it usually passes.

## 🔴🔥🔥🔥 A COLLECTION ERROR ZEROED THE ENTIRE SUITE — and looked like an ordinary red job

decidesk: `test.afterEach(async (_args, testInfo)` is **rejected at load time** → **0 tests
collected**, job over in **3 minutes**, presenting as a normal failing job. 🔑🔥 Caught only because
the truncation control's log showed the seed succeeding **and then nothing running**.

🔑 **"Job failed" and "job collected zero tests" are different facts.** Always read the collected
count, not the conclusion — a syntax error in a hook is indistinguishable from a failing suite.

## 🔴🔥🔥 NOTHING WAS EVER SEEDED — and 62 tests skipped BLAMING THE INSTANCE

No decidesk schema carries `seedData`; `global-setup.ts` only logs in, **despite a comment claiming
it provisions a "Gemeenteraad Westerkwartier" fixture**. The specs tolerate this by design —
`test.skip(!first, 'No meeting objects found')` — so **62 tests reported skipped and attributed it
to the environment.** Third repo tonight with the guard-blames-the-instance shape, and the largest.

⚠️ Of 119 skip guards audited, **3 were proven lying**: a seeded schema 404'd and the helper
swallowed the status into `test.skip(!motionId, 'OpenRegister seeding API unavailable on this
instance')`. Fixed so the helper **throws**.

## ⚠️ A LOUD FAILURE IS ONLY LOUD IF IT IS WRITTEN WHERE SOMEONE CAN READ IT

An agent's own seed wrote `::error::` diagnostics to **stdout**, and the caller used
`$(seed_object …)` — **command substitution ate every message**. The step died with a bare exit 1
and no cause. 🔑 Diagnostics must go to **stderr**, or a capturing caller silently swallows them.

## ⚠️ A truncation control that is only PARTIAL — say so

decidesk's control truncated `decidesk-main.js` (14,248,018 → 0 bytes) and **6 of 171 tests still
passed**. Honest caveat the agent supplied: **five of the six live in admin settings**
(`decidesk-settings.js`, untouched) and the sixth asserts the Nextcloud app bar — so **zero
SPA-dependent tests passed without the SPA**. A complete control must truncate **all four** entry
bundles. 🔑 Report which bundles a control actually zeroed, or the survivor count reads as a
stronger claim than it is.

⚠️ Second-order effect of the CVE fix, worth knowing though it did not bite: `php_codesniffer`
**3.13.6 reclassifies 97 pre-existing SPDX-header findings from warning to ERROR**. Verified across
all 16 — **no repo currently fails phpcs**, so the bump landed cleanly, but a repo with those
findings would fail on the security fix.

## ⚠️ A green assertion over a store the collection could never WRITE to

docudesk's Newman was 19 failures because `newman-seed-command` **was never set**, so the
OpenRegister object-type bindings were never provisioned. 🔑🔥 The two requests that **passed** were
the two handlers that **catch `RegisterNotConfiguredException` and return an empty list** — green
assertions over a store the suite could not write to. ✅ 19 → **0** after seeding (#395, merged).

⚠️ Same repo: **58 requests / 122 assertions have never executed once** — roughly *twice* the suite
that does run — because validation counts collections **recursively** while the runner globs
**flat**.

## 🔑 "Missing required" does NOT predict a 400 — missing-required-WITHOUT-A-DEFAULT does

The agent nearly shipped a fix on the wrong rationale and caught itself. The discriminator: one seed
omits a required property and still returns **201**, because that property has
`default: "meeting-outcome"`. Another omits a required property with **no default** and 400s.

⚠️ Related, from the same sweep: **a 405 is almost always a CASCADE, not a defect** — an undefined id
makes the URL miss its route and hit the GET-only SPA catch-all. **Counting 405s as defects badly
overstates the work.**

## 🔴🔥🔥🔥 A MOCK MORE PERMISSIVE THAN THE REAL COLLABORATOR hid a total write failure

shillinq: `saveObject(): ObjectEntity` and `find(): ?ObjectEntity` — **never arrays** — while the
service under test checked `is_array()` and threw. **Every write threw; every found row read "not
found."** The existing unit tests passed throughout **because their fake returned ARRAYS**.

🔑🔥 **A test double that accepts more shapes than the real collaborator turns a total outage into a
green suite.** Pin doubles to the declared return type, and prefer the real object where it is
dependency-free. ✅ The new test fails on the parent commit with the exact production message.

## 2026-08-08 — the 81 unimportable seeds, CATEGORISED (shillinq). 39 structural + 42 incomplete

Ran `node tests/validate-seeds.js` at shillinq `2f87337`: **81 (baseline 81)**. The output names every
schema, every missing field, **and which fragment(s) declared it** — and that last column splits the
81 into two causes that need *opposite* fixes.

**Cause A — 39 seeds / 8 schemas: ADR-037 `required` CONCATENATION.** A schema declared in 2+
fragments gets its `required` lists concatenated by `SettingsService::deepMergeConfig()`, so the
effective schema demands **both vocabularies at once**:
- `Budget` ×8 — needs `boekjaar, geautoriseerd_bedrag, programmaStructure` **and** `budgetName,
  totalAmount, fiscalYear, status`.
- `Verplichting` ×4 — needs **`verplichtingsnummer` AND `verplichtingNummer`**: the same field under
  two spellings. The whole bug in one line.
- `Contract` ×7 · `Resource` ×7 (3 fragments) · `SalesOrderLine` ×4 · `DepositPayment` ×4 ·
  `Service` ×3 · `SalesOrder` ×2.

⚠️🔥 **Making `required` union-dedupe is a FALSE fix.** Dedupe only helps where the lists *overlap*;
`boekjaar` vs `fiscalYear` and `verplichtingsnummer` vs `verplichtingNummer` are **divergent**, so
after a union they are still both required. It would move the number slightly and leave the defect —
a fix that looks like one because the metric is a count. The real fix is **one vocabulary per schema
name**: merge the declarations, or split a genuinely-double concept into two schemas.

**Cause B — 42 seeds / 20 schemas: the seed is simply incomplete** (single fragment, coherent
schema). Many are ONE field: `Account`×3 `lifecycleState` · `AnalyticalDimension`×3 `dataType` ·
`Programma`×2 `lifecycleState` · `SBRDocumentType`×2 `filingState` · `Reserve` `soort` ·
`Begrotingswijziging` `nummer`. Cheap wins; each one lets `BASELINE` drop.

**Cause C — why nobody noticed**: `ImportHandler` only **warns** and `occ app:enable` **exits 0**, so
a broken seed is invisible until an endpoint merely *looks empty* — `GET /api/v2/calendars` returned
`200 {"calendars":[]}` and the bookings collection failed against calendar code that was never wrong.

🔑🔥 **A count-shaped metric hides its own composition.** "81 failing seeds" reads as one backlog; it
is two problems, one mechanical and one a product decision, and the *only* thing that separated them
was a field the checker already printed and nobody had grouped by. **Before burning down a number,
group it by the column that names its cause.**

## 2026-08-08 — an unquoted `eval` meant A FAILING SEED EXITED 0 — and there were THREE seed steps

`.github#192` / PR #212. The reusable workflow ran the seed through an unquoted `eval` and **never
checked its status**, so every downstream assertion ran against an **unseeded store**.

🔑🔥 **`eval` was RETAINED deliberately — the defect was the QUOTING, not the eval.** Measured what
the 16 apps actually pass: 16 pass a bare `ci-seed.sh`; nldesign passes a bare `occ config:app:set`;
**launchpad passes `OC_PASS=… php occ user:add … || true`** — an assignment prefix plus a `||` list.
A bare `"$SEED_COMMAND"` would exec launchpad's string as **one argv word**. *Removing* the eval
would have broken a consumer.

🔑🔥 **Because the test EXECUTES the shipped step bodies instead of grepping them, it found a THIRD
seed step nobody had counted** — the Newman job's own `Seed test data`, whose comment claimed *"Use
eval to support complex commands with pipes or &&"*. **openbuild passes it
`php occ app:disable openbuild && php occ app:enable openbuild` — the defect, live, today.**

⚠️ **`launchpad`'s `|| true` still makes its seed unable to fail.** Consumer config, unmodified —
open decision.

## 2026-08-08 — a test GREEN LOCALLY and RED IN CI: NC installs an XML entity loader

`simplexml_load_file()` returns **`false`** once NC's `lib/base.php:589` installs its entity loader.
A test that parses XML passes under bare CLI and fails under the hardened runtime. Same family as
[[nc-autoloader-hijacks-app-namespace-in-container-tests]]: **the NC runtime is not the PHP
runtime**, and a local green says nothing until you reproduce it under `base.php`.

**opencatalogi final: 12 → 7 gates.** Closed 39/40/51/60; gate-50 9→2 (both FPs). 4 PRs merged
(#828 security, #825 php floor 8.0→8.3, #826 accessible names across 37 locales, #827 publiccode).

## 2026-08-08 — the 122 NEVER-RUN Newman assertions, actually run. THREE vacuous-pass mechanisms.

Both docudesk `tests/newman/` collections executed for the first time. **Positive control first**: a
scratchpad copy with `/api/health` repointed to a wrong path → **exit 1, 3 assertions failed**.

⚠️ **The control also proved the central mechanism by accident: the WRONG URL returned `200 OK,
19.64kB` and `✓ Status is 200` PASSED.** Only the JSON parse caught it. **Nextcloud's SPA fallback
serves 200 + HTML for unknown subpaths (POST → 405 + HTML), so a status-only assertion passes against
a route that does not exist.**

**Results:** collection 1 → exit 1, 12 pass / 3 fail. Collection 2 → **107 declared, 88 executed, 19
never ran**; of the 88: **28 genuine pass, 49 fail, 11 skipped-but-counted-as-passing**.

### 🔴🔥🔥🔥 Collection 1 sends `OCS-APIRequest` ZERO times — every write was rejected before reaching a controller

Isolated by matrix: `POST /api/pdf/render` with Basic auth → **400 (real handler)** *with* the header,
**412 CSRF** without it. Cookies irrelevant (the agent first blamed newman's cookie jar and
**refuted its own hypothesis**). **24 assertions.** So that collection **has never once exercised a
write path, by construction.** Diagnostic re-run adding *only* that header: **412s → 0, genuine passes
28 → 48, failures 49 → 29.**

### Three distinct vacuous-pass mechanisms in one suite

1. **`pm.test.skip()` counts as NON-FAILING** (11 assertions) — the collection's own guard,
   `if (code===500||code===400) { pm.test.skip('register not configured'); return; }`, **converts a
   seeding failure into green.**
2. **Status-only assertions pass on the SPA fallback** (above).
3. **19 assertions NEVER RAN** — after `pm.test.skip(); return;` or an uncaught `pm.response.json()`
   throw, the rest of the script is unreachable. Neither passed nor failed: **the denominator just
   shrinks to 88.**

⚠️ Also: two `401 without auth` tests are **defeated by newman's shared cookie jar** (bare curl gets a
correct 401) — they can never detect a missing auth check. And the collection **asserts
`Status code is 500` as expected behaviour in two places.**

🔑 The agent **refuted one of its own predictions**: `GET /` *does* exist (`dashboard#page`,
`routes.php:220`), so the non-existent-route tally is **10 requests / 40 assertions, not 11 / 41**.
It also found a 4th dead route (`api/anonymization/batch/{batchId}` bare).

⚠️ **Correctly REFUSED to run `ci-seed.sh`** — it force-reimports the register on the **shared** dev
instance other agents were using (live spectr data, 12 documents). **27 assertions left unsettled and
flagged**, rather than resolved by trashing a shared environment.

⚠️ **Load-bearing caveat it disclosed itself**: docudesk is **bind-mounted from the main checkout**,
which is **67 commits behind / 4 ahead** of `origin/development` (127 files, ~21k lines). It verified
the route-level findings are byte-identical in both trees before generalising.

### ⚠️ It left a live admin app password; I revoked it

Token **6469** (permanent, `cli`, created 14:38:50) — revoked, verified absent. Sessions 6470–6474
(PostmanRuntime/curl) derive from it. 🔑 **21 OTHER permanent admin tokens remain** on the shared
instance, dating to 18 June — not mine to revoke, but worth a sweep.

🔑🔥 **My own error while doing it**: filtering `t.get('type') != 'temporary'` matched **all 618
tokens**, because `type` is an **int (0/1)** in the JSON output, not a string. A comparison against
the wrong type silently selects everything — the same shape as every wrong-grep in this file, and it
would have had me revoking hundreds of tokens on a shared instance if I had acted on the count.

## 2026-08-08 — `EXIT=1` while stdout said `OK` — the byte was a MISSING COVERAGE DRIVER

Verifying decidesk#434's can-fail proof, the coordinator's PHPUnit run returned **`EXIT=1` with
`OK (7 tests, 52 assertions)` on stdout**. The exit code reflected the **absent coverage driver**, not
a test failure. 🔑 *"Had I read the exit code alone I'd have reported a passing suite as broken."*

🔑🔥 This is the **mirror image** of every other exit-code trap recorded today (gate-19's count-as-status,
`exit N` = failing-gate count, `gate19_exit=255` vs stdout 404, piping to `tail`). Those made a failure
read as a pass; **this one makes a pass read as a failure.** The rule survives both: **the exit byte is
a claim, stdout is the evidence — reconcile them before believing either.**

✅ **decidesk#434 independently verified** by a second agent, not taken on the author's account: both
`@spec` anchors resolve to real headings; `#[AuthorizedAdminSetting]` on **both** `update()` and the
delegating `create()` (NC middleware evaluates attributes on the **dispatched** method only, so
delegation does **not** inherit posture) — net privilege change **zero**; and it rebuilt the pre-fix
tree itself to reproduce the identical `ReflectionException` the live 500 produced.
⚠️ **Held from merging: both PHPUnit legs were still `in_progress`** — which is where its new tests run.

## 🔑🔥🔥 2026-08-10 — TWO PLAYWRIGHT CONFIGS: CI ran one, gate-19 read the other

launchpad had **two** configs. The shared workflow resolves
**`<playwright-test-path>/playwright.config.ts`** — which selected a **4-test
subset** — while **gate-19 parses the ROOT config**. Nothing compared them, so
the gate counted a suite nobody ran: **4 of 107 tests executed, and only 9 of
117 `@e2e` anchors sat in files CI ran.**

✅ **The structural fix**: delete the subset config and point
`playwright-test-path` at a directory with **no config**, so the workflow falls
back to the **root** config — *the same file gate-19 parses*. Its `testIgnore`
is then simultaneously "what CI skips" and "what claims no coverage", and the
two **cannot drift without editing one file**. Excluded specs stay runnable via
configs gate-19 does not read — **withholding credit and removing the ability to
run are different acts.**

After: **62 of 115 tests execute · 104 of 137 anchors in executed files · 80
scenarios with a real test behind them (was 4)**. gate-19 258 → 249, decomposed:
scope fix alone **+11 (the honest increase)**, new tests **−20**.
🔑 Positive control on the measurement itself: deleting one `testIgnore` entry
moved 249 → 241 — **exactly its 8 anchors** — and restoring returned 249.

## 🔑🔥🔥 A COMBINED MUTATION RUN CANNOT SEE A PAIR THAT CANCELS

Planting **7 mutations at once** turned 7 of 8 tests red. The eighth stayed green
because **M3 (list stops filtering revoked) was MASKED by M6 (revoke
hard-deletes)** — the unfiltered query saw an already-empty row. Planting **M3
alone** turned it red immediately.
🔑 **Mutate one at a time, or a defect pair that cancels will read as coverage.**

⚠️ Two more "green for the wrong reason" tests found the same day: two
Add-Dashboard specs **named** `allowUserDashboards` and **set nothing** — green
only because another spec had left the flag on — and one **defaulted to
"expect visible" when the settings read failed.**

## 🔑🔥 `assertEqual(x, [])` PASSES WHEN NOTHING HAPPENED

Writing the tests for that fix, **all three initially passed vacuously**: `git mv`
fails when the destination directory does not exist, the harness swallowed the
error, so they diffed an **empty change set** and "no security findings" was
trivially true. **Only the one assertion demanding a NON-EMPTY result caught
it.** Fixture now raises on a failed `git mv`.

🔑 Every emptiness assertion needs a sibling that fails when the fixture did not
run. Otherwise it measures the harness — same family as
[[my-own-measurements-outran-their-evidence]].

## 🔥🔥🔥 A Newman collection that RUNS in CI — with ~70% of it SKIPPED BY CONSTRUCTION

doriath `tests/integration/machine-secret-api.postman_collection.json`. Unlike the
6 waivers disproven for naming another repo's suite, this collection **exists in
doriath AND is genuinely executed** by CI (`enable-newman: true`; the shared
workflow globs `*.postman_collection.json`). **Only folders 1–3 ever run.**

🔑🔥 **Folders 4 ("Seeded machine flow") and 5 ("Machine leases") are 100% dead.**
Every assertion is wrapped:
```js
const seeded = !!pm.variables.get('seededAppId');
(seeded ? pm.test : pm.test.skip)(...)
```
`seededAppId` is empty by default, and **the shared workflow cannot supply it** —
it passes only `base_url` / `admin_user` / `admin_password` (snake_case, which
this collection never reads). The only thing that sets `seededAppId` is
`tests/integration/run-newman.sh`, **which CI does not run**; doriath sets no
`newman-seed-command` and no `newman-environment-path`.
**So by-name resolve, envelope shape, ciphertext-only, ETag-304, updated_since,
write-back and cross-vault-404 report as SKIPPED — never passed.**

⚠️ **Three cited requests DO NOT EXIST anywhere in the collection**: ambiguous-name
409, jti-replay, pending-application. Nor any throttling assertion — the only
literal `409` is `pm.expect([200,409])` in the lease-renew test.
🔑🔥 **The collection's own `info.description` claims it "locks … 409-with-
candidates" and "brute-force throttling"** — and the spec Requirement prose
repeats the overclaim. **A suite's self-description is marketing, not evidence.**

✅ The PHPUnit halves are real: all 5 cited classes exist, are in the `Unit Tests`
suite, and every cited method asserts the claimed thing — so **15 of 16 waivers
still stand, but 11 rest ENTIRELY on the PHPUnit leg.** Strip that citation and
they collapse exactly like the earlier 6.
🔑 **`pm.test.skip` is the Newman-shaped version of the whole lesson: skipped is
not passed, and nothing counts the difference.** Always compare the SKIP count,
not just failures.

## 🔑 An endpoint reading raw `php://input` is UNCOVERABLE BY CONSTRUCTION

procest's file-local `jsonBody()` helper reads `php://input`, **which no test can
populate**. Building an endpoint on it makes it untestable by design — the agent
deliberately used `IRequest::getParam()` instead. 🔑 Before "why is this
untested", ask **whether it CAN be tested**.

## ⚠️ RECONCILES the Newman cookie-jar contradiction
portaliq: *"Nextcloud resolves a session cookie **before** the Authorization
header, which silently turns '403 for a non-admin' into a 200."* Earlier the same
night a jar **without** Basic returned `997 not logged in`.
🔑 Both hold: a **valid** session cookie outranks Basic; a **stale** one
authenticates nobody. The mitigation is the same either way — **per-identity
cookie jars plus an `assertCallerIs()` against `/ocs/v2.php/cloud/user`.**

## ⚠️🔥 launchpad's NEWMAN job has NO FRONTEND BUILD STEP

Unlike the Playwright job, the Newman job never builds, so
`js/launchpad-main.mjs` is **never on disk** — an assertion expecting that string
in the HTML **cannot pass, ever**. 🔑 A per-job build gap makes a correct test
permanently red for a reason that has nothing to do with the code.

## ⚠️🔥 A regex built from a route string is a LATENT FALSE-PASS
CodeQL high-severity, in **test** code: `new RegExp(route.replace(/\//g, '\\/'))`
escapes `/` but **not `\` or regex metacharacters**, so a `.` in the route
**matches anything**. 🔑 A matcher that is too permissive passes for the wrong
reason — the same family as an assertion that cannot fail.

## 🔴🔥🔥🔥 Newman + Playwright ran to completion against a box with NO OpenRegister

zaakafhandelapp **#338**. `nextcloud-test-refs` is not just the PHPUnit matrix —
`quality.yml` uses **`fromJSON(...)[0]` as the SERVER for the Newman *and*
Playwright jobs**. Unset, it defaulted to **stable31**, which OpenRegister
(min-version **32**) cannot run on. **And the callee downgrades a failed
`app:enable` to a `::warning::`**, so both suites ran to completion on a server
where the app was never installed.
🔑🔥 **Newman printed a credible 54-assertion tally in which everything 404'd.**
Fixed to `["stable32","stable33"]` + `info.xml` floor 28→32 — **Playwright went
fail → pass with 10m54s of real specs**.
🔑 A default that is *wrong* is worse than one that is missing: the run looks
complete.

## ⚠️🔥 portaliq's "all 58 green" carries a LATENT FALSE-GREEN in its tests

I reported portaliq as the first app fully green. True at gate level — but its
merged e2e tests contain an anonymous-caller assertion reading **HTTP status**,
when **OCS signals "not logged in" as HTTP `200` with `ocs.meta.statuscode: 997`**.
It passes today for a **version-dependent** reason, not because it discriminates.
🔑🔥 The correct form reads the **resolved uid** (`ocs.data.id`): version-
independent *and* discriminating — **if a cookie genuinely leaked it would read
`admin` and still fail.** Fixed in launchpad; **portaliq still carries the fragile
version.** Follow-up, flagged not silently left.
🔑 **A guard that FIRES is not the same as a guard that is RIGHT ABOUT WHY.**

## 🔴🔥🔥🔥 A test named "RSA-4096" PASSES AT 2048 — lowering a key floor was silently green

doriath. Nothing asserted a **generated** key's bit length (ADR-003 puts keygen
in the browser, so the waiver's "enforced in the key-generation service" named a
service that does not exist).
🔑🔥 **Setting `RSA_KEY_BITS = 2048` left ALL THIRTEEN pre-existing `rsa.spec.js`
tests green** — including the round-trip block **literally named "RSA-4096"** and
the `generateKeyPair` PEM-shape test — because **PEM shape and re-importability
hold identically at 2048.** Halving the key strength was a change no test could
see.
✅ Fixed by measuring the key itself: WebCrypto `modulusLength` **and** the
exported DER modulus, plus the 65537 exponent, asserted **`>= 4096`** to match
"may only increase".
🔑 **A test named after a property does not test that property.** Assert the
number, not the shape.

## ✅ An invariant NO API-shape test can see: offline-cache eviction
Suite revocation blocks access server-side, but **an already-decrypted local copy
stays readable after the user is told it is inaccessible.** The HTTP call
succeeds identically either way, so only a store-level test catches it. Removing
the evict fails that test **and nothing else**.

## ⚠️🔥 `storageState: undefined` is NOT an empty jar
Option merging reads an explicit `undefined` as **"not supplied"** and falls back
to the **project default** — the very inheritance being guarded against. An agent
cited a real measurement of the *bug* as evidence for the *fix*. Correct form is
`{ cookies: [], origins: [] }`. 🔑 **Evidence of the bug is not evidence of the
fix.**

## 🔑🔥🔥🔥 THE THESIS: a green assertion is worth only what its FAILURE MODE is worth

launchpad, the sharpest of the session. `WidgetApiController` has **two
independent `ResponseHelper::forbidden()` returns a few lines apart** — the share
check and a role-feature widget allow-list — with **byte-identical bodies**
`{"error":"Access denied"}`. A coordinator read the first, stopped, and
attributed the 403 from **a body that cannot distinguish them** — *"the same 'a
status code cannot tell you who asked' error I'd been applying to everyone else's
work, in a different costume."*

Actual cause: a fixture installs a restrictive `allowedWidgets` row, **16 spec
files** reference it, and `workers:1, fullyParallel:false` means it was **in
force whether this file asked for it or not**.

🔴🔥🔥 **And the control arm had been PASSING THE WHOLE TIME FOR THE WRONG
REASON.** It expects a 403; the *unrelated* branch supplied one. **The control was
green while proving nothing whatever about share permissions** — and it only
surfaced because the arm beside it could still fail.

✅ Correct repair: pin the allow-list in the file's own `beforeAll` and make
**both arms use a widget the restriction allows**, so branch 2 is constant and
**the share level is the only variable**. The refusal at `view_only` is
attributable *because the same widget succeeds for the same user at `full`*. Plus
a probe asserting the share row reads `full` before the add, so a future failure
**names its own cause**.

📊 **THREE false greens found in one day by one method — the OCS status check,
the inherited cookie jar, and a control satisfied by an unrelated branch. ALL
THREE HAD PASSED CI.**
🔑🔥🔥 **None could have failed for the reason it named.** That is the whole
programme in one line: *show it CAN fail, for the RIGHT reason, before believing
it passed.*

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (7)

- [[a-flag-that-was-never-set-suppressed-6-tests]]: openconnector's storage_migrated was never set on a fresh install, so 6 e2e specs skipped forever and hid a live 500. Fixing the flag turned a green E2E leg red — and the unit test that should have caught the 500 was green because it stubbed the call AFTER the one that throws.
- [[a-skipped-case-that-set-a-flag-nobody-read]]: openregister's newman flow-engine suite set `<case>_skipped` and never read it, so hermiq's only engine-level coverage was skipped in every CI run while the suite reported green. Plus: a Vue-2 router walk in a Vue-3 app, silent behind .catch(() => undefined).
- [[app-versions-fixture-forge-and-3-install-bugs]]: app-versions: a fixture-forge e2e harness caught 3 install/security bugs no unit test or UI check had — incl. OC_App::setAppTypes removed = EVERY install crashed on NC34
- [[builder-e2e-green-is-not-engine-green]]: 12/12 flow-builder e2e passed while the flow ENGINE was dead — openregister's vendor/ was empty, so every run failed; a canvas suite never executes a flow
- [[e2e-blocked-by-globalsetup-race-and-zombie-workflow]]: e2e was unrunnable fleet-wide for two unrelated reasons: a global-setup navigation race that timed out on a header it reported VISIBLE, and a workflow disabled in Feb as broken that got re-enabled and startup_failed every PR
- [[idempotent-seeder-hides-a-property-rename]]: A create-only idempotent seeder finds stale objects by key and skips them, so a property rename leaves every fixture orphaned while the seed prints success
- [[nc-autoloader-hijacks-app-namespace-in-container-tests]]: Once lib/base.php loads, NC's app autoloader resolves OCA\\<App>\\* to the INSTALLED app — so a unit suite run in the dev container tests the DEPLOYED code, not your working copy. CI is immune only because it deploys the code under test first.

<!-- MEMBERS:END -->
