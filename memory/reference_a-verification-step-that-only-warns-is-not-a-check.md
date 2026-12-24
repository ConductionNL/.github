---
name: a-verification-step-that-only-warns-is-not-a-check
description: I added a step to verify the live site served the new build; it emitted ::warning on a mismatch, so it detected eleven stale sites and let every job go green.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴🔥 **A CHECK THAT DETECTS THE FAILURE IT WAS WRITTEN FOR AND THEN PASSES IS NOT A CHECK.** I added "Verify the LIVE site serves this build" to the fleet's `documentation.yml` (.github#555) precisely to catch *published-to-somewhere-nothing-reads*. It compared the live host's `<title>` against the freshly built one and, on mismatch, emitted `::warning`. On 2026-08-24 it correctly found **eleven sites serving a pre-rename build**, printed the warning, and **every job reported success**. I had reproduced the exact pattern I was trying to end, one layer up, in the code meant to end it.

🔑 **The fix is not "always fail" — it is to separate the certain case from the ambiguous one.** A mismatch after the Worker publish was **SKIPPED** means nothing was published: certain, so fail. A mismatch after the publish **RAN** can be Cloudflare edge propagation: warn. A check that cannot distinguish those has to pick, and picking "warn" makes it decorative.

⚠️ **`set -u` bites the discriminator**: the verify step had no `env:` of its own, so reading `${CF_API_TOKEN}` to tell the cases apart would have aborted the step. Declare what you branch on.

🔑 **Ask of any new check: what does it DO on the bad path?** If the answer is "annotates", it will not stop anything — GitHub renders warnings and failures very differently to a human skimming a green tick.

Related: [[the-instrument-reported-success-four-times]], [[a-reusable-workflow-gets-no-secrets]], [[a-catch-that-returns-the-legitimate-value-hides-the-bug]].

## 2026-08-27/28: FOUR breaks in one gate, each hiding the next

`e2e-skip-blocking` in the shared quality workflow reads the Playwright report
and reports V1 zero-test spec files, V2 deploy-state skips, V3 skips with no
reason. It was enabled in **0 of 21 fleet apps** and had never run anywhere.

    1. check_e2e_skips.py existed only on .github main -- in NONE of the last
       12 release tags. Cut as v1.10.0.
    2. The workflow's lookup path omitted the inner `hydra-gates/` segment
       composer actually installs under, so it could never match in ANY app.
    3. A missing gate `::warning::`d and `exit 0`. Opting in was a SILENT
       NO-OP -- launchpad set the flag, went green, and looked like the first
       app in the fleet enforcing while measuring nothing.
    4. launchpad's composer.lock pinned v1.9.0, predating the script.

🔴🔥**ANY ONE OF THOSE ALONE MAKES THE GATE INERT, AND #3 IS WHY NOBODY FOUND
THE OTHER THREE.** The workflow's own code guarded the sibling case correctly —
a missing REPORT exits 1 with the comment *"this is the one failure mode that
would quietly turn the whole gate into a no-op"* — and the author simply
guarded one of the two ways in. Fixed in .github#595: a missing gate now fails
for an opted-in app, while `continue-on-error: !inputs.e2e-skip-blocking` keeps
it advisory for apps that have not opted in.

🔑**A GREEN JOB IS NOT PROOF ITS GATE RAN.** The verdict line and the input
value must both be read. launchpad's job printed a perfect
`0/137 tests skipped, V1 0 / V2 0 / V3 0` **in a run whose inputs said
`e2e-skip-blocking: false`** — the flag had been removed 16 minutes after I
added it, by another session rewriting that file's triggers (not a revert;
two edits landing together). Reading only the verdict would have confirmed
exactly the wrong conclusion.

🔑**THE GATE READS `report.json`, NOT SOURCE COMMENTS.** integriq's
`describe.skip` blocks and dossiq's `test.fixme(title, fn)` both carried
excellent explanations in comments and both classified as V3 "no reason", because
neither form records a description in the report. Fix is the annotation form:
`test.skip(true, '<reason>')` / `test.fixme(true, '<reason>')`.

