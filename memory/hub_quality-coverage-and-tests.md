---
name: hub_quality-coverage-and-tests
description: "Coverage ratchet mechanics, tests that cannot discriminate, mutation testing, e2e/Newman/axe suites and gate-19 coverage"
metadata:
  type: reference
  node_type: hub
  hub: quality-tooling
  visibility: public
---
# Coverage And Tests

**Belongs here:** the coverage ratchet and its baseline, @covers vs @uses, tests that pass with and without a fix, mutation testing, e2e/Newman/axe suite behaviour, gate-19 @e2e coverage.

**Not here:** PHPMD counts and baselines → [[hub_quality-phpmd]]; hydra-gate scoping and CI verdict reading → [[hub_quality-gates-and-ci-verdicts]]; static analysers and frontend lint → [[hub_quality-analysers-and-lint]]

## Coverage / spec enforcement (moved from MEMORY.md 2026-07-13)

- [CI PHPUnit env ≠ deployed container](reference_ci-phpunit-env-vs-deployed-container.md) — verify the CI way.
- [opsx strictly](feedback_opsx-strict-workflow.md); [no PR/merge tasks in opsx](feedback_opsx-no-process-tasks.md); [Hydra skills for spec/apply](feedback_use-hydra-skills-not-generic-agents.md).
- [Coverage gates + racing-PR](reference_coverage-enforcement-and-racing-prs.md); [Playwright UI-only, Newman API](feedback_playwright-ui-only-newman-api.md).
- Gate-19 — [annotation mechanics](reference_gate19-e2e-annotation-mechanics.md); [live-verify reality](reference_gate19-live-verify-deploy-reality.md).

## 🔑 Retargeting a source-grepping test is not weakening it

`ProcessingActivityCatalogueTest` greps the audit-pack writer's **source text** for marker strings.
When an extraction moves those strings into new collaborators the test breaks — the honest fix is
to widen it to read every file the responsibility now spans (plus `assertFileExists` per file),
keeping all original assertions. **Check whether a sibling guard still holds**: its partner globs
`lib/Controller/*Verwerking*Controller.php`, and the new class landed under `lib/Service/`, so it
did.

## 🔴🔥🔥 NAMED PATTERN — *the test supplies the precondition production can no longer produce*

**openregister#2339**: the PDF→ODT anonymisation fallback is **unreachable**. `$strict` is never
read, `REASON_VALIDATION_FAILED` is **never constructed anywhere in `lib/`**, and
`PdfOdtFallbackOrchestrator::attempt()` rethrows unless the reason is exactly that. **Its tests
hand-construct that exception at eight call sites** — green over a subsystem production cannot
reach.

🔑🔥 Same family as: launchpad's `method_exists`-guarded restore · decidesk's **three** never-executed
branches (`PublicationRepository:258`, `OpenCatalogiPublisher:125`, `MeetingFolderListener:91`) ·
larpingapp's 17 specs asserting a non-existent seeded object. **A test that constructs its own
trigger is the same failure as a stub looser than production** — it makes a class of assertion
unwritable while reading as coverage. Worth a gate.

## 🔑 A test that passes WITH AND WITHOUT the fix does not discriminate — say so

Two new `DoesNotExistException`→404 tests pass either way, because a pre-existing
`catch (\Exception)` already caught it. They pin the behaviour but prove nothing about the change,
and the agent reported that rather than counting them as evidence. ✅ The discriminating evidence
was **mutation testing**: `isDocuDeskAvailable→true` killed 3 tests, `normaliseTemplateId→passthrough`
killed 8, `render`-error→`''` killed 2 — each including a *controller* test, proving the controller
genuinely drives the renderer.

## 🔑🔥 `@uses` vs `@covers`: tests that EXERCISE code without CREDITING it

One agent's new tests moved coverage **29.26 → 29.26 — not at all**. Another's moved it to 29.69 by
crediting **196 statements that were already being exercised** but attributed via `@uses` instead
of `@covers`.

