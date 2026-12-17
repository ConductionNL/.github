---
name: the-e2e-suite-outgrew-its-own-global-timeout
description: "dossiq's E2E run reports 27 failed and 56 passed out of 343, and the number that matters is the 249 that never ran because the suite hit its own globalTimeout"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-08T14:55:27.551Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

🔴🔥**A GREEN-ISH E2E TALLY CAN BE A REPORT ON A QUARTER OF THE SUITE.**
dossiq `development`, run `34235351500`, head `28ede799`, 2026-09-08:

```
343 tests
 56 passed        (38.0m)
 27 failed
 11 skipped
249 did not run
```

**94 of 343 were attempted.** The other 249 are not passing and not failing:
their state is unknown. The run did not bail on failures. It hit
`globalTimeout: 38 * 60_000` in `tests/e2e/playwright.config.ts` and stopped
itself, which is the config working exactly as designed.

🔑 **`did not run` is the first line to read in a Playwright summary**, before
`failed` and before `passed`. It is printed last and it is the one that says
whether the other numbers describe the suite or a prefix of it.

## The globalTimeout is the good half of this story

It exists because of an earlier incident recorded in that file's own comment: *"a
45-minute job that CI cancelled after 65 of 122 tests"*. A cancelled job prints
no tally, the `if: failure()` trace upload never fires, and the `if: always()`
report upload does not run either, so the evidence that 57 tests never ran had
to be reconstructed from the live log. With a `globalTimeout` Playwright stops
itself, prints a count, and the uploads run.

⚠️ So the fix for a cancelled run **converted an invisible truncation into a
visible one**. It did not stop the truncation, and once the suite grew past the
budget the visible number is easy to skim past. Both times, the failure mode was
that most of the suite never ran.

## Why the suite cannot finish

At ~24s per test and `workers: 1`, 343 tests need **roughly 140 minutes**
against a job cap of 45. `retries: process.env.CI ? 1 : 0` means every failure
is paid for twice, so 27 failures consume a large share of the 38 minutes before
anything else gets a turn. **The more red the suite is, the less of it runs**,
which is the wrong way round.

## The single fixture that forces `workers: 1`

`tests/e2e/helpers/fixtures.ts#ensureCaseType`:

```js
const existing = await listObjects(api, 'caseType')
if (existing.length > 0) {
    const ct = existing[0]
    return { id: objectId(ct), name: ..., seeded: false }   // ← adopts a stranger
}
```

It adopts **whatever caseType happens to exist**, and `cleanupRunObjects`
deletes by run prefix afterwards. With two workers, worker B adopts worker A's
throwaway caseType with `seeded: false`, and A then deletes it out from under B
mid-test. The config comment names this precisely and sets `workers: 1` to avoid
it.

🔑 **One fixture that reaches for shared state is capping the throughput of the
entire suite.** The honest fix is to make every caller seed its own
run-prefixed caseType instead of adopting `[0]`, which removes the reason for
`workers: 1`. Two things to get right when doing it: `identifier` is derived
from `RUN_PREFIX`, which is per-RUN not per-WORKER, so it needs a unique suffix;
and the `caseType` schema defaults `isDraft: true` while `case.caseType` carries
`x-relation-filter: {isDraft: false}`, so a seeded caseType that omits the flag
is invisible to the New case picker.
→ [[a-spec-that-seeds-a-row-into-a-bounded-shared-list]]

Sharding across parallel jobs is the alternative, and it preserves `workers: 1`
per shard, but it needs a change in the SHARED workflow rather than in the app.

## ⚠️ A "cancelled" development run is a PENDING run, not a killed one

I believed a merge cancels the running E2E job, told three agents and a peer
session to stop merging on that basis, and was wrong. The quality workflow sets:

    cancel-in-progress: ${{ github.event_name != 'push' }}   # false for pushes

**A push run that has started jobs is never killed by a later push.** The tell,
and the check to run before repeating my mistake:

    gh run view <id> --json jobs --jq '.jobs|length'    # 0 == it never started

All four development runs I had been calling "cancelled" reported **0 jobs**.
They were runs superseded while still QUEUED. That is also what the fleet-wide
"69% of development push runs end cancelled" figure is counting, so that
statistic does not mean work is being interrupted.

🔑 **The real cost of merging is the opposite of what I assumed.** Nothing in
flight is lost; instead each merged commit's OWN run is dropped while pending,
so a night of merges produces commits with no development-push run at all. E2E
runs ONLY on that push and never on `pull_request`, so the coverage gap is
silent. → [[a-pr-check-can-be-skipping-so-the-pr-cannot-prove-the-fix]]

⚠️ Holding merges to "protect" a running job buys nothing and costs everyone
else's throughput. Verify the mechanism before serialising a team on it.

## ✅ RESOLVED 2026-09-09, AND THE OLD GUIDANCE IS NOW THE TRAP

Parallelising the suite (#1986, `workers: 4`, instance-mutating specs last) ended
the truncation. Measured on three consecutive runs:

    277 passed + 23 failed + 42 skipped + 32 did not run = 374 of ~380

**Essentially the whole suite reaches a verdict.** The "38 minute timeout after
roughly 30 percent" model above describes the world before that change, and
repeating it now sends people looking for truncation that is not there.

### `did not run` is now ONE mechanism, not scattered truncation

The dependent Playwright project `chromium-instance-state` holds exactly four
spec files containing **33 tests**, and Playwright **skips a whole dependent
project whenever its dependency has any failure**:

    3   spec-coverage/demo-data-setup-step
    10  integrations-page
    16  case-type-edit-and-setup
    4   demo-caseload

33 tests, 32 did not run. The floor sits at **32 in every recent run** and rises
to 48-52 only when failures climb to 43-46, which decomposes as *33 from the
dependency skip, plus tests stranded in serial describes whose `beforeAll`
failed*. One seeding 500 in a `beforeAll` produced "1 failed, 8 did not run".

🔑 **So a red base does not merely delay those four files, it makes them
unmeasurable**, and their skip reads as coverage. The config says so in its own
words. The trade was accepted assuming red would be brief; it was not.

🔑 **The payoff arithmetic that follows:** clearing the ~23 base failures converts
33 silent tests into measured ones. **23 fixes buy back 56 tests of signal**,
which is why base failures outrank anything in the dependent project.

⚠️ Keep reading `did not run` first. What changed is its MEANING: it is now a
dependency skip to diagnose, not a budget you ran out of.
