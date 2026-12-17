---
name: hub_ci-probe-design
description: "The meta-lessons behind instruments that lie, plus probes, queries, status commands, tests and scripted edits whose own shape decided the answer before the subject was measured"
metadata:
  type: reference
  node_type: hub
  hub: hub_ci-lies
  visibility: public
---

# Probes, queries and tests that decided the answer

**Belongs here:** memories about the shape of your own measurement: the one lesson and its corollaries, queries and status commands that answer an adjacent question, suites that could not fail, scripted edits that landed in the wrong place, and reasoning traps such as temporal correlation.

**Not here:** reading a GitHub run or rollup → [[hub_ci-run-state]] · an exit code or log verdict → [[hub_ci-local-verdicts]] · the wider set of tests that cannot fail → [[hub_tests-that-cannot-fail]] · gates whose absence looks like success → [[dead-gates]]

## The one lesson — [patterns](patterns.md) · [expression](reference_an-expression-of-a-pattern-matches-the-pattern.md)

- 🔴🔥**A FIX THAT MOVES THE NUMBER BY *ZERO* IS EVIDENCE ABOUT THE LAYER** → [sync-defects](reference_mapped-syncs-never-skip-and-updates-mint-contracts.md) · 🔴🔥**REPRODUCE THE SYMPTOM FIRST** → [verify-premise](reference_verify-the-premise-before-hunting-the-cause.md) · 🔴🔥**A TEST CLASS BELOW `unittest.main()` NEVER RUNS** → [main-block-last](reference_a-test-class-below-unittest-main-never-runs.md). 🔑**read `Ran N tests`, not `OK`.**
- **A check that did not run looks exactly like one that passed.** Show it CAN fail first; name the LAYER your evidence covers; measure the bytes that ship. Full set: [patterns](patterns.md#full-index-of-pattern-references).

- 🔴🔥**AN INSTRUMENT THAT RAN IS NOT EVIDENCE: ask what it would say if the thing were BROKEN** → [instrument-if-broken](reference_would-the-instrument-say-the-same-thing-if-it-were-broken.md).

- 🔴🔥**ADR-115 NOW NAMES THIS CLASS** (hydra, 09-11): a pass nobody earned, as distinct from ADR-113's number nobody got → [adr-115](reference_a-green-instrument-is-not-a-present-feature-adr-115.md). 🔑I said 113 did not exist from a STALE local hydra; check ADR numbers on the REMOTE.

## Queries, probes and status commands whose shape decided the answer

- 🔴🔥**THE QUERY DECIDED THE ANSWER**: empty dirs report clean → [empty-sweep](reference_a-sweep-over-empty-directories-reports-clean.md) · declarations ≠ the feature → [declarations-vs-feature](reference_counting-declarations-is-not-measuring-the-feature.md) · a predicate narrower than what it collects → [narrow-predicate](reference_a-discovery-predicate-narrower-than-what-it-collects.md).

- 🔴🔥**`gh api --jq` ON A 404 PRINTS `null`, WHICH SHELL `-n` READS AS PRESENT** → [jq-null-truthy](reference_jq-null-is-truthy-in-shell.md). ⚠️`--jq` rejects `--arg`: pipe to real `jq`.

- 🔴🔥**A CHECK WHOSE PAGE IS TOO SMALL BLAMES THE IMPORT** → [page-too-small](reference_a-check-whose-page-is-too-small-blames-the-import.md). 🔑a full page is TRUNCATED, not a finding.

- 🔴🔥**GREP FOR A SETTING MATCHED THE COMMENT EXPLAINING IT** → [grep-comment](reference_grep-for-a-setting-matched-the-comment-about-it.md). 🔑anchor `^\s+key:`; E2E is a JOB, not a workflow.

- 🔴🔥**THE QUERY DECIDED THE ANSWER**: empty dirs read clean, declarations ≠ the feature → [hub_ci-lies.md](hub_ci-lies.md).

### 2026-09-05 — `occ migrations:status` cannot report pending migrations, and never could
On :8080 an updated openregister silently ran **none** of its new migrations — including the run-lock table openregister#3444 depends on — because Nextcloud gates migrations on `<version>` in `appinfo/info.xml` and the version had not moved. Byte-identical code either side; **one line of XML is the entire gate**. Measured on a rig: add a migration, leave the version, `occ upgrade` says `No upgrade required.` and **exits 0**; change nothing but `<version>` and the same code installs the table.

The instrument agreed with the failure: **`Pending Migrations: None` while showing `Executed 204 / Available 205`.** Three of that command's five fields are wrong, all in NC core:
- `Pending Migrations` is built under `if ($migration->name())`, and `SimpleMigrationStep::name()` returns `''`. **No openregister migration overrides it**, so that field reads `None` *always* — it has never once been able to answer.
- `New Migrations` and `Executed Unavailable Migrations` call `array_keys()` on `getAvailableVersions()`, which returns a **list**, so both diff version strings against `0..n` and print the full count every run.
Only **`Executed` vs `Available`** is honest — the very pair that contradicted the verdict. 🔑 When a status line contradicts the numbers printed beside it, believe the numbers.

🔑 The fix is discipline plus a check, not a smarter reader: `scripts/check-migration-version-bump.php` (openregister#3451) reds when a branch adds a file under `lib/Migration/` without moving `<version>` past the merge base, wired into Merge Hygiene, `check:strict` and the pre-commit hook, and **exits 2 when it cannot resolve the base** — a silent pass is the failure it removes.
🔑 Same family as the register-import version gates: dossiq#1754 and dossiq#1786 both needed a deliberate bump because the importer skips on `version_compare` with no content-diff escape. Sweep found 8 repair steps passing hand-written `REGISTER_VERSION` constants, **3 of 9 disagreeing with the descriptor's own `info.version` in both directions** (openregister#3452).

### `/apps/<appid>/css/x.css` returns the SPA shell, with status 200 (2026-09-06)

→ [a-css-url-under-apps-appid-returns-the-spa-shell](reference_a-css-url-under-apps-appid-returns-the-spa-shell.md)

`/custom_apps/hermiq/css/x.css` → `200 text/css`. `/apps/hermiq/css/x.css` → `200
text/html`, the app's own SPA catch-all. 🔑 Check `%{content_type}`, never the status
alone. Build the URL with `generateFilePath(app, type, file)`.

### 🔴🔥 A TEST-RESULT DIFF KEYED ON `file:line` IS UNSOUND THE MOMENT A SPEC FILE CHANGES

2026-09-09. An agent compared two E2E failure sets by `file:line` to decide
whether its own fix had worked. The comparison said its suspect failure was
absent from the baseline. It was not: **the test had moved**, from
`pages.spec.ts:176` to `:150`, because edits above it shifted every test below.

A line-keyed diff therefore reports a test as **new on this branch** when it only
moved, and as **fixed** when nothing changed. It had been valid the previous
night purely because both logs happened to place it at the same line.

🔑 **Key on the test NAME**, which survives an edit anywhere in the file. Re-run
the corrected comparison against a known tally before trusting it: this one was
re-validated against a baseline whose 23 failures were independently confirmed.

⚠️ **This bites hardest exactly when it matters most**: comparing a branch to a
moving base, which is the only time you need the comparison at all. The busier
the repository, the more line numbers shift, and the more confident the wrong
answer looks.

🔑 The agent's own framing, which generalises past this case: *the instrument was
fine, what it was pointed at was not.* Same shape as reading a log another agent
had overwritten. Before debugging a comparison, check that both sides are the
things you meant.

⚠️ And the honest ending is the part worth copying. The corrected method showed
the suspect test **fails on the baseline too**, so the experiment could no longer
answer the question either way. The report said so: *"It was a real defect and it
is fixed. It was not proven to be that one."* Evidence evaporating is not the
same as evidence coming back negative, and the two must not be reported alike.

🔴🔥**STOP REIMPLEMENTING THE INSTRUMENT**: three wrong anchor counts (420, 2955, zero) all from hand-rolled resolvers; the real checker says 28 → [[stop-reimplementing-the-instrument-run-the-real-checker]]. 🔑`@e2e` anchors are read by NO gate: 194 dangling fleet-wide.

- 🔴🔥**MY OWN PROBE CHANGED WHAT IT MEASURED (2026-09-11)**: a disk-cleanup dry run ran `git status` on 146 clones, which REWRITES `.git/index`, so a follow-up `find -mmin -360` called all 146 "active in the last 6h" and offered 2 of them for deletion. An earlier `find -newermt "-2 days"` failed the other way: it listed a clone cloned minutes before as idle. 🔑exclude `.git/` from any mtime activity check, and sanity-test the filter against a KNOWN-fresh and a KNOWN-stale path before trusting it, especially when its output feeds `rm`.

- 🔴🔥**"NOT WHERE I LOOKED" IS NOT "DOES NOT EXIST"**: the answer was IN the output I read twice → [absence-elsewhere](reference_absence-in-the-place-i-looked-is-not-absence.md). 🔑`git grep` the WHOLE repo; a RENAME looks like a deletion.

### A 404 body piped through jq prints a value

2026-09-25: `gh api .../contents/<file>?ref=development -q .size` for 21 repos
produced a coverage table showing 20 apps WITH a matrix and the one app that had
one WITHOUT. On a 404 the error JSON went through `-q .size`, printed `null`, and
`[ -n "null" ]` is true. The one repo whose request happened to fail differently
printed nothing. The table was the inverse of the truth and read perfectly
plausibly.

🔑 When presence is the question, read the HTTP status (`gh api -i ... | head -1`),
never a field of the body. Same family as [[the-instrument-answers-about-something-adjacent]].

- 🔴 **INLINE `find` IN THE BASH TOOL IS bfs: `-newermt '-3 days'` ERRORS, AND WITH 2>/dev/null A GUARD FAILS OPEN** (05 Oct cleanup deleted 91 dep folders without the age guard) → [inline-find-bfs](reference_inline-find-is-bfs-and-fails-relative-dates-silently.md). 🔑`command find` or absolute dates; never silence a guard's stderr.

- 🔴**A BOARD RENDER SHOWS EVERY `/_blob` AS THE EMBLEM** → [board-blob](reference_board-render-harness-swaps-every-blob-for-the-emblem.md). 🔑map hashes via Main.dc.html alt texts.

- 🔴🔥**I ASKED FOR A SUBSET AND THEN REASONED ABOUT THE WHOLE** (7 wrong measurements in a day) → [subset-as-whole](reference_i-asked-for-a-subset-and-then-reasoned-about-the-whole.md). 🔑fetch unfiltered, filter in the READING.

## Tests and suites that could not fail

- 🔴🔥**A CSS PREVIEW INJECTED WITH `!important` HIDES EVERY ORDERING BUG**: shipped a container query that never applied (equal specificity, written ABOVE the base rule) → [css-important-preview](reference_verifying-css-with-important-hides-the-cascade-bug.md). 🔑append the SAME rule last; measure the box that CLIPS.

- 🔴🔥**"VISIBLE, ENABLED AND STABLE" + TIMEOUT = COVERED, NOT SLOW**: get the TRACE artifact and TALLY interceptors (`modal-mask` 70x beat the first name I fixed) → [click-intercepted](reference_a-stable-element-that-cannot-be-clicked-is-covered-not-slow.md). ⚠️a pin that fixes 11 tests is evidence about GEOMETRY.

### 2026-09-03 — three more instruments that lied (openregister#3369)
- 🔴🔥**AN ARRAY CALLABLE `[$this, 'method']` IS INVISIBLE TO EVERY CALLER INDEX.** gate-57 (orphaned-write-capability) counts `->method(` occurrences, so `ListenerDeferralService::flushAll` and `SearchQueryHandler::flushSearchTrails` read as ORPHANS while being live production seams reached at request shutdown. Psalm and PHPStan cannot follow the string either. Worse than a false positive: rename either method and the callable points at nothing, failing AFTER the response where nothing observes it — deferred jobs silently stop enqueueing. 🔑 Fix the FORM (closures), don't file a gate exclusion: the exclusion preserves the hazard. The repo's other three shutdown registrations already used closures; these two were the outliers.
- 🔴🔥**GATE-57 TAKES FILE ARGUMENTS; HANDED A REPO ROOT IT RETURNS CLEAN ON BROKEN CODE.** The agent's first "verification" of the pre-fix tree passed. Reproduce a finding BEFORE trusting its disappearance — see [[would-the-instrument-say-the-same-thing-if-it-were-broken]].
- 🔴🔥**A `protected` SEAM OVERRIDDEN IN A TEST SUBCLASS STUBS OUT THE STATEMENT UNDER TEST.** Adding `protected registerShutdownCallback()` and overriding it moved the untested line down one level: sabotaging the production registration left the suite GREEN. 🔑 To test that a global function is really called, declare it in the service's OWN namespace (an unqualified call resolves to the current namespace before the global one) — that intercepts the real statement with NO seam in the class, and the production diff shrinks instead of growing. Same family as [[a-fake-that-agrees-with-the-caller-cannot-fail]].
- 🔑 The registration line itself is the thing tests forget: every existing test called the flush BY HAND, so deleting the line that arms it left both suites green.

### 2026-09-04 — a green e2e suite that files against the ONE case type that works
dossiq's shipped "Case behandeling" flow triggers on `object.created` for schema `case` **unscoped by case type**, then names six statuses by literal name. Only one of twenty case types carries all six, so **8 of 18 demo runs failed** — while `case-flow-live-journeys.spec.ts` stayed 9/9 green, because its fixtures deliberately use that one complete case type.

🔑 A suite that builds its own happy fixture proves the happy path exists, not that the shipped configuration works. Ask what the shipped data does, not what the fixture does.
🔑 It stayed invisible because **a failed step produced a run that reads as a clean end**: `status='stopped'` with a NULL `error` column, shaped identically to a legitimate guard-branch stop — the failure was only in the last entry of the JSON log. When a failure and a success share a row shape, every downstream count is blind.

- 🔴🔥**A DROPPED `<!--` IN info.xml STILL PARSES**; only CI's `xmllint --schema` refuses → [wellformed-not-valid](reference_well-formed-xml-is-not-schema-valid.md). 🔑an UNCLOSED comment silently unregisters every step after it.

### An inner expect timeout equal to the test budget can never fire (2026-09-06)

→ [an-inner-expect-timeout-equal-to-the-test-budget-can-never-fire](reference_an-inner-expect-timeout-equal-to-the-test-budget-can-never-fire.md)

`expect(...).toBeVisible({timeout: 90_000})` inside a test whose config `timeout` is also
90s prints a bare "Test timeout exceeded" with **no failing assertion**, which reads as
flake. A sibling case reported `Expected "local", Received "auto"` — the pre-save value —
which reads as a broken save path and was not one. 🔑 Inner wait must be strictly less
than the budget, with room for setup.

### ONE RED TEST HID A WHOLE PLAYWRIGHT PROJECT (2026-09-09, dossiq)

`tests/e2e/playwright.config.ts` declares `chromium-instance-state` with
`dependencies: ['chromium']`. **Playwright does not run a dependent project while
its dependency has a failure.** So dossiq's single red test was not costing one
test, it was costing thirty, and the tally said so in a line nobody reads:

```
development  1 failed  43 skipped  32 did not run  304 passed
after the fix 1 failed 45 skipped                  334 passed
```

`32 did not run`, plus per-file `integrations-page.spec.ts (10 skipped, 0
executed)`. The first execution of that project failed immediately, on a non-admin
being shown an admin-only nav entry (dossiq#2302).

🔑 **`did not run` IS NOT `skipped`.** A skip was a decision. A "did not run" is a
project Playwright never reached, and it reads as green in every summary that only
counts failures.

🔑 When a suite sits at "N-1 of N for days", check for `dependencies:` in the
Playwright config before believing the 1 is the whole debt.

⚠️ The corollary bites on the way out: fixing the last red makes the suite look
WORSE, because a project that never ran starts finding things. That is progress,
and it must be said out loud in the PR or it reads as a regression the change
caused.

- 🔴🔥**SIX DEFECTS IN ONE SESSION, NONE RAISED**: positional params passed as config keys, entities dropped by `is_array`, `taskKey` vs `key`, a docblock claiming idempotency the code lacked → [all-reported-success](reference_every-defect-i-hit-today-reported-success.md). 🔑run the real thing, then MUTATION-CHECK; one guard reddened nothing and that is how the fake test was found.

- 🔴 **A MERGE OF A PER-CLASS TEST RUNNER DROPPED A CLASS; THE JOB STAYED GREEN** (keepiq #1164, iOS AutofillUITests never ran) → [per-class-runner](reference_a-merge-of-a-per-class-test-runner-can-drop-a-test-class.md). 🔑grep the job LOG for the PR's test by name before merging.

- 🔴🔥**ALL FIVE ANALYSERS READ ZERO WHILE 1,117 FINDINGS SAT SUPPRESSED**; 31 psalm blanket handlers alone hid 1,360 → [ratchet-down-fails](reference_a-debt-ratchet-must-fail-when-the-number-goes-down.md). 🔑count SUPPRESSIONS; a ratchet must fail on the way DOWN too.

## Scripted edits and hooks that landed in the wrong place

### "Insert before the trailing `exit`" can land inside an `else` branch

Rolling a seed step into 10 apps, my inserter scanned the last few lines for
`^\s*exit\b` and inserted above it. In portaliq the trailing `exit 1` was the
LAST STATEMENT OF AN `else` BRANCH — the CMS-seeding failure path:

    if bash seed-cms.sh; then
      echo "seeded."
    else
      echo "::error::CMS seeding failed…"
      <MY BLOCK LANDED HERE>
      exit 1
    fi
    echo "[ci-seed] done."

So the step could only run when seeding had ALREADY failed, and that path exits
non-zero anyway. It never ran on the success path it was written for.

🔑 `bash -n` passes either way — syntax is fine, the semantics are inverted.
🔑 The tell is what FOLLOWS the insertion: a `fi`/`done`/`esac` after your block
means you are inside that block, not after it. Counting `if`/`fi` depth is
NOT reliable — `if` inside comments and heredocs made my counter report
"depth=26" for a file that parses.

Anchor on the file's real tail statement (`echo "… done."`) instead, and read
the three lines after the insertion before pushing.
→ [[a-fix-proven-on-five-apps-must-travel-with-the-rollout]]

- 🔴🔥**AN INSERTED BLOCK ORPHANS THE DOCBLOCK ABOVE IT**, all linters green → [orphaned-docblock](reference_an-inserted-block-orphans-the-docblock-above-it.md). 🔑anchor on `}//end x()`.

- 🔴🔥**A CHECKPOINT COMMIT OF AN INTERRUPTED MERGE COMMITS THE CONFLICT MARKERS** (4 branches, 1 PR head red) → [checkpoint-markers](reference_a-checkpoint-commit-of-an-interrupted-merge-commits-the-conflict-markers.md). 🔑`git grep -l "^<<<<<<< "` + check MERGE_HEAD before committing another agent's tree.

- 🔴🔥**INSERTING A METHOD ORPHANS THE *NEXT* METHOD'S DOCBLOCK**, PER SITE: 3× in one branch → [orphan-per-site](reference_an-inserted-method-orphans-the-next-methods-docblock.md). 🔑phpcs the whole branch diff at once.

- 🔴🔥**A PRE-COMMIT HOOK REGENERATED `docs/features.json` INSIDE THE COMMIT THAT EDITED IT** (source: `openspec/features.overlay.json`) → [hook-regenerates](reference_a-pre-commit-hook-regenerated-the-file-inside-the-commit-that-edited-it.md). 🔑evidence is `git show HEAD:<path>`.

- 🔴🔥**`eslint --fix` HOISTED IMPORTS ABOVE THE SPDX HEADER**, 78 gates still PASSED → [fix-hoists-header](reference_eslint-fix-hoists-imports-above-the-spdx-header.md). 🔑`head -3` after any `--fix`.

## Reasoning traps

- 🔴🔥**AN INVALIDATION ASYMMETRY IS ONLY A BUG IF SOMETHING POPULATES THE CACHE**: OR's `queryCache` is created and cleared, never `set()` → [dead-cache](reference_a-cache-that-is-never-written-to.md). 🔑find the `->set()` first; never pair id↔value by text proximity in a blob.

- 🔴🔥**"PRE-EXISTING" IS ABOUT *WHEN*, NOT *WHETHER*** → [red-suite-dismissed](reference_a-long-red-suite-trains-you-to-dismiss-real-defects.md).

- 🔴**COPYING A MENU `order` COPIES THE WRONG THING**: ADR-114 fixes the RELATIVE sequence; dossiq's 92 sits after its Documentation (90), pipelinq's is 160 → [order-relative](reference_copying-a-menu-order-number-copies-the-wrong-thing.md). 🔑a `_note` disagreeing with its value already found the bug.

### 2026-09-04 — a loop of `cron.php` is NOT a loop of worker passes
`cron.php` is **interval-gated**: a tight loop of it performs almost no `FlowRunWorker` passes, so "twelve rounds and the run never advanced" was closer to one round. It fabricates a convincing **"wedged forever"** symptom, and an agent mid-proof concluded from it that a flow-raised decision could never conclude (because nothing ships an ApprovalRoute, so `routeComplete` could never turn true). **That conclusion was wrong and was retracted**: a control experiment concluded a decision with zero stages and `routeComplete` still false, and the run advanced on the next worker pass.

🔑 Drive the worker directly: `occ background-job:execute <id> --force-execute`. 🔑 And the general form — before concluding "X can never happen", run the control that would prove the opposite; here it took one command and overturned a HIGH finding.

- 🔴🔥**"THE LAST TWO DUTCH NAMES" WAS A CLAIM, NOT A MEASUREMENT**: 2 active schemas + 4 routes remained; their DESCRIPTIONS still documented enum values an earlier rename had changed → [claim-not-measurement](reference_a-change-claiming-to-be-the-last-of-its-kind-is-not-a-measurement.md). 🔑schemas live under `components.schemas`; a top-level read answers 0 and looks clean.

- 🔴🔥**OPENSPEC TASK CHECKBOXES ARE UNMAINTAINED**: 42 changes 0-ticked, 37 of them fully built → [checkbox-not-evidence](reference_openspec-task-checkboxes-are-not-evidence.md). 🔑parse `**files**:` and test each path; strip line-ranges.

- 🔴**TWO PARALLEL SESSIONS BOTH CUT `78-…`**: additive fragment order became unstated, nothing reported it → [fragment-number-clash](reference_two-fragments-claiming-one-number.md). 🔑list `register.d/` at `origin/development`.

- 🔴🔥**I PUSHED "ANY AUTHENTICATED USER" FOR A WRITE THAT NEEDED THE SUPERUSER**, with the 403 for the ordinary group already in front of me → [name-the-identity](reference_name-the-identity-that-made-the-write.md). 🔑probe with the LEAST privileged principal that should be refused; a superuser success proves almost nothing.

- 🔴🔥**A CLOSING NOTE IS NOT A CLOSED ROW**: 16 parity rows closed by merged PRs kept `dq:no/partial` and 4 kept `built:none`, so ~30 built capabilities read as GAPS on a public page → [closing-note](reference_a-closing-note-is-not-a-closed-row.md). 🔑prose and status are two records; only the STATUS is counted. Don't sweep to `yes`: 4.20 would over-claim.

- 🔴**A TEMPLATE-REPO GUARD KEYED ON THE REPO NAME IS REWRITTEN BY app-create** and disables the feature in every new app → [template-guard](reference_template-repo-guards-must-survive-the-scaffold-rename.md). 🔑use `github.event.repository.is_template`.

- 🔴🔥**TEMPORAL CORRELATION IS NOT CAUSATION** (blamed the wrong merge 3× in a day) → [name-the-code-path](reference_temporal-correlation-is-not-causation-name-the-code-path.md). 🔑refute by LINE RANGE + "did the code run".

## Provenance

CI instruments that lie — 16 cases → [ci-instruments](ci-instruments-that-lie.md) · [archive](archive_memorymd-compaction-2026-08-21.md)
Verbatim index lines; the detail is in each linked file.
Verbatim; the index kept a 📦 pointer.
- [hub_ci-lies.md](hub_ci-lies.md) · [ci-instruments-that-lie.md](ci-instruments-that-lie.md): the full CI catalogue.
The index hit its size budget. These entries are verbatim what it used to say; the linked reference file is always the fuller account.
Moved out of MEMORY.md 2026-09-22 for the size budget, unchanged:

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (72)

- [[ci-instruments-that-lie]]: CI instruments that lie
- [[a-backup-validated-against-itself]]: 83 passing validation checks compared the Jira dump to itself, so 17 issues the source never listed were invisible; and archived data was readable without the restore the plan assumed
- [[a-before-run-that-does-not-reset-new-files-tests-the-branch-itself]]: A 'fails on development, passes on the branch' check that resets only changed files silently runs the branch's own code for a branch that ADDS a file, and a docs check read by its last lines hid failures; reset the whole tree for the before-run and read nextcloud-vue's docs checks by exit code, both of them.
- [[a-cache-that-is-never-written-to]]: I nearly shipped a cache-invalidation fix for OpenRegister's queryCache, which is created and cleared but never populated — an asymmetry that looks like a bug and cannot cause one.
- [[a-change-claiming-to-be-the-last-of-its-kind-is-not-a-measurement]]: decidiq's the-last-two-dutch-names said no Dutch-named schema was left; two active ones were, and their descriptions documented enum values an earlier change had already renamed
- [[a-check-whose-page-is-too-small-blames-the-import]]: A verification step that lists entities with a fixed _limit reports \"missing after import\" when the instance simply has more rows than the page holds.
- [[a-checkpoint-commit-of-an-interrupted-merge-commits-the-conflict-markers]]: 2026-09-01 — after a host restart I checkpoint-committed agent clones with `git add -A`; four were mid-`git merge` and the commits carried `<<<<<<<` markers into pushed PR heads
- [[a-closing-note-is-not-a-closed-row]]: Closing commits wrote prose into each parity row's note and never updated dq or built.state, so 32 built capabilities still read as gaps on a public page
- [[a-compdiff-spec-route-that-pins-an-id-silently-measures-another-page]]: A spec route holding a saved-view or case id goes stale after an example-set refresh and the page falls back to a different default view, so the board is compared against the wrong rows.
- [[a-css-url-under-apps-appid-returns-the-spa-shell]]: /apps/<appid>/css/x.css answers 200 with text/html (the SPA catch-all), while /custom_apps/<appid>/css/x.css answers 200 with text/css; probing for 200 alone proves nothing.
- [[a-debt-ratchet-must-fail-when-the-number-goes-down]]: dossiq's five analysers all reported zero while 1,117 findings sat suppressed; the fix is a suppression census as the real baseline, plus a ratchet whose DOWN path also fails so the slack cannot be spent
- [[a-denied-command-may-have-run]]: On 11 Oct 2026 the auto-mode classifier reported my `gh pr merge 1491` (nextcloud-vue beta to main) as denied, yet the PR was merged at that exact second and npm 2.80.0 published; I told Ruben nothing had merged
- [[a-discovery-predicate-narrower-than-what-it-collects]]: A tool that finds files by one predicate and collects a different thing under-reports silently and exits 0 — three apps were written off on one such sentence.
- [[a-first-app-measurement-measures-the-test-setup]]: learniq's first board measurement (lq1, 2 Nov 2026) scored 0 of 120 mostly because of the test setup: accounts set to English, an undismissed first-run wizard, rows hidden for lacking an organisation and specs pointing at the wrong records; and the measuring tool takes the first visible h1 as the page header.
- [[a-green-instrument-is-not-a-present-feature-adr-115]]: ADR-115 names the class where a check reports a pass it did not earn, as distinct from ADR-113's failed read rendering a plausible value
- [[a-grep-for-node-ids-misses-ids-declared-as-class-constants]]: Two agents and I concluded OpenRegister had no send-email flow node because our grep for registered ids missed nodes whose id is a class constant (`TYPE = 'openregister.send-email'`).
- [[a-library-bump-in-a-batch-moves-the-baseline-so-measure-it-alone]]: When a combined batch that also bumps a dependency measures slightly worse on several boards, measure development plus only the dependency bump as a control; on 18 Oct 2026 nextcloud-vue 2.99 alone moved six of seven dossiq boards, and each branch kept exactly its own improvement.
- [[a-live-schema-row-is-not-a-claim]]: Measuring schema collisions from live rows counted six stale rows as collisions and scored one pair 1.00 that actually shares zero fields; only the app tree says what an app claims.
- [[a-long-red-suite-trains-you-to-dismiss-real-defects]]: 11 e2e specs were red for so long I called them pre-existing noise three times — every one was correctly reporting a broken v-model, and the same day a licence gate's control had been shouting the same way
- [[a-merge-of-a-per-class-test-runner-can-drop-a-test-class]]: Merging two lanes that both edit an e2e runner script that lists test classes one by one silently dropped one lane's class; the job stayed green
- [[a-pre-commit-hook-regenerated-the-file-inside-the-commit-that-edited-it]]: docs/features.json is GENERATED; the pre-commit hook rebuilt it from openspec/features.overlay.json and silently restored the entry inside the same commit that removed it
- [[a-resumed-measurement-runner-skips-sets-that-already-have-results]]: The screens measurement runners skip every set whose results directory already exists, so a resumed run silently keeps old or partial results from a different build.
- [[a-self-check-that-validates-against-the-version-you-declare]]: opencatalogi validates its own DiWoo output against the schema URL it itself emits (0.9.1, superseded by 0.9.8), so a stale version self-certifies and the readiness report stays green
- [[a-setter-looks-like-a-shadowed-read]]: A rewrite tool that fixes a shadowed READ will silently destroy a SETTER, because an assignment target is indistinguishable from a read by pattern alone.
- [[a-stable-element-that-cannot-be-clicked-is-covered-not-slow]]: Playwright's 'element is visible, enabled and stable' followed by a timeout means the click was INTERCEPTED, not that the element never settled — and the trace names the intercepting element, which a pinned dependency can hide entirely
- [[a-stale-compdiff-copy-drops-unknown-flags-without-a-word]]: An old copy of the compdiff tool silently ignored flags it did not know (--steps), so rows measured the wrong tab and a phantom regression (DqZaaktype NO-MATCH 16) was reported; use the main clone and rely on the new unknown-flag guard.
- [[a-strict-ref-that-resolves-does-not-say-the-row-is-specified]]: A capability row whose requirement ref resolves under the strict tool can still cite a requirement that covers only part of the row; after 100% strict, a full re-read found 20-35% partial links (Nov 2026)
- [[a-sweep-over-empty-directories-reports-clean]]: A fleet sweep said \"none\" for all 14 apps because the clones held zero test files; GitHub code search said 0 hits because it indexes default branches, not development.
- [[a-test-class-below-unittest-main-never-runs]]: Appending a test class BELOW `if __name__ == '__main__': unittest.main()` silently drops it — the suite reports OK on a smaller count, and `python -m unittest` hides the bug because it never sets __main__
- [[a-throttled-login-answers-a-right-and-a-wrong-password-alike]]: While Nextcloud brute-force throttling is active, a correct and a wrong password both get the same fast 401, so a timing control proves nothing; the lockout banner is rendered client-side and curl never sees it
- [[absence-in-the-place-i-looked-is-not-absence]]: Three wrong root causes in one session, same shape: I looked in ONE plausible place, found nothing, and reported the thing as missing. It existed elsewhere every time — and twice the evidence was already in front of me.
- [[an-expression-of-a-pattern-matches-the-pattern]]: Five times in one session a matcher hit its own description instead of the thing — test artefacts quoting source, prose documenting an opt-out marker, a pgrep matching itself — plus the CI-instrument traps found alongside
- [[an-inserted-block-orphans-the-docblock-above-it]]: Scripted insertion before a declaration silently detaches the docblock above it — phpcs, phpstan and psalm all stayed green
- [[an-inserted-method-orphans-the-next-methods-docblock]]: Inserting a method above an existing one leaves the existing one's docblock attached to the NEW method; it happened three times in one branch, and fixing one pair does not fix the others.
- [[an-spa-shell-answers-200-for-any-path]]: A single-page-app host answers 200 with its shell for every path, so /sitemap.xml returning 200 proves nothing; control with a nonsense path and compare bytes, and take machine-file names from robots.txt
- [[basic-auth-curl-inflates-every-timing]]: curl with Basic auth makes Nextcloud bcrypt-verify the password on EVERY request — ~690ms a browser never pays. It inflated an app-bootstrap measurement 6x and produced a fabricated 'framework floor'.
- [[board-render-harness-swaps-every-blob-for-the-emblem]]: The Zuiddrecht board render script serves every /_blob image as the colour emblem, so rendered boards lie about logos and watermarks
- [[compdiff-false-differences-come-from-the-tool-and-from-the-world-moving-under-the-run]]: Many COMPDIFF board-vs-live differences in Oct 2026 were the measuring tool or the measured world, not the product: unreadable colour formats, hidden headings taken as titles, skipped board names, a stale boards copy, a test case without data, and data or code changing mid-run.
- [[compdiff-measures-live-in-dutch-locale]]: compdiff opens the live page with browser locale nl-NL, so OpenRegister returns object data (case type and status names) in Dutch even for an English Nextcloud user; set en-GB for English board pairs
- [[copying-a-menu-order-number-copies-the-wrong-thing]]: ADR-114 fixes the RELATIVE footer sequence, not the numbers, so copying another app's menu `order` value places the entry correctly only if that app runs its footer at the same numbers.
- [[counting-declarations-is-not-measuring-the-feature]]: \"0 of 20 apps declare `support`\" read as a fleet-wide gap; the block is default-ON, so every app already shipped the feature and the survey was counting overrides.
- [[counting-facet-buckets-hides-whose-rows-they-are]]: A federated search returned 3 facet buckets and they were the LOCAL buckets — counting them said \"works\", comparing them said \"covers the wrong corpus\
- [[decidesk-seeded-specs-gap]]: Decidesk's 13 scaffold-seeded status:idea specs were never wired into the opsx build pipeline — \"all specs built\" claims only ever meant \"all changes archived\
- [[diagnostics-that-run-only-on-the-failing-arm]]: A failure-only log dump made a benign warning look causal (0 vs 50); and comparing the last-green run to a much later red run invents a regression that never happened
- [[eslint-fix-hoists-imports-above-the-spdx-header]]: eslint --fix moved two imports above a file's SPDX/licence header, and prettier, eslint and all 78 hydra gates including gate-1 spdx-headers then passed
- [[every-defect-i-hit-today-reported-success]]: Six defects in one dossiq session, none of which raised; each was found only by running the thing against real data
- [[example-set-refresh-moves-dates-but-not-state-derived-from-them]]: An OpenRegister example-set --refresh re-dates records but leaves state derived from the old dates (armed timers, priority floor, raised-by, sent flags, timeline entries), and {{date:N}} values freeze on the install day, so boards must be measured on the same weekday as the refresh.
- [[gates-that-lie-about-their-own-subject]]: Four gate/CI failures whose label named the wrong subject, and the reading that identified each real cause
- [[grep-for-a-setting-matched-the-comment-about-it]]: Grepping a YAML key and taking the FIRST hit read the comment explaining the key's default instead of the setting 21 lines below. It invented a fleet-wide gap that did not exist, and I ran a 15-minute e2e suite and asked the user a question off the back of it.
- [[grep-reports-no-match-when-it-timed-out-or-saw-a-binary-file]]: A grep that timed out, or that treats a text file as binary because of one NUL byte, prints nothing and reads as 'not present'; both produced false absences in Sep 2026
- [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]]: the unifying shape behind a day of wrong measurements: a narrowed view renders identically to a complete one and never announces the narrowing
- [[inline-find-is-bfs-and-fails-relative-dates-silently]]: In the Claude Code Bash tool `find` is a shell function that runs bfs; bfs rejects -newermt '-3 days', and with 2>/dev/null a safety check fails OPEN
- [[jq-null-is-truthy-in-shell]]: gh api ... --jq on a 404 or empty array prints the literal string \"null\", which shell -n treats as present — reporting success over every failure
- [[json-load-hides-duplicate-keys]]: Python's json.load silently keeps the LAST of a duplicated key, so every assertion made through it passes while the file is malformed — a bulk edit inserting a key some objects already have is invisible
- [[name-the-identity-that-made-the-write]]: A reproduction is only as strong as the identity that made it; I pushed \"any authenticated user\" for a write that required the Nextcloud superuser
- [[never-line-grep-a-minified-bundle]]: grep -c on a minified bundle is meaningless (one line) and matches source comments — count unique ids or data: URIs instead
- [[openspec-task-checkboxes-are-not-evidence]]: decidiq's openspec tasks.md checkboxes are unmaintained — 42 changes have zero ticked and 37 of those have every file they name already present, so a checkbox proves nothing either way.
- [[pgrep-f-matches-the-shell-that-runs-it]]: 10 Oct 2026 a `pgrep -f \"occ upgrade\"` guard inside a bash -c command matched its own shell's command line, so \"upgrade already running\" was printed twice and :8080 stayed un-upgraded for an hour while lanes saw 503s
- [[screens-diff-url-flag-takes-a-path-or-it-measures-the-landing-page]]: tools/screens-diff.mjs prefixes --base to --url, so a full URL never leaves the landing page and the pixel number describes Nextcloud's own dashboard, not the board.
- [[screens-example-dates-tie-the-window-and-the-measurement-to-one-wednesday]]: The example sets resolve their dates from the server clock on the day they are loaded and the dossiq boards are drawn as on a Wednesday, so a :8080 window and the dossiq measurement that follows it must run on the same Wednesday.
- [[stop-reimplementing-the-instrument-run-the-real-checker]]: three consecutive wrong counts of dangling spec anchors (420, 2955, zero) all came from hand-rolled resolvers; every correct number came from running the repo's own checker
- [[template-repo-guards-must-survive-the-scaffold-rename]]: A CI guard in nextcloud-app-template that tests the repository NAME is rewritten by app-create into the new app's name and disables the feature everywhere; key it on github.event.repository.is_template instead.
- [[temporal-correlation-is-not-causation-name-the-code-path]]: I blamed the wrong merge three times in one day from 'X merged, then Y broke minutes later'; the refutation each time was cheap and structural, not temporal
- [[the-app-store-publishes-no-security-advisories]]: app-versions correlated 87 of 88 apps against the Nextcloud App Store, which publishes no advisory data at all — and recorded the silence as \"checked, clean\".
- [[the-instrument-answers-about-something-adjacent]]: The recurring shape behind a day of wrong measurements - the instrument answers confidently about something next to the question, so ask the authority directly and keep a control
- [[three-detectors-for-one-question]]: Measuring \"is this identifier still Dutch?\" took three instruments — the first blind exactly where the bug lived, the second unable to decide English — and real wordlists settled it
- [[throttle-measured-at-wrong-layer]]: Measuring fleet brute-force protection took three passes; the first two were wrong in OPPOSITE directions. Counting `use`-imports as attributes overstated it; then counting controller `->throttle()` calls declared launchpad's WORKING service-level throttling decorative.
- [[two-fragments-claiming-one-number]]: Parallel sessions numbering register.d fragments independently both picked 78, making the additive apply order ambiguous — the one thing the numbering exists to fix.
- [[verify-the-premise-before-hunting-the-cause]]: I eliminated twelve hypotheses across two sessions for a bug that did not exist — the five \"broken\" pages all rendered; four inversions were the tell I misread.
- [[verifying-css-with-important-hides-the-cascade-bug]]: Previewing a CSS change by injecting it with !important proves the declarations look right and hides every ordering and specificity bug, which is what actually breaks on ship.
- [[well-formed-xml-is-not-schema-valid]]: A dropped `<!--` in appinfo/info.xml still parses, so every local XML reader accepts it; only CI's xmllint --schema against Nextcloud's XSD refuses it.
- [[would-the-instrument-say-the-same-thing-if-it-were-broken]]: The test for whether a green result is evidence — five instruments in one session reported success while unable to observe the thing being claimed

<!-- MEMBERS:END -->