🔑 **A coverage number can understate real coverage purely through annotation**, so "coverage did
not move" is not evidence the tests are worthless — and conversely, a coverage *gain* can be pure
re-attribution with no new assertion behind it. **Check which of the two you have** before claiming
either.

⚠️ **CI measures with `xdebug`; local runs often use `pcov`, and the two differ on statement
counting.** Do not commit a coverage baseline from a local measurement — let CI set it. One agent
nearly shipped a baseline of 77.18 that would have turned `development` red against CI's measured
77.6.

## ⚠️ Version-targeting mismatch between a theme and its e2e matrix

nldesign #212's two failures are its **own new guards**: the theme was written and measured against
**NC34** (a code comment says `.header-appname` "does not exist on NC34") while e2e runs
**stable31/32**. 🔑 A selector that correctly does not exist on the authored-against version will
fail on an older one — **check which NC version a UI change targets against which the suite runs**
before treating the failure as a defect.

## ✅ The mutation test done RIGHT — one variable, predicted outcome, per-fix attribution

pipelinq #693 fixed four e2e specs. Rather than claiming all four, the agent cut a branch from the
PR head reverting **one variable only** (a settings-foldout selector) and ran it through CI:

| spec | development | PR | mutation |
|---|---|---|---|
| `pipelines.spec.ts:13`/`:35` | FAIL | pass | **FAIL — went red** |
| `products.spec.ts:34` | FAIL | pass | pass |
| `returns.spec.ts:36` | FAIL | pass | pass |

🔑 The two predicted specs went red and the others stayed green, **attributing each fix to its own
cause** instead of to the PR as a whole. That is the difference between "my change fixed four
tests" and knowing which change fixed which.

## 🔑🔥 A "passing" assertion that was STRUCTURALLY IMPOSSIBLE — a dead test, not a green one

Before changing `returns.spec.ts`, the agent checked whether it was weakening an assertion. The
original asserted `role="radio"` — and **there is no `role="radio"` anywhere in the component
library**; `CnActionsBar` renders `<div role="group">` with `<button :aria-pressed>`. So the
assertion could never have passed against real markup.

🔑 **Before "fixing" a failing assertion, ask whether it could ever have succeeded.** An impossible
assertion and a legitimately failing one look identical in a report.

## 🔴🔥 The coverage ratchet is RACY against a moving `development`

An agent bumped openregister's `.coverage-baseline` to the value CI had computed on `development`.
By the time its PR ran, development had moved (**16030 → 16038 tests**) and the merge base measured
**58.88** against the pinned **58.93** — `FAIL: dropped by 0.05%`.

🔑🔥 **A pinned coverage constant is a moving target while the base branch churns.** Any
long-running PR that bumps the baseline can be invalidated by an unrelated merge before it lands,
and the failure looks exactly like the PR losing coverage. ✅ Read the baseline from the **merge
base you are actually testing against**, immediately before the final push — or fix
`coverage-guard.php` to compare against the merge base rather than a committed constant.

⚠️ Paired trap from openconnector: **a baseline that is too LOW fails as hard as one too high** —
the push job runs `--update-baseline` and fails on a non-empty `git diff`. Its file said **60.64**
where CI measured **60.65**.

⚠️ And the measurement itself is tool-dependent: **CI uses `xdebug`, local runs often use `pcov`,
and the two differ on statement counting.** Never commit a baseline from a local measurement.

🔑 Related, from the same night: a coverage number can move purely through **annotation** — one
agent's tests moved it 29.26 → 29.26 (nothing), another's moved it by crediting **196 statements
already being exercised** but attributed via `@uses` instead of `@covers`. **A coverage gain can be
pure re-attribution with no new assertion behind it, and a flat number can hide real new tests.**

## 🔴🔥🔥 The coverage constant is asserted by TWO jobs checking OPPOSITE things

