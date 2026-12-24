---
name: hub_tests-assertions-and-mutation-checks
description: "Assertions that cannot fail (they encode the bug, echo their input, negate instead of identify), guards that cannot pass, and mutation checks or red-proofs that lie"
metadata:
  type: reference
  node_type: hub
  hub: hub_tests-that-cannot-fail
  visibility: public
---
# Assertions, guards and mutation checks that cannot fail

**Belongs here:** a test that ran and was green because of what it asserts: a bug written down as the contract, an input echoed back, a vacuous negation, a comparison of empty sets, a guard with no call site; and every way a mutation check or red-proof can report falsely.

**Not here:** tests that never ran at all → [[hub_tests-runs-that-never-ran]]; doubles and fixtures that differ from production → [[hub_tests-doubles-and-fixtures]]; Playwright locator traps → [[hub_tests-e2e-playwright]]

## Tests that encode the bug as correct

- 🔴🔥**A TEST THAT REDDENS RIGHT AFTER YOUR FIX MAY HAVE ENCODED THE BUG AS CORRECT**: integriq's POSITIVE CONTROL asserted a deep link IS swallowed to the Dashboard → [fix-invalidates-control](reference_a-fix-can-invalidate-a-test-that-encoded-the-bug-as-correct.md). 🔑ask: does it assert a BEHAVIOUR wanted, or a LIMITATION? INVERT it, don't delete; ⚠️read the author's own "if this ever fails, do X" note first.

### 2026-09-05 — the test asserting the rule already existed, and its exemption WAS the defect
decidiq shipped six seeded decisions carrying an `outcome` while `lifecycle` fell to its `draft` default — which the schema's own description forbids. `testDecisionSeedsRespectTerminalCompleteness` **already existed and asserted exactly that rule**, and stayed green. Both reasons were in the test:

1. **It read one source of two.** It walked `lib/Settings/profiles` only, so the *generated* set — which `DemoDataService` imports and the setup wizard offers — was invisible to it.
2. **It `continue`d past any seed with no `lifecycle`**, commented *"not asserted either way"*. But the schema declares `"default": "draft"`, so an absent property **is** a draft. That exemption covered exactly the shape all three profile offenders had.

🔑 An exemption written as "we can't tell here" is worth re-deriving from the schema: a declared `default` means you CAN tell. 🔑 A sweep must assert it found objects **from each source** it claims to cover, not just that it found some. 🔑 The negative control that proves it: fix source A, then re-break only source B — if the test still passes, it never reached B. (Here it correctly redded on `(generated set, lifecycle draft)`.)

Same run, same shape one layer down: two `DecisionStage` examples carried an `outcome` and a `decidedAt` while still `pending`/`active` — a route demo whose first two steps were answered before anyone took them.

### 2026-09-05 — three tests asserted the data-destruction bug AS CORRECT BEHAVIOUR
openregister#3428 closed a hole where `DELETE /api/deleted/{uuid}` permanently destroyed **live archival** records (the `?array $deleted = []` vs `=== null` guard). Why it survived: **three existing tests asserted the defect**, two with a comment explaining the mechanism. `DeletedControllerTest::testDestroyObjectNotDeleted` said, in words: *"a non-deleted object bypasses the guard and proceeds to delete. This matches the actual controller behavior."* The bug was observed, written down, and locked in as the contract.

A fourth, `ArchivalDeleteGateTest`, **reimplemented the gate condition locally**, so it agreed with itself and would have passed had the production gate been deleted outright. It now calls the production predicate; sabotaging that predicate reds 5 tests across three files.

🔑 A test comment that *explains the current behaviour* rather than the intended rule is a bug report in disguise — grep for "matches the actual", "current behavior", "known issue" in test files.
🔑 Never restate a guard's condition in the test. Call the production predicate, then sabotage it and count what reds.
🔑 The deeper mechanism, worth its own note: `MagicStatisticsHandler::convertRowToObjectEntity()` **skips every NULL column** (`if ($value === null) continue;`) instead of calling its setter, so a live row never has `setDeleted()` called and keeps the declared `[]` default. The same sweep found 5 real sites, including `RetentionService` and `DestructionService` treating `softDeleted` as unconditionally **true for every object in a destruction list**.

