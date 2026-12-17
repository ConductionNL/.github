# ADR-115: A green instrument is not a present feature

## Status

Proposed. Neighbour to [ADR-113](adr-113-cross-app-widgets-declare-their-app.md), which covers a read that fails and renders a plausible number. This one covers a check that reports a pass without judging anything.

Adopts fleet-wide the three-state verdict model that `conduction/hydra-gates` already ships, and extends it to the instruments that have no such model. Adds a presence precondition to [ADR-066](adr-066-cross-app-leaf-registration.md) Decision 4. Restates the verdict rule in [ADR-114](adr-114-app-chrome-is-seven-items.md) Decision 8 as a general one. Scoping stays as [ADR-020](adr-020-gate-scope-to-pr-diff.md) sets it.

## Date

2026-09-10

## Context

ADR-113 opens with four defects sharing one shape: a failed read rendered as a legitimate value. Fixing the hours tile uncovered a second shape underneath it. Every instrument reported success, and the feature was not there.

### The leaf that was green on both halves

ADR-066 Decision 1 splits a cross-app leaf in two. A server-side `LeafDescriptor` reaches `RegisterLeafProvidersEvent`. A JS `registerIntegration()` call supplies the render surface. A shared id binds them, and gate-24 `integration-parity` checks that both halves exist and agree.

humaniq registered both halves of `humaniq-hours`. Each side writes out the same four surfaces verbatim, so that neither can drift. gate-24 compared them, found them identical, and passed.

Nothing put the client half on a page. A leaf's components live in the providing app's bundle, and Nextcloud serves only the current app's scripts. OpenRegister's `LeafScriptListener` enqueues `js/<app>-leaves.js` on the pages of consuming apps, and it skips an app that ships no such file.

That skip is correct. Enqueuing a script that does not exist would be a 404 in someone else's page. It is also silent.

humaniq shipped no `leaves` webpack entry, so there was nothing to enqueue. The surface rendered on no page at all, for as long as leaves have shipped. `humaniq-hours` was dark on every dossiq case page, and gate-24 was green throughout.

The gate compared two halves to each other. It never asked whether either half reached a page. Nothing else asked either.

The client half now ships. humaniq#412 adds `src/leaves.js` and a `leaves` entry to `webpack.config.js`. That pull request is open against `development` as this is written, and not yet merged.

### The gate layer has already measured this class

On 2026-08-08 one textbook true positive was planted per gate in nldesign, and all thirteen accessibility gates reported PASS. Eleven of them glob `src/**/*.vue`, and nldesign ships no `.vue` file. Every green was a green over nothing.

The same audit ran across gates 23 to 33 against real fleet repositories. Six more gates could not fail on their own subject matter.

- **gate-24** exits 0 when it cannot locate the canonical JS check, printing `skipping`. The gate read that byte and reported PASS. The repository that owns the integration registry correlated nothing and called it fine.
- **gate-26** returned the finding count as its exit status. On openregister, 260 uncovered page components gave exit 4 and a FAIL; 256 gave exit 0 and a PASS, while the helper's own stdout read `FAIL 256` on the same run.
- **gate-27** wrapped a helper in `2>/dev/null || true`. The only nonzero exit was a crash, and a crash wrote an empty log. Measured: 404 files in scope, none judged, verdict PASS.
- **gates 15, 16 and 18** counted lines in a log with `wc -l`. A checker that crashed wrote nothing, the count was 0, and the gate said PASS.
- **gate-33** parsed a report of `{}` as no violations, turning a loud missing-report skip into a silent false green.

The repair is shipped, and it is a vocabulary. A gate now reports `NOT APPLICABLE` when its subject matter does not exist here, `SKIPPED (structural)` when the subject exists and nothing produced the gate's input, and `SKIPPED (wiring)` when its own machinery is missing. Only the first is free. The runner names every gate that did not run, and prints how many of the applicable gates were green.

Two properties keep that honest. Silence counts against coverage by default, so a gate must declare itself not applicable by name and with a reason. The three category names are validated, so a gate cannot stop counting by misspelling one.

### Outside the gate runner, nothing has that model

Four instruments were read as passes this month. None of them had judged what the reader thought.