The PR job fails on a **drop**; the push job fails on **staleness** (it runs `--update-baseline` and
fails on a non-empty diff). Between them, and against a base branch that moves:

> **There is no value a PR author can commit that is guaranteed correct when it lands.**

Measured: a bump to 58.93 failed as `current 58.88 / dropped 0.05%` because development moved
16030→16038 tests; while pinning 58.88 it moved **two more commits**. ✅ The fix belongs in
`coverage-guard.php` — compare against the **merge base**, not a checked-in constant.

## ❌❌ "MEASURED IDENTICALLY TWICE" IS THE WRONG INSTRUMENT — and the non-determinism did not exist

I set "measure it twice, identically" as the bar for trusting a coverage number, and reported
openbuild (58.83/57.43/57.43) and larpingapp (71.73/70.04/70.04) as **non-deterministic**. Both wrong.

**Those were three samples from three DIFFERENT COMMITS**, not three measurements of one thing.
Same-SHA control: **5 independent pairs, all byte-identical, zero counterexamples** (decidesk
`bad37cc8`/`20abb129`/`72b39004`/`481df6fe` at 8687/15065 twice each; opencatalogi `93eab796` at
7782/11010 twice).

🔑🔥 **Repetition across DIFFERENT commits only tells you the code did not change.** The tell that it
was code, not flake: the **statement TOTAL** moved (13971→13988→13987). *Flaky measurement moves
`coveredstatements` while `statements` holds still.* The `8034 → 8229` step is a commit adding a
349-line test file.

## 🔑🔥 THE INVARIANT OUTLIVED ITS ENFORCEMENT MECHANISM