- 🔴🔥**A TEST THAT NEVER MADE THE CHOICE IT ASSERTED** measured the SEED → [no-precondition](reference_the-demo-data-e2e-never-made-the-choice-it-asserted.md). 🔑filinq's `api()` sent NO BODY: a 400 test got 200.

### 🔴🔥 A PARKED TEST WHOSE **GIVEN** CANNOT EXIST (dossiq REQ-CM-27, measured 2026-09-11)

dossiq's "an empty archive action date is shown empty, not hidden" sat parked
for weeks, blamed on a library gap (nextcloud-vue#1062). When the library was
fixed and the test unparked, it STILL failed, and the reason was upstream of the
library entirely: **no case in the register can lack a disposal date.** `case`
declares `x-openregister-archival` with a retention default of `P10Y`, so
OpenRegister resolves `@self._retention.disposalDate` to start+10y whenever the
record carries no `archiveActionDate`. The scenario's GIVEN describes a state
the data model cannot produce.

Two sessions measured this independently the same day, which is the tell that it
was never read carefully: the requirement was RIGHT (an absent archival fact must
show blank, not vanish) and its SUBJECT was the one field that is always filled.

🔑 When a test is parked on someone else's bug, check whether its GIVEN is
reachable at all before waiting for that bug. A scenario nobody can seed is not
blocked, it is wrong.

🔑 The fix is to re-aim the guarantee, not to delete it: `recordState` resolves
to null on every case until something happens to the record, so THAT is the
absent fact worth asserting. It also distinguishes the versions (2.46.0 renders
13 Archiving rows and no Record state row; 2.47.0 renders 14, the last blank),
which is what a guard for the library fix has to do.

🔑 Assert a POPULATED neighbour alongside the blank one, or a panel that rendered
nothing at all satisfies the test by being uniformly empty.

### A test named after the behaviour, not the promise (2026-09-13)

openregister's `DELETE /events/{eventId}`, behind the calendar leaf's **Delete meeting** row action, called `unlinkEvent()`, which ends in `updateCalendarObject`: it strips the `X-OPENREGISTER-*` properties and never calls `deleteCalendarObject`. It answered `{"success": true}`, the case then listed zero events, and the meeting stayed on the user's calendar. Delete and Unlink were the same operation.

Two tests kept it that way, one per controller, and the task-side one was named:

    testDestroyStripsTheVeventAndRemovesTheLink

🔑 **The name described the defect accurately and nobody read it as a bug report.** A test named for what the code does can only ever be green; a test named for what the endpoint promises (`testDestroyDeletesTheVeventAndRemovesTheLink`) would have been red from the day it was written. When a mock assertion pins an internal call (`expects(once())->method('unlinkEvent')`), it pins the *implementation*, so a wrong implementation is what "passing" means.

⚠️ **And I found only one of the two**, because I ran the three files whose names contained "Calendar" and treated that as the suite. CI found the other. The endpoint was `TaskEventsController` — same fault, different noun. Sibling of [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]]: name the SURFACE (every caller of the method you changed), not the filename pattern.

Fixed in openregister#3683, alongside a `deleteEvent()` that is a real sibling of `unlinkEvent()` rather than an alias.

## Vacuous assertions

- 🔴🔥**`set -e` IS SUSPENDED IN A FUNCTION CALLED AS `f || RC=$?`** — my suite passed with EVERY guard removed → [set-e-or](reference_set-e-is-suspended-in-a-function-tested-by-or.md).

- 🔴🔥**TWO CHECKS OVER ONE ARTEFACT CAN BE MUTUALLY UNSATISFIABLE** → [two-checks](reference_two-checks-over-one-artefact-can-be-mutually-unsatisfiable.md).