**eslint printed `0 errors` and exited 2.** The line read `823 problems (0 errors, 823 warnings)`. Exit 2 is a config-level failure, and its reason goes to stderr, where a piped `| tail` never shows it. Ten of the eleven stale suppressions had been dead on `development` for days (dossiq#1791).

**phpunit printed `OK` and exited 1.** The line was `OK, but some tests were skipped!` at `Tests: 2922, Failures: 0`. `phpunit.xml` sets `failOnRisky="true"`, and one risky test reddens all six matrix cells. Twenty of the twenty-one core apps set that flag.

**A rollup read `pass=40 skipping=7`.** That is not 47 passes. Seven jobs did not run, and the E2E job was one of them. Two e2e fixes merged on all-green pull requests, and both were wrong on the next `development` run.

**A queued job has no row at all.** Its check run reaches the rollup only when the job starts. A peer read "no E2E row" as "E2E cannot run in this repo", and nearly merged without a verdict. Asking the run's jobs is not a full remedy, because a job that has not started is missing from that list too.

A fifth instrument is the one you write yourself. A guard test nobody has watched fail reads exactly like one that passes.

### Where the boundary with ADR-113 runs

ADR-113 answers what a widget renders when its read fails. The value came back wrong, or not at all, and the pixels stayed plausible.

ADR-115 answers a different question. Did this check look at the thing at all?

One is a number nobody got. The other is a pass nobody earned. Adding `requiredApp` to a widget does not make gate-24 ask whether a bundle exists.

## Decision

**A check that judged nothing says so in its own output, and nobody counts it as a pass.**

### 1. Three states, not two, everywhere

The hydra-gates vocabulary is the fleet's vocabulary. A check reports `NOT APPLICABLE` when its subject matter is absent, `SKIPPED (structural)` when the subject exists and no input was produced, and `SKIPPED (wiring)` when its own machinery is missing.

Silence is a gap. A check stops counting against coverage only by declaring itself not applicable, by name and with a reason from the validated set.

ADR-114 Decision 8 states this for one gate. It holds for all of them, and for any instrument that can decline its subject. A gate that reports success for an app it never inspected teaches a fleet sweep nothing.

### 2. A check that compares two things asks first whether either is there

Agreement between two absent things is perfect. So a comparison names the artifact that makes its declarations real, and asks whether that artifact exists.

For gate-24 the artifact is the build entry. A leaf declaring a render surface requires its providing app to ship an `<app>-leaves` entry, and the gate fails when it is missing. Two halves that agree on paper and reach no page are a finding, not a pass.

Read this as the general form. Before you trust a comparison, ask what would still be true if both sides were empty.

### 3. Read the exit code, never the summary line

`$?` is the verdict. The printed tail is a courtesy.

Do not pipe a check through `tail` or `head` and judge it by what survives, and do not discard stderr. Someone reported three failing checks as green in one session, every one from reading an output tail.

A wrapper that ends in `|| true`, counts log lines, or returns a finding count as its status has the same defect one layer down. Gates 15, 16, 18, 26 and 27 each shipped one of those.

### 4. Count the checks, and name the one that would have caught this

Read `gh pr checks <n> --json name,bucket` and add the buckets up. A total that equals `pass` plus `skipping` is not a total that ran.

Then name the single check that exercises your change, and confirm that one ran. A missing row means queued, not exempt. When a run is still in progress, its aggregating job has not started and cannot appear in either list.

Green on a pull request is evidence about the checks that ran. It says nothing about the rest.

### 5. A guard proves it can fail before anyone trusts it

Writing the guard is not the work. Watching it fail is.

Break the invariant. Confirm the right assertion reddens, not merely some assertion. Restore, confirm green, and diff the file against a pre-mutation backup to prove the restore was clean.

The gates suite already encodes this. Its fixtures come in pairs, and each arm differs by exactly the thing being detected. The planted arm must fail and name the defect, and the clean arm must not. Without the second arm, a repair that simply widened the checker until it caught everything would pass.

When a test depends on an optional app being present, force both answers. One guard asserted correctly on a bare clone and errored on all six CI legs, because openregister is absent from a standalone checkout and enabled in CI.

### 6. A sweep reports the checks that ran, not the checks that were green

Three numbers, never one: applicable, ran, passed. The runner already prints its green count against the applicable count, and names each gate that did not run.

An app missing from a sweep's scope is invisible, and invisible reads as clean. That is this failure at fleet altitude, and it has been paid for here before.

## Consequences

- **gate-24 gains a presence check, and it will find at least one repository.** The missing build entry is exactly the defect it exists to catch, and it could not see it. Ship it as a warning first, per the standing rule for a new gate.
- **The vocabulary spreads past the gate runner.** Any wrapper, sweep or report that can decline its subject adopts the same three states and the same validated reasons. Most already know their subject count, so the cost is in the reporting, not the measuring.
- **Some reports get longer and less flattering.** Three numbers instead of one lowers apparent coverage where it was never real. That is the purpose.
- **Almost nothing here is new tooling.** The gate half is shipped. The rest is a habit plus a flag already set, and the reading is where all five cases were lost.
- **The dark leaf was found by asking a question, not by an instrument.** Nobody wrote a check for it. Someone asked which code path enqueues the client half, and found none across three repositories. Ask that of any two-halved registration before you trust its gate.

## Related

- [ADR-113](adr-113-cross-app-widgets-declare-their-app.md) the neighbouring decision, a failed read that renders a legitimate value
- [ADR-066](adr-066-cross-app-leaf-registration.md) Decision 4, the parity correlation this adds a precondition to
- [ADR-114](adr-114-app-chrome-is-seven-items.md) Decision 8, the not-applicable verdict stated there for one gate
- [ADR-019](adr-019-integration-registry.md) the integration registry both leaf halves register against
- [ADR-020](adr-020-gate-scope-to-pr-diff.md) gate scoping, unchanged by this
- [ADR-090](adr-090-dependency-integrity-gates.md) dependency integrity gates
- `conduction/hydra-gates` README, *Reading a green*, the shipped three-state model
- humaniq#412 the `leaves` build entry, open at the time of writing