Root cause of the coverage race: while the job **auto-committed** the value, *"file equals
measurement"* was an invariant a **machine** maintained. That push was removed when rulesets
rejected it (#61) — **and the invariant it maintained was left behind**, becoming a human obligation
against a moving target.

🔑 **When you delete an automation, delete the invariant it existed to maintain** — or it silently
becomes someone's impossible manual duty. Worth checking wherever a bot used to write to a repo.

⚠️ Two more corrections to my brief: it was **6 repos, not 5** (doriath too), and **not one failure
was a coverage DROP** — every red was the *stale* direction, and PHPUnit was green in all 16. The
"PR fails if below" arm had never fired.

## ✅ The fix, proven BOTH ways on live PRs — and the old guard was strictly weaker

`--against=<clover.xml>` names a report measured at the **merge base**, which is immutable for a
given head so it cannot go stale; both numbers come from **one xdebug run**, so the pcov/xdebug
difference cancels.

| PR | result |
|---|---|
| unchanged | `OK: coverage unchanged against the merge base` — 1020/1422 vs 1020/1422 → **pass** |
| deleted a real 21 KB test | `FAIL: coverage dropped by 0.07%` — 1020/1422 → 1019/1422 → **fail** |

🔑🔥 **The old guard would have PASSED that drop** — 71.66% is well above the committed floor of
67.68%. Verified separately on real openbuild artifacts: the old guard exits 0 on a genuine **1.44%**
regression. A ratchet against a stale floor is not a weak ratchet; it is an absent one.

⚠️ The push-side job was **deleted, not downgraded** — a push to a mainline branch is the *result*
of an already-gated merge, so it can only produce a mainline no PR can turn green. *"A job that can
no longer fail is the renders-like-a-pass shape."*

⚠️ Trap: a monitor twice reported a green PHPUnit leg **that was not the guard's designated leg**
(stable32 vs stable31) — nearly a false proof. **Per-leg gating means "PHPUnit is green" is not a
statement about the leg you care about.**

## 🔥🔥 A SEED STEP THAT CREATED NOTHING AND EXITED 0 — for a TRUE reason

openbuild's `newman-seed-command` was
`php occ app:disable openbuild && php occ app:enable openbuild`. **Nextcloud runs
repair steps on install and upgrade, NOT on disable/enable of an already-installed
app**, and the dedicated `openbuild:seed-hello-world-fixture` command was never
invoked. Disable/enable genuinely succeeds — **so the step was green for a true
reason while leaving the instance unseeded.**

Proven by **logging the register from inside the suite**: the only Applications
present were the three the collections created themselves; **no `hello-world`
existed**. Four collections open by locating it, so `application_uuid` stayed
empty and every later URL interpolated an empty segment — **one cause wearing
many hats** (45×404, the `//` and trailing-`/` and `null` shapes).

🔑 Replacing it with the real seed made the step **FAIL** — which was the proof
it finally does something. ⚠️ `?filter[slug]=` is **not** an OpenRegister filter:
OR reads `filter` as a data property and says so (`"ignoredFilters":["filter"]`).
Measured: `filter[slug]` → 0 rows · `_filter[slug]` → **30 (UNFILTERED)** ·
`slug=` → 1. The "working-looking" variant returned everything.

## ✅ The axe scope-is-not-a-mute check is ALREADY AUTOMATED

`.github#161` (re-landed as **#168**) scopes axe to the app's own DOM, and **the
runner proves the scope every run**: it injects a violation **inside** the
container and asserts axe reports it, injects the same one **outside** and
asserts it does not, and treats **a selector matching nothing as a hard
failure**. That built-in control is what makes enabling axe safe — no baseline
needed. 🔑 **Never add a rule/fingerprint baseline for axe**: DOM scoping
excludes *territory*, a fingerprint list suppresses *findings* including future
ones on our own markup (the PHPMD-baseline failure mode).
⚠️ **Check the include selector per app**: docudesk mounts on `#docudesk-app`,
and the default `#content-vue, #content` **would** match core's wrapper and drag
NC's own chrome back into scope, re-attributing core's violations to the app.

## 🔑🔥 WATCH THE ASSERTION COUNT DURING A BURN-DOWN, NOT JUST THE FAILURE COUNT

openbuild's Newman went **45 → 15 failures while assertions rose 251 → 258** —
the fixes *added* regression guards (a non-semver 422 probe, a permissions
read-back, a production-delete guard, a slug-survived check) instead of removing
checks.

🔑 ***A burn-down that shrinks the assertion count is usually deleting evidence.***
Failures↓ **and** assertions↓ is the signature of a suite being quietened; the
honest shape is failures↓ with assertions **flat or up**. Cheap to check, and it
catches the one form of gaming that a green tick cannot distinguish from work.

## ⚠️ "PHPUnit (PHP 8.3, NC stable32) FAILED" with NO failing test = the coverage ratchet

shillinq #506, 2026-08-11:

```
current 57.95% (38550/66523) · merge base 57.98% (38498/66404)
FAIL: coverage dropped by 0.03%. This change adds 119 statements.
```

🔑 **Only ONE matrix leg produces the clover report the guard reads**, so "1 of 4
red" is NOT flakiness — it is the only leg that measures this. Do not re-run it
hoping.

🔑🔥 **The fix is tests on the new code, NOT `.coverage-baseline`.** The guard
states the committed baseline is *recorded but not enforced* and the **merge base
is the floor** — editing it changes nothing and is a threshold edit besides. And
coverage bought with tests that cannot fail is worth less than the 0.03%: require
that the new tests fail when the fix is reverted.

## 🔴🔥🔥🔥 INCIDENTAL COVERAGE makes the ratchet non-deterministic — it fails on innocent diffs

doriath. PHPUnit reported **885 tests, 0 failures** and the job still **failed**.
Identical denominator, **six fewer covered statements** than the merge base
(7758/12838 → 7752/12838), on **PHP 8.3 while 8.4 passed** — on a branch
containing **no PHP changes at all**.
🔑🔥 **A ratchet that can fail on a diff containing no PHP is not measuring the
diff.**

Root cause: `X509CertificateAssembler` **has no test class**. Every line was
covered only **incidentally**, via whichever branch `signPublicKey` happened to
take — **and that branch depends on the local OpenSSL build.** The service's own
comment says it: *"on some OpenSSL builds a public-only key works here; on others
`openssl_csr_new()` SILENTLY generates a throwaway keypair."*
🔑🔥 **The class's coverage was a property of the RUNTIME, not the test suite.**
New tests did not break it — they made pre-existing variance visible by
exercising both paths.

✅ Fixed by **adding a direct test class (7 tests)**, pinning those lines on every
build — **no baseline edited, no threshold moved.** 892 tests green.
🔴 The class matters beyond coverage: it is **the fallback preventing the silent
vault-data-loss defect** (issuing a certificate whose private half nobody holds),
and it was itself unverified.
🔑 One test earns its place twice over: the SPKI must carry the plain
`rsaEncryption` OID, because **phpseclib's PSS default emits an `id-RSASSA-PSS`
SPKI that WebCrypto and openssl reject** — a certificate that **parses
server-side but is unusable in the browser**. Planted by dropping
`->withPadding(RSA::SIGNATURE_PKCS1)`: the DER dump then literally contained
`2a864886f70d01010a` and three tests failed by name.

## 🔴🔥 THE MERGE BASE IS STALE FLEET-WIDE — and my first instrument was blind to it

I compared `nextcloud/ocp` pins on `beta` vs `development`, found **3 of 18** differing, and
told the other 15 the excuse was unavailable to them. **The ocp pin detects a stale
DEPENDENCY and is blind to a stale BRANCH.** hermiq pins the same version on both and still
reads its coverage merge base as the **initial scaffold commit** — `74/312` statements
against head's `15491/22556`, so **coverage could fall to ~24% and the guard prints OK**.
⚠️ The workflow hard-fails on an *empty* clover; **312 statements is neither missing nor
empty and defeats it just as completely.**

✅ **Correct instrument: `git rev-list --count origin/beta..origin/development`.** All 18 are
behind — openregister **3052** (beta tip 2026-05-07), hermiq 590, openbuild 551, shillinq
485, openconnector 473, procest 442 … portaliq 111. **Twelve beta tips predate July.**
🔑🔥 **An instrument answering a NARROWER question than the one you asked will exonerate the
majority and sound authoritative doing it. Ask what yours would MISS before publishing the
negative half.**

⚠️ **And the mechanism I attributed was also wrong**: openconnector's red is not the ocp
pin — the head suite is green (2241 tests), only the `Measure merge-base coverage` **step**
fails, and it fatals on **openconnector's OWN `tests/stubs/OC/Hooks/Emitter.php`** (typed on
beta, already untyped on development). `nextcloud/ocp` ships neither class. ✅ **So the fix
already exists; the release merge clears it.** ⚠️ launchpad never had it at all.

## gate-19 e2e-coverage — labelling debt vs absent coverage (2026-08-16)

- 🔑🔥🔥 **Before treating an "@e2e missing" count as annotation debt, count the
  TEST BLOCKS.** decidesk: **284 `test(` blocks vs 330 `@e2e` annotations** —
  more annotations than tests, so **zero** unannotated tests. Every test that
  exists is already linked; 284 tests cover **168 of 1346** scenarios.
  ⇒ the ~983 finding is **absent coverage**, not labelling, and is a staffed
  programme rather than a sweep.
- ⚠️ Emitting the missing specs blind produces artefacts that look like coverage
  and verify nothing — cf. the screenshot test with no login that photographed
  the login page and reported success.
- 🔑 The same "measure before categorising" check paid off three times in one
  night: gate-84 ("needs a decision" → a one-night fleet fix), gate-7 ("153
  IDORs" → one real exposure, RBAC enforced 4 hops down), gate-19 (hoped
  labelling → confirmed absent).

## The coverage ratchet measures what the change KEEPS or ADDS

2026-08-28: added ~378 statements across 20 files with tests for the LISTENER and
the flow declaration, and none for the classes doing the work → **-43.51%**, gate
red. The base/head comparison is method-scoped and deletion-neutral, so it is not
gamed by moving code; it wants tests for the new work itself.

🔑 Writing them found a real defect no other gate saw: an `(string)$entry` cast
before the `is_array($entry)` branch, raising "Array to string conversion" —
a WARNING, so it never failed and never changed the result.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (16)

- [[opsx-no-process-tasks]]: opsx change tasks.md should focus on the work; PR creation, review, merge, and archive are Hydra's coordination concern
- [[opsx-strict-workflow]]: Spec-driven changes must go through the full opsx-* gate sequence; never hand-write spec + implementation in parallel.
- [[playwright-ui-only-newman-api]]: Playwright e2e tests drive the UI through components; API contracts are tested by Newman, not Playwright
- [[use-hydra-skills-not-generic-agents]]: For openspec authoring (opsx-ff, openspec-propose) and apply work (opsx-apply, opsx-apply-loop), invoke via Skill tool — they carry ADR-022/024/026/032 in the container. General-purpose Agent calls bypass that and need every constraint re-described in the brief.
- [[ci-phpunit-env-vs-deployed-container]]: CI PHPUnit runs in php:8.3-cli with vendor OCP stubs and NO Nextcloud/OpenRegister — never verify PHPUnit fixes only in the deployed NC container
- [[ci-runs-npm-test-before-test-unit-so-jest-hides-vitest]]: The shared quality.yml runs `npm run test` before `test:unit`; stackiq's `test` was jest, so CI ran 11 co-located jest specs and never its 119 vitest specs, and their 959 statements counted as uncovered source
- [[coverage-enforcement-and-racing-prs]]: Coverage gate net (gate-16/19/25/26 + ratchet) makes new code self-enforce tests; on actively-built apps direct-push to development is WIPED by the orchestration reset — use PRs.
- [[coverage-guard-fails-on-measurement-noise]]: The fleet coverage ratchet failed a PR containing zero PHP — same source, same tests, 6 statements of run-to-run xdebug variance
- [[deleting-covered-dead-code-reads-as-a-coverage-drop]]: The coverage ratchet fails a dead-code cleanup because the deleted statements were covered; every fleet app ships a coverage-guard.php too old to know that
- [[gate19-e2e-annotation-mechanics]]: How to annotate/exclude scenarios for the gate-19 e2e-coverage gate, incl. the slug-mangling gotcha
- [[gate19-live-verify-deploy-reality]]: Live-verifying gate19 Playwright suites against the dev container — the deployed-apps-≠-current-dev reality, the needsDbUpgrade-503 incident, and orchestration mechanics
- [[launchpad-docblock-change-moves-openapi-json]]: In launchpad, editing the docblock summary of a routed controller method changes openapi.json, so check:strict goes red on OpenApiDriftTest and lint:openapi until `composer openapi:generate` is run and openapi.json committed.
- [[openregister-full-unit-suite-in-one-process-dies-at-2gb]]: openregister's whole 'Unit Tests' suite run as one phpunit process dies on PHP's 2 GB memory limit after ~3 h with exit 255 and no summary; it is not a usable gate locally
- [[phpcs-tokens-crash-php-parser-under-coverage]]: On PHP below 8.4, a test that loads PHPCS's Util/Tokens.php defines T_PUBLIC_SET as a string and php-parser (coverage) refuses to start; load php-parser's compatibility_tokens.php first
- [[read-uncovered-lines-from-the-ci-artifact]]: Download CI's clover.xml to find uncovered lines and to disprove a coverage guard's claim — both paid off in one session
- [[risky-tests-contribute-zero-coverage]]: With beStrictAboutCoverageMetadata=true, a PHPUnit 10 test whose @covers class calls an unlisted class is risky and its coverage is discarded; fix with @uses, not new tests

<!-- MEMBERS:END -->