- 🔴🔥**A `sleep(1)` WHOSE COMMENT EXPLAINS AN ORDERING RULE IS A PRODUCT BUG**: whole-second `recordedAt` left same-second consent unordered → [second-resolution](reference_a-whole-second-timestamp-cannot-order-events-in-the-same-second.md). 🔑delete the sleep: fails EVERY run = real. `strtotime` truncates.

- 🔴🔥**A GUARD TEST FED TWO DIFFERENT LITERALS TESTS `!==`**: green for weeks, guard INERT → [two-literals](reference_a-test-that-feeds-two-different-literals-tests-not-equals.md).

### A unit test that asserts back the strings it passed in (2026-09-12)

dossiq's bulk-action dialog had a unit test that passed `['doc-1','doc-2']` and asserted those same strings came back out. It passed throughout, while the real dialog was sending **join ids** to an endpoint that resolves **document ids**, so every item returned `success: false` and nothing changed.

🔑 **A test whose expected value is its own input tests the plumbing of the test, not the code.** It cannot distinguish an identity function from a correct one, which is exactly what a broken id-mapping looks like.

⚠️ In the same file, `generateUrl` was stubbed as `(u) => u`, which silently **drops every `{placeholder}`**. A stub that discards the thing under test makes the assertion vacuous. Both were fixed and mutation-checked.

### "Bulk action applied" over a response where every item failed

The same dialog reported success while the response body said `success: false` for every item. **Our own product, doing what two competitors were caught doing on the same day** (Redmine answering HTTP 204 for a write it discarded; osTicket 302-ing an unauthorised read to a normal 200 page).

🔑 **Assert on stored state, not on the confirmation.** The e2e caught this only because it read `status` back from the register; a test that asserted the toast would have passed. Related: [[hub_ci-lies]] on `conclusion` answering the wrong question.

- 🔴🔥**`/apps/<app>/js/<file>` RETURNS THE SPA SHELL AS `200 text/html`**, so a bundle-exists test passes on an app shipping no bundle → [spa-shell-200](reference_apps-js-path-serves-the-spa-shell-with-a-200.md). 🔑assert the CONTENT TYPE; the file lives at `/custom_apps/<app>/js/`.

- 🔴**A NEGATION STANDING IN FOR AN IDENTITY**: `not.toBe('')` where the spec names ONE value (`"@me"`) passes on any non-empty string → [negation-identity](reference_a-negation-standing-in-for-an-identity.md). 🔑measured 59 in dossiq: 36 are legit FIXTURE GUARDS, exposure ≈nil. Say the exposure or someone sweeps for nothing.

### 2026-09-18, two more, both found only by mutation (portaliq#616)
- 🔴 **A NEGATIVE ASSERTION MADE VACUOUS BY ENCODING**: `json_encode` escapes slashes,
  so a "must not contain `https://…/x`" check over an encoded payload never matches the
  payload's `https:\/\/…\/x` and passes while the URL IS leaking. Same family as
  [[a-negation-standing-in-for-an-identity]]: assert over the DECODED structure, or
  encode the needle the same way the haystack was encoded.
- 🔴 **AN ASSERTION OVER SOURCE TEXT MATCHES THE COMMENT THAT DESCRIBES IT**: a bootstrap
  test read `src/main.js` for the registration calls and passed with the calls commented
  out, because the comment above them names the same functions. Strip comments before
  matching, or assert the EFFECT. Checked the sibling case in filinq
  (`RedactionMessagesAreTranslatedTest` regexes `say()` calls out of the source): it
  fails that way SAFELY, because a commented-out call only adds a translation
  requirement, so it over-reports rather than under-reports. Direction matters; measure
  it rather than sweeping for the pattern.

- 🔴**A STATUS VALUE REUSED BY A NEW CLASS LEAKS INTO THE OLDER READER**: thematiq#829 marked 453 internal vars `settable`; the theme loader took them all as brand rows (registry 243→696), and my absence test checked the TOKEN key while the leak used the VARIABLE key → [status-leak](reference_a-status-flag-shared-by-two-classes-leaks-into-the-older-reader.md). 🔑grep every reader of the reused value; assert a COUNT on the old reader.