⚠️**Not every skip is a finding.** `classify()` checks an ENVIRONMENT_ABSENCE
list FIRST (`not reachable`, `not provisioned`, `not installed`, `credential`,
`llm provider`, …) and returns `allowed`. I filed a fleet issue counting 178
raw skips as debt and had to correct it: buildiq's largest cluster is 12 tests
behind a real capability probe reasoned *"hydra-cache register is not
provisioned on this instance"* — allowed, and well-written. **Count violations,
not skips.**

## What the gate actually found: good reasons in unreadable places

2026-08-28, once the gate ran fleet-wide: **9 V3 findings across 6 apps, and not
one was a carelessly silenced test.** Every single reason existed and was good.
None was where a tool could read it.

    a comment above the test      filinq x2, keepiq, zaakafhandelapp, versioniq, stackiq
    the test TITLE, in parens     stackiq x2
    an annotation pushed from
    inside a fixme'd body         larpinq

🔴🔥**`test.fixme(title, fn)` NEVER RUNS THE BODY, so a
`test.info().annotations.push({...})` inside it is DEAD CODE.** larpinq attached
its blocker reason that way: it was never recorded on any run — not mistyped,
not filtered, never created. And the type was `blocker`, while the gate reads
only `skip`/`fixme` (`EXCLUSION_TYPES`), so it would not have counted anyway.
That one looked like diligence and was invisible twice over.

🔑**The fix is always the annotation form:** `test.fixme(true, '<reason>')` /
`test.skip(cond, '<reason>')`. A title is not an annotation; a comment is not an
annotation; an annotation of the wrong `type` is not one either.

⚠️**The dangerous half of this edit:** converting `test.fixme(title, fn)` to
`test(title, fn)` and then failing to insert the annotation SILENTLY STARTS
RUNNING a test that was excluded for a real reason. I did exactly that on filinq
— an ambiguous anchor aborted the script mid-way, leaving two tests live that
need an absent NER sidecar and a UI that does not exist. `playwright test --list`
still compiled cleanly, because the tests are valid either way. **The check is
`grep -c 'test.fixme('` before and after, not compilation.**

🔑**Count violations, not skips** (again): 178 raw skips → **13 violations**
(V1 0, V2 4, V3 9). humaniq skips 4 with zero violations; hermiq skips 3 of
which 2 count. Counting skips sends you to the wrong apps.

## Where the annotation goes decides what it takes down with it

Fixing 17 of these across five apps, the placement matters and the two cases
are NOT interchangeable:

    test.describe('...', () => {
        test.skip(true, '<reason>')      // applies to EVERY test in the describe
        ...
    })

    test('...', async ({ page }) => {
        test.fixme(true, '<reason>')     // applies to THIS test only
        ...
    })

🔑**Converting `test.describe.skip(...)` → describe + a describe-level
`test.skip(true, …)` is correct** — every test there really is deferred for the
same reason.
🔑**Converting `test.fixme(name, fn)` → `test(name, fn)` needs the annotation
INSIDE the body.** learniq's report-card.spec.ts carries its own warning about
this, and it is right:

    Declared as `test.fixme(name, fn)` — NOT a bare `test.fixme(true, …)`
    statement, which applies to every test in the enclosing describe and
    would quietly take the other scenarios down with it.

Their objection is valid for the DESCRIBE-level placement and does not apply to
the in-body one. Read a file's own reasoning before overriding it — here it
named a real hazard I would otherwise have walked into.

⚠️**Verify the test COUNT per file before and after.** `playwright test --list`
returning the same number (3, 3, 3, 9 for learniq) proves nothing was silently
enabled or lost. Compilation alone does not — both forms compile.

⚠️An unescaped apostrophe inside a single-quoted reason (`the seeder's note`)
produced `SyntaxError: ',' expected`. Prettier caught it; reading the diff did
not. Third scripted-edit slip of the session caught only by running a tool.