- 🔴🔥**A GUARD WITH A FULL TEST SUITE AND NO CALL SITE**: 3 in one day (filinq RedactionReviewGate 11 green tests, OR LinkExposure, dossiq RuleReachRecorder) → [guard-no-call-site](reference_a-guard-with-a-full-test-suite-and-no-call-site.md). 🔑`git grep -l '<Class>' lib/`; assert the wiring from the CALLER.

## Comparisons and guards that cannot fail or cannot pass

### 🔴🔥 A COMPARISON THAT CANNOT FAIL, WRITTEN TWICE, WHILE INVESTIGATING TESTS THAT DID NOT RUN

2026-09-09. An agent comparing two E2E failure sets reported **"IDENTICAL failure
set"** over **two empty lists**. Its extraction pattern used two leading spaces
and the log has three, so both sides came back empty and `diff` agreed.

Its second attempt printed "and both lists are non-empty" from a shell `&&` that
fired on `diff`'s exit code and **never checked emptiness at all**.

Its own summary is the lesson: *"I had written a comparison that could not fail,
twice, while investigating a suite full of tests that did not run."*

🔑 **What broke the loop was not a better pattern.** It stopped tuning the regex
and dumped the raw bytes with `cat -A`. Two failed attempts to match are a signal
about the INPUT, not an invitation to a third pattern.

🔑 **A diff of two empty sets is a pass.** Any comparison must assert both sides
are non-empty BEFORE comparing them, and the assertion has to be separate from
the comparison's own exit code, or it inherits the same blindness.

⚠️ It also ruled out reading the same file twice: the two logs had **identical
4466-line lengths** by coincidence, and it confirmed different shas and different
md5 before trusting the comparison. Given that the shared scratchpad was
overwriting agents' logs that night, that check was not paranoia.
→ [[two-agents-in-one-checkout-corrupt-each-others-runs]]

### The mirror: a GUARD THAT CAN NEVER PASS

A test that cannot fail and a guard that cannot pass are the same defect seen from
opposite sides, and the second is easier to ship because it looks like diligence.

- 🔴🔥 **A DEPLOY GUARD THAT GREPPED THE BARE VALUE INSTEAD OF THE CONFIG KEY** would
  have blocked every conduction.nl deploy, permanently. The check was "refuse a
  production build that still carries the localhost dev endpoint", written as
  `grep -rqF 'localhost:8080' build/assets/js/`. That string is in **19 bundle files**,
  because the academy tutorials are full of `Host http://localhost:8080, basic auth
  admin:admin` entirely on purpose. Only ONE file held the config. Matching
  `pipelinqEnquiryEndpoint:"http://localhost` hits exactly that one.
  🔑 **Grep the KEY, not the VALUE**, and prove the guard in BOTH directions against a
  real artefact: it must fail on the bad build AND pass on the good one. I ran both,
  with four tutorial mentions of `localhost:8080` sitting in the directory during the
  passing run, which is the case that would have caught the original version.

- 🔴 **AN EMPTY RESULT FROM A COMMAND THAT ERRORED READS AS "ZERO FINDINGS"**, and it
  flatters whoever ran it, which is when it is least likely to be questioned. An
  unset `$RUN` made `gh run view $RUN` fail, wrote an empty file, and the diff of
  failing-job sets reported **"0 failing, 8 newly fixed"** for my own merges. The true
  numbers were 8 -> 6 with zero newly failing. 🔑 print the COUNT of what you read
  before reasoning over it, and treat a suspiciously good number as a bug report about
  the measurement.

## Mutation checks and red-proofs

### 2026-09-05 — proving an e2e spec red, and three things that faked the result
Writing Playwright coverage for run-scoped object locking (openregister#3460), each of the five legs was neutralised in turn and shown to go red. Three traps surfaced while doing it:

- 🔑 **A falsely green red-proof from opcache.** The first attempt reverted the guard, ran the spec, and it *passed* — because PHP's opcache revalidate window (2 s) meant the spec ran against the old bytecode. Every later proof forced `apachectl -k graceful` first. **A red-proof that comes back green is more likely a stale runtime than a robust feature.**
- 🔑 **A two-assertion spec only proves its first assertion.** The palette check began as one test; when neutralised, the run stopped at the catalogue assertion and the editor half never executed. Split into two, so both halves are shown to fire. *A test whose second half cannot be shown to fail has not been proven — only its first half has.*
- 🔑 **`waitSeconds: 1` is racy by construction.** The lock node's deadline is persisted with `format('c')`, which truncates sub-seconds, so a budget stamped at `.900` is already spent 200 ms later and the run **fails on its first attempt instead of parking**. Identical fixtures gave `failed` and `suspended` on consecutive runs. Budgets under ~2 s are unusable; the fixtures use 3 s and 8 s with the reason written beside them.

Also settled while placing the specs: **dossiq's shipped case flow uses no lock step**, so a "case-flow locking journey" there would have meant adding one to a shipped flow — *a product change wearing a test's name*. All five legs went to openregister, which owns the lock, the nodes, the write guard and the palette. Split by what each needs: four require `occ` (→ `tests/e2e/api-direct/`), the hermetic palette one goes to `tests/e2e/ci/` where CI will actually run it.
🔑 `openregister.end` commits a run as **`stopped`**, not `completed` (`stopped` outranks `completed` in the severity table), so a flow ending in `end` can never assert "a completed run releases its locks" — end on a step with no outgoing edge instead.

- 🔴🔥**INVERTING A POLLING MATCHER PROVES NOTHING**: `toHaveCount(0)` AND `toHaveCount(1)` both passed → [polling-inversion](reference_inverting-a-polling-matcher-proves-nothing.md). 🔑disable the ACTION and require a FAIL.

🔴🔥**A MUTATION THAT DOES NOT REACH WHAT THE TOOL READS CHANGES NOTHING, AND
SILENCE THEN LOOKS LIKE SATISFACTION.** Mutating `: ?string` to `: string` in
psalm produced no error, because **psalm reads the docblock in preference to the
native return type** and the mutation had left `@return string|null` in place.
Changing BOTH gives two `NullableReturnStatement` errors and exit 2 — same repo,
same `errorLevel`, same psalm build.

🔑 **Watching a guard fail proves the guard works. It does not prove the mutation
reached what the guard reads.** For an analyser, mutate the annotation the
analyser trusts, not only the code a human reads.

⚠️ **The real cause was found on the third pass and is worse.** It was first
concluded that `NullableReturnStatement` is downgraded at `errorLevel="4"`, and
therefore that the contract stubs were weaker than claimed. `@psalm-trace`
disproved that. The actual reason the mutation was silent:
**`MismatchingDocblockReturnType` was suppressed repo-wide.** Psalm HAD seen the
contradiction between the docblock and the signature and been told not to
mention it.

🔑 **That suppression protected nothing**: set to `error`, the whole tree reports
**zero** findings and psalm still exits 0. It existed only to hide the class of
defect it was suppressing.

🔑 **One line on the published contract fixes it for every consumer:**
`@psalm-assert-if-true !null $this->slug`. Measured, not proposed — without it,
`$resolution->slug` is still `null|string` INSIDE `if ($r->isResolved())`,
because psalm cannot see through the method call. So a
`|| $slug === null` that looks redundant is load-bearing.

⚠️ **BUT THE ANNOTATION ONLY NARROWS SOME SHAPES**, traced on psalm 5.26.1:

| narrows | does NOT narrow |
|---|---|
| `if ($r->isResolved())` / `=== true` | `$s = $r->slug;` **then** check — nothing narrows a COPY retroactively |
| `if (!$r->isResolved()) { throw; }` then read | `if ($this->wrapper($r))` — delegation through a wrapper |
| `$a = $r; if ($a->isResolved())` — survives an alias | |

🔑 **The read-before-the-branch shape is the common one**, and it is the one the
adopting code itself used. "Add the annotation, delete your null checks" would
have moved a real nullable somewhere psalm had stopped looking. **Change the
order first, re-trace, then delete.** Untested: whether narrowing survives the
object being passed to another method between check and read.

🔴🔥**`phpstan-base.neon` IGNORES `#unknown class OCA\OpenRegister\#` FLEET-WIDE.**
So a green phpstan has **never** been evidence that any OpenRegister type
resolves, in any app. Adjacent, same sweep: one app's phpstan stubs had drifted
**127 and 1042 diff lines** from the vendored contracts, and another's
`phpunit-unit.xml` was red before any change (identical across a `git stash`).

🔑 **A suppression makes a type opaque and stops the analyser at exactly the
branch a contract exists to force.** Prefer psalm `<stubs>` or scanned
`extraFiles`: one app swapped a suppression for stubs and the analyser found a
real `NullableReturnStatement` it had just shipped, within a minute.

⚠️ **AND THE NARROWING IS UNSOUND ON A MUTABLE PROPERTY.** Removing `readonly`
and calling a method that sets the property to `null` inside the branch still
traces as `string`. Both variants narrow **identically** — psalm is not
reasoning about mutability at all. So `readonly` is not *why* the narrowing
holds; it is why the narrowing psalm keeps happens to be **true**. On a mutable
property you get the same confident green and it is wrong.

### 🔴🔥 OPCACHE MAKES A MUTATION CHECK PASS FALSELY (two sessions, 2026-09-11)

`nextcloud:34-apache` ships `opcache.revalidate_freq = 60`. Edit a PHP file in
the container, re-run the test immediately, and PHP serves the OLD bytecode: the
mutation is not live, every test stays green, and you conclude the guard is
covered. My e2e agent hit it (six mutations green in one run, all void) and a
peer session hit it the same day on two checks.

🔑 Before mutation-checking against any PHP container: set
`opcache.validate_timestamps=1` and `opcache.revalidate_freq=0`, or run
`apachectl -k graceful` after each edit, AND prove the mutation is live with a
direct probe (an API call whose answer must change) before trusting the run.

🔑 The tell: a mutation that reddens NOTHING. Treat that as "the mutation did
not reach the code" until proven otherwise, not as "the code is not covered".
Same family as [[a-guard-test-must-be-mutation-checked]]: the check itself needs
checking.

### Two controls worth copying

- **One dot as the only variable.** To prove a sort was inert: `_order[case]` asc/desc reversed, `_order[informatieobject]` asc/desc reversed, `_order[informatieobject.title]` asc/desc came back **byte for byte identical**, same endpoint and rows. The dotted key is the whole difference (openregister#3676).
- **Mount the component twice with one thing changed.** `CnCellRenderer` renders `"incoming"` given `{}` and `"Incoming"` given the annotated property; `NcActions` with ONE action renders inline as its own root (so a fallthrough `data-testid` replaces the entry's) and with TWO renders a popover. Both settle "test wrong or product wrong" in one observation.

- 🔴🔥**`page.route` REWRITES THE SERVED BUNDLE, SO A CLIENT-SIDE GUARD IS MUTATION-CHECKABLE WITH NO PHP PERMISSION AND NO LOCK** → [bundle-mutation](reference_rewrite-the-served-bundle-to-watch-a-client-side-test-fail.md). 🔑a mutation that LANDS and changes nothing looks exactly like a pass; narrow the MATCHER or `page.goto` times out.

- 🔴🔥**A MUTATION THAT REDDENS THE SETUP LINE PROVES NOTHING**: the red landed on `listSettled`, not the assertion, because the mutation also broke paging → [red-on-the-wrong-line](reference_a-mutation-that-reddens-the-setup-line-proves-nothing.md). 🔑the mirror of "lands and changes nothing"; QUOTE the assertion that reddened.

### A mutation harness is itself a test that can fail silently (2026-10-05, portaliq #1182)

Two defects in one harness, in one session. Both make a BROKEN CHECK look like a WEAK TEST,
which is the worst possible confusion because the reading is "my assertion is soft" when the
truth is "nothing was measured".

1. 🔴 **The revert destroyed uncommitted work.** The harness mutated a file, ran the test,
   then restored with `git checkout -- <file>`. Three files held an uncommitted restructure,
   and the revert took it with them. 🔑 **A harness that reverts with `git checkout --` must
   assert a clean tree before it runs**, and refuse otherwise. Commit first, then mutate.

2. 🔴 **A mutation that never applied reported SURVIVED.** A quoting error in a one-line
   `python3 -c` meant the edit silently did nothing, and the harness dutifully reported the
   assertion had survived the mutation. That reads as "this test is weak" and invites
   weakening a test that was fine. 🔑 **Prove the mutation LANDED before trusting the
   verdict**: print `git diff --stat` (or the changed line) as evidence, and use a heredoc
   rather than nested quoting. A mutation test has two outcomes to distinguish, not one:
   "the assertion did not catch it" and "there was nothing to catch".

Same family as [[the-instrument-answers-about-something-adjacent]]: the instrument answered
about a mutation that did not exist.

## A sound observation with an invented mechanism

### 🔑 THE META-LESSON: A SOUND OBSERVATION WITH AN INVENTED MECHANISM

One thread produced **three** of these, each overturned by exactly one more
probe:

1. "psalm infers an assertion from a one-line `!== null` body" — it does not
2. "a suppression is an acceptable substitute for a stub" — it is not; the
   suppression protected **zero** findings
3. "readonly is the mechanism behind the narrowing" — it is not

Every underlying observation was correct. Every **explanation** was a plausible
mechanism stated confidently after a single consistent observation.

🔑 **The story about WHY is what the next person acts on, so it needs the same
evidentiary standard as the measurement — and it should carry what would
falsify it.** In this thread, acting on explanation 3 would have been safe by
luck; acting on explanation 1 would have deleted load-bearing null checks.

## A check is bound to a value

### I verified the icon, then shipped a different one (2026-09-13)

Added a Communication tab to dossiq's case page and checked `EmailOutline`
against `src/icons.js` before using it, explicitly because of the
`FolderMultipleOutline` incident: an icon a manifest names but no registry
carries renders the DEFAULT glyph, with no console line and no visible
breakage.

Then Email was given a tab of its own, Communication was re-iconed to
`ForumOutline`, and **the icon that actually shipped was never checked.** Two
gates caught it (gate-60 icon-vocabulary FAIL, gate-55 detail-page-discipline
from the other side). `Forum`, without the suffix, was already registered.

🔑 **A verification is bound to a VALUE, not to a field.** "I checked the icon"
was true of a value that no longer existed. When the value changes, the check
has to run again, and the cheap way is to verify the whole set at the end
rather than each one as it is written: a loop over every icon in the manifest
against `src/icons.js` found this in one command, and found the other sixteen
fine.

⚠️ Same shape on the same branch, same day: three `@e2e` citations were
repointed to a renamed anchor, then the two spec files were `git checkout`ed
back to development and the tables re-applied WITHOUT the repointing. I had
already told Ruben they were repointed; it was true when said and false when
pushed. 🔑 **After any reset-and-reapply, re-run every check, not the ones you
remember touching.** The anchor gate (gate-46) is report-only, so nothing would
have stopped it.

Related: [[the-instrument-answers-about-something-adjacent]], [[hub_ci-lies]].

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (23)

- [[a-crash-mid-mutation-check-leaves-the-mutant-in-the-tree]]: A WSL crash or session kill during a mutation check leaves the deliberate break in the working tree, and a resumed lane can commit it; restore every mutation from a backup and diff against HEAD before committing
- [[a-fails-without-the-change-check-can-wipe-uncommitted-work]]: Proving a new test fails without the change by reverting the source (git checkout HEAD -- <file>) wipes an uncommitted edit in that file; commit first, revert from the commit, restore (17 Oct 2026)
- [[a-fix-can-invalidate-a-test-that-encoded-the-bug-as-correct]]: integriq had a POSITIVE CONTROL asserting a deep link IS swallowed to the Dashboard. Fixing the swallow turned that test red. The test was not wrong: it encoded the old truth, and the fix invalidated its premise.
- [[a-gate-can-decide-nothing]]: A guard split across two conditions decides nothing — mutating the allow-list PASSED the test; keep the decision and the action in ONE structure
- [[a-guard-test-must-be-mutation-checked]]: A test written to guard an invariant is worthless until you have watched it fail; and a test can pass locally for the wrong reason
- [[a-guard-that-omits-the-field-cannot-test-it]]: A 'rejects missing X' test passes whichever key the code reads — it cannot detect a renamed wire field; the positive control must SUPPLY a conformant payload
- [[a-guard-with-a-full-test-suite-and-no-call-site]]: Three guards shipped with green test suites and no caller anywhere in lib/, so every path ran past them while the suite read green; grep the class name before trusting a guard.
- [[a-mutation-that-reddens-the-setup-line-proves-nothing]]: A mutation check is only a proof when the RED lands on the assertion naming the requirement, not on a fixture or setup line
- [[a-negation-standing-in-for-an-identity]]: A negated assertion is only dangerous when it carries a requirement clause that names ONE value; as a fixture guard it is fine, and the measured exposure is small
- [[a-status-flag-shared-by-two-classes-leaks-into-the-older-reader]]: Reusing a status value for a new class of entries feeds them to every older reader that filters on that status alone; my absence test checked the wrong key form
- [[a-test-that-feeds-two-different-literals-tests-not-equals]]: A guard test that hands the comparison two obviously different values asserts only that != works, and stays green while the guard is inert in production.
- [[a-whole-second-timestamp-cannot-order-events-in-the-same-second]]: A test that flakes ~1 run in 5 and carries a sleep(1) with a comment explaining why is not a flaky test — it is a product ordering bug, and the sleep is the tell.
- [[apps-js-path-serves-the-spa-shell-with-a-200]]: /apps/<app>/js/<file> is answered by the PHP router with the SPA shell as 200 text/html, so a bundle check passes on an app shipping no bundle
- [[inverting-a-polling-matcher-proves-nothing]]: Inverting toHaveCount(0) to toHaveCount(1) passed too, because the matcher polls and catches the transient state; disable the ACTION instead.
- [[mutation-test-through-a-bind-mount-shipped]]: A sed -i run INSIDE the nextcloud container to neuter a condition for a mutation test rewrote the repo file — the app path is a bind mount — and the disabled feature was committed and pushed; phpstan's 'always false' was the only instrument that caught it
- [[opcache-makes-a-mutation-check-read-green]]: Two mutation checks passed because the PHP container still served the cached, unbroken code; turn opcache revalidation off before trusting a mutation result
- [[parity-test-compared-one-implementation-with-itself]]: A two-implementations-agree test can silently be ONE implementation compared with itself, when a dispatcher falls back to the other path for the test's small input
- [[rewrite-the-served-bundle-to-watch-a-client-side-test-fail]]: Rewrite the served bundle to watch a client-side test fail
- [[set-e-is-suspended-in-a-function-tested-by-or]]: In `f || RC=$?` bash disables set -e inside f AND returns f's last command's status, so a guard on the last command of a case arm proves nothing
- [[the-demo-data-e2e-never-made-the-choice-it-asserted]]: an e2e posted the load action and asserted a non-zero import count without ever choosing a dataset, so it measured the CI seed instead of the app
- [[two-agents-in-one-checkout-corrupt-each-others-runs]]: Dispatching a new agent into a working copy while the previous agent is still verifying there silently corrupts the first agent's checks, because a branch switch under a running gate makes the diff read as empty
- [[two-checks-over-one-artefact-can-be-mutually-unsatisfiable]]: opencatalogi's check:l10n-js wants en.js to match en.json; check:l10n wants en.js to hold only reachable keys. When en.json carries dead keys, satisfying one breaks the other, and a STALE artefact hides the conflict.
- [[two-prs-that-merge-cleanly-can-still-break-together]]: A clean git merge of two sibling PRs proves nothing about their tests: run the touched tests on the siblings merged together, and read the no-op control before trusting any killed mutant

<!-- MEMBERS:END -->
