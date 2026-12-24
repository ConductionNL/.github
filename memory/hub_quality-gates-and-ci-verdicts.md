---
name: hub_quality-gates-and-ci-verdicts
description: "Hydra gate behaviour (scoping, substring checks, per-gate quirks), reading CI verdicts, and local environment traps that fake a result"
metadata:
  type: reference
  node_type: hub
  hub: quality-tooling
  visibility: public
---
# Gates And CI Verdicts

**Belongs here:** hydra gate quirks (diff-scoping, informational passes, gate-40/46/47/53/57/62), reading CI logs and check lists, dependabot greens, exit codes through pipes, and box/environment traps (disk, /tmp, docker, ugrep, composer wrapper).

**Not here:** PHPMD-specific measurement → [[hub_quality-phpmd]]; coverage ratchet and test quality → [[hub_quality-coverage-and-tests]]; psalm/phpstan/phpcs/eslint/npm → [[hub_quality-analysers-and-lint]]

## From the MEMORY.md index (moved 2026-10-15)
- 🔴🔥**THE PRE-PUSH GATE MISSES `format` + `test:l10n`, AND `diff-check.sh` DOES NOT EXIST** → [gate-gaps](reference_check-strict-and-npm-lint-do-not-cover-every-required-ci-check.md) · [no-diff-check](reference_claude-md-mandates-a-diff-check-script-that-does-not-exist.md). 🔑diff the WORKFLOW's required checks against the gate command.

## 🔴🔥🔥🔥 `components.registers`: the fix that LOOKS right and binds NOTHING

OpenRegister's `ImportHandler` keys `schemasMap` by **`$schema->getSlug()`**, *not* by the
`components.schemas` key. A register listing the **keys** imports cleanly, reads as correct, and
binds **zero** schemas — decidesk measured literally `BOUND into register: 0`.
🔑🔥 **Key ≠ slug in ALL 81 decidesk, ALL 15 openbuild and 117/118 scholiq schemas**
(`ApplicationTemplate` → `application-template`). **Only live verification caught it** — no static
review would. hrmq's earlier fix is safe only because its schemas declare explicit slugs equal to
their keys.

⚠️ **The whole defect is VERSION-DEPENDENT.** OR `development` has
`ImportHandler::autoCreateRegisterIfApplication()` (auto-creates from
`x-openregister.type: application`); it is **absent from `main`/`beta`**. Testing against a
dev-branch OR made it look like a false alarm. **Reproduce against OR `main` (0.2.19) — what apps
actually depend on.** There: 9 schemas, **0 registers**, `objects/<reg>/<schema>` → **404**.

✅ Fixed 5 repos (portaliq 9/9, openbuild 15/15, decidesk 81/81, scholiq 118/118, shillinq
492/493 bound). ❌ **doriath correctly has none** — its **ADR-001 is "own tables, no
OpenRegister"**, ~30 own tables, zero `ObjectService` use, `registerObjectType()` has no callers,
and its `*_register.json` is an unmodified scaffold. **Declaring one would violate its ADR.**
⚠️ My `<install>`-gap prediction **inverted**: only shillinq had it; the other four already had one.

### Two OpenRegister bugs found underneath
- 🔴 **PASS 1 sets `schemasMap = []` per schema and restores only on success — no `try/finally`.**
  **One throwing schema discards every schema mapped before it.** Cost shillinq **74 of 493**.
- 🔴 `resolveSchemaExtension()` treats every `allOf` entry as a schema **ref** → `loadSchema():
  array given` **500**. Standard JSON-Schema `if/then/else` breaks it, so **scholiq's register
  import fails outright on BOTH `main` and `development`.**
- ⚠️ openbuild's `routes.php` references `OCA\OpenRegister\AppHost\Routes`; with OR `main` present,
  enabling it **500s every route instance-wide** ([[lazy-di-cannot-make-extends-lazy]]).

## 🔴🔥🔥 DEAD-GATE VARIANT: a diff-scoped gate emits an INFORMATIONAL PASS when nothing is in scope

`gate-53 effective-manifest-crossref` scopes on `lib/Settings/*register*.json`. On an untouched
base it reports an **informational pass**; the moment a PR touches that path it runs for real —
so it read as *newly broken by the change*. It was not: running it against the **untouched
development tree** gives **exactly 9** (decidesk) and **exactly 246** (shillinq) violations,
identical to the PRs.
🔑 **A diff-scoped gate's green means "nothing in scope changed", not "the tree is clean."**
Check by running it against the base tree directly, not by trusting the base run's conclusion.

## 🔑 `@spec` anchor slugs: apostrophes and slashes become `-`, they do NOT vanish

A large share of "unresolvable anchor" gate findings are a **slug-generation mismatch**, not a
missing requirement: the anchor was built by DROPPING the character instead of replacing it, so it
misses by one character and looks exactly like a dangling reference. **Check the slug rule before
concluding a requirement does not exist** — the two need opposite fixes, and see
[[spec-wording-a-noop-satisfies]] on how cheaply a wrong lookup manufactures an
absence claim.

⚠️🔥 **Diff-scoped + file-scoped gates make scope creep self-inflicted red.** Editing a file for an
unrelated reason pulls ALL of that file's pre-existing findings into the gate. Either fix a file's
anchors completely and deliberately, or do not touch the file — never half-touch and then need a
waiver. Two agents hit this independently (openconnector `SynchronizationService.php`, 8 anchors;
openbuild, 17), and both correctly REVERTED rather than suppress or smuggle in a spec rewrite.

## 🔴🔥 A gate that SUBSTRING-MATCHES can be satisfied by a DOCBLOCK — refuse the dodge

The agent's first attempt at gate-49 added an `@throws DoesNotExistException` line and the gate went
green **on documentation alone**. It rejected that and fixed the code instead. 🔑 **When a gate's
check is a substring match, "passing" and "fixing" are different acts** — ask what the gate can
actually distinguish before accepting its green.

## ⚠️🔥 `COMPOSER_EXIT=0` came from `tail`, NOT from composer — `vendor/` did not exist at all

Another instance of the fleet's most expensive habit: **reading an exit code through a pipe.** The
install had failed completely and the harness recorded success. Also: **PHPMD's PHP 8.4 deprecation
notices on stderr inflate a naive finding count** — normalise to `path:line:rule`.

⚠️ A **diff-scoped gate-28** pulled pre-existing licence drift into scope merely because the change
edited that file — expect this on any header-adjacent work, and fix it properly rather than
reverting the edit.

## ✅ 2026-08-05 — procest reached `ALL 59 APPLICABLE GATES PASSED — and all 59 of them ran`

First repo in the fleet to go genuinely green on gates, on a **red** base (so not a vacuous scope).
openconnector likewise hit **30 SUCCESS / 5 SKIPPED / 0 failures** on PR #1156 including E2E,
Newman, Hydra Gates and the Quality Report. 🔑 **"Everything is red anyway" stopped being a valid
premise tonight** — hold PRs to the real bar.

## ⚠️ A PR can be a REPAIR for a branch that is already LIVE-BROKEN

shillinq #423 carried a "must land together with docudesk" warning — but docudesk's
`SigningProvenance` and its 6-param constructor were **already on `development`**, so shillinq was
broken *in production terms* until the PR landed. 🔑 **Re-check a co-landing warning before
honouring it**: the partner change may already have shipped, which inverts the risk from "do not
merge yet" to "merge urgently".

## ⚠️🔥 gate-62's `lib/` scan is NOT diff-scoped — it blocks EVERY manifest-touching PR in a repo

pipelinq's gate-62 fails **identically on `development`** (same single violation:
`lib/Service/NoteEventService.php:143` self-HTTP-calls OR's objects API via `IClientService`).
Because its scan is repo-wide rather than diff-scoped, **every manifest-touching PR in pipelinq is
blocked until that one violation is fixed in its own change.** 🔑 A non-diff-scoped gate turns one
pre-existing defect into a permanent merge block for a whole class of change.

⚠️ Related: **gate-47 mis-classifies by grepping the WHOLE FILE** for `requesttoken` rather than the
changed hunks — so a PR whose hunks are CSS tokens and a chevron column is told to add a CSRF test.
Two agents hit this independently; neither used the opt-out. It needs an upstream fix to classify
on hunks.

## ⚠️ 2785 PHANTOM `vendor/` entries in a two-month-old PR diff

pipelinq #645 shows **6109 files**, ~95% artefact. The `vendor/` entries were tracked at the merge
base and deleted **independently on both refs**, so they appear as changes while existing on
neither — `contents/vendor` 404s on each ref and returns 11 at the base. Genuinely committed by the
branch: **52 `.phpunit.cache/code-coverage/` blobs despite `.gitignore`**.

🔑 **A huge diff on an old branch is usually merge-base artefact, not work.** Check whether a path
exists on *either* ref before counting it, and check whether the content already landed separately
— half of #645 (the schema.org model) had shipped in #331/#340 a month earlier.

## ⚠️ `docker kill --ancestor` killed the SHARED dev instance

An agent's ancestor-filtered kill matched the shared `nextcloud` container. It restored it (HTTP
200, `needsDbUpgrade:false`) and disclosed it. 🔑 **Filter container ops by exact NAME, never by
image/ancestor** — the fleet rule against bulk docker ops exists for exactly this.

⚠️ Its restore also revealed why removing an app directory can break a restart: **the app was still
REGISTERED in Nextcloud.** ✅ The durable removal is `occ app:remove <app>` first (unregisters +
runs uninstall steps), *then* delete the directory. Deleting the directory alone leaves NC looking
for an app that is gone.

## ❌ MY OWN ERROR: I bumped 6 repos to v1.5.0, the wrong tag

**v1.5.0 is precisely the tag that exits 99 on every mainline push.** The floor is **v1.5.1**
(`.github#179`), and the actual contract is now **no pin at all** (`.github#177`).

🔑 And my duplicate-check failed for an instructive reason: I searched open PRs for titles matching
`v1.5.0|hydra-gates-ref` and found none — **because the unpin PRs REMOVE that key rather than
naming it.** A search shaped around the thing being deleted cannot find the deletion. All 6 were
duplicates of existing PRs; closed as superseded.

⚠️ Same family, from another agent: *"my first before/after table was wrong in the flattering
direction — I copied the baseline helper AFTER patching it, so both columns ran the fixed matcher.*
**A baseline captured after the edit is not a baseline.**"

## 🔥🔥🔥 A DEPENDABOT PR'S GREEN TICKS OFTEN MEASURE SOMETHING ELSE (2026-08-10)

Twice in one night, on different repos, a dependabot PR was green while **the
checks that ran could not see the change**:

- **scholiq#294** — branch `dependabot/npm_and_yarn/**docs**/…`, changing exactly
  one file: `docs/package-lock.json`. **The only workflow that builds `docs/`
  triggers solely on the `documentation` branch.** So all **24 green checks
  exercised the app's ROOT `package.json`**, which the PR does not touch.
- **openbuild#6** — `gh pr checks` returns **exactly two** checks (`lint-check`,
  `exporter-e2e`), both green. **`Code Quality` has NEVER run on it**, so
  `Frontend Build` and the 1375-test suite produced **no signal** about a bump
  containing **vitest 1→4**, vite 5→6, cyclonedx 4→6. Also 284 commits behind
  with a failed rebase — ask for **`@dependabot recreate`**, not `rebase`, so the
  lockfiles regenerate against a tree that exists.

🔑 **Count and NAME the checks that ran, and ask whether any of them touches the
files the PR changed.** "All green" is meaningless if the relevant job never
started. scholiq built the docs site itself under npm 11.13.0 and verified every
bump was **installed, not cache-served**, before merging.

## gate-46 `@spec` anchors: the biggest cause is an UNRESOLVABLE SPELLING

Measured 2026-08-10 across openregister and shillinq. gate-46's counts are never
"N separate problems" — the gate itself says *"fix the TARGET, not each tag"*.
Three distinct causes seen so far, in descending size:

1. 🔥 **A `tasks.md` checklist anchored as if it were a heading.** shillinq: **119
   of 158**. The task lists are written `- [x] **Task 3.1:**` while the tags say
   `#task-3-1` — **a spelling neither the dot nor the dash form can ever
   resolve**, because a list item is not a heading and produces no anchor at all.
2. **A heading that was REWORDED while the tags kept the old wording.**
   openregister: 5 findings, 1 target — `#…starts-or-stops-a-path` after the
   heading became "triggers or ends a path". Every target FILE resolved, which is
   what makes this read as a missing document when it is an anchor.
3. **Change dirs that were archived or never existed** (shillinq: 39).

🔑 **Check the FILE exists before calling a target missing.** If it does, the
failure is the anchor.

⚠️🔥 **Do not write your own slug-deriving sweep and then believe it.** Mine
reported **416 unresolved** where the gate reported **4** — it could not resolve
explicit ids (`#req-or-man-012`) or `tasks.md` anchors. **If your count disagrees
wildly with the gate's, YOUR script is wrong.** Same family as
[[my-own-measurements-outran-their-evidence]].

Relevant to pipelinq's 1038 `@spec` tags naming `openspec/changes/…` — before
touching those, find out which of the three causes they are.

## An `enable-*` input that is only in a COMMENT is not set

shillinq's caller block mentions `playwright` **once, inside a comment**, and
`enable-playwright` is never actually set. Default is false, so the Playwright
job has returned `skipped` on **every run it has ever produced** (7 of 7 checked,
2026-08-10; filed as shillinq#490, PR #440 exists to fix it).

🔑🔥 **gate-19 then counts traceability against a suite that has never
executed.** Writing 279 `@e2e` tags for a job that does not run is motion, not
evidence — it would turn a real gap into a green. **Fix the wiring before
burning down the coverage gate.** Fifth known way an e2e suite silently never
runs, alongside `playwright-test-path` scoping, `testIgnore`, `GREP_INVERT`, and
two competing Playwright configs. See [[dead-gates]].

## ⚠️ A full disk truncates `node_modules` and the build failure looks like YOUR change

Measured twice on 2026-08-11. The box hit 100%, `node_modules` was truncated
mid-install, and the resulting build failure was **indistinguishable from a
defect introduced by the change under test**. 🔑🔥 **That coincidence gets good
changes reverted.** Check `df -h` before believing a sudden inexplicable build
break. (An `Edit` failing with `ENOSPC` is the honest version of the same event.)

## ✅ gate-40's false-positive rate does NOT transfer between repos

Fleet warning was ~40% FP on pipelinq and ~13% on openregister. **Measured on
procest: 0 of a random 20 (seed 40), each checked against real source.** Its 157
findings are ONE hand-rolled idiom repeated — `<label>` with no `for=` beside an
unlabelled `<input>`: visually labelled, programmatically anonymous. 14/20 that
shape, 5/20 `:placeholder`-only, 1/20 a `<span>`.
🔑 A local run reproducing CI's count EXACTLY (157) before any edit is what
proves you sampled the checker CI runs. 🔑 A bare `id` does **not** close
gate-40 — which also rules out checker blindness. **Sample per repo; do not
inherit an FP rate.**

⚠️ decidesk's registry-drift failures (`kvk`, `opencorporates`) are an
**OpenRegister** defect: OR ships `KvkProvider`/`OpenCorporatesProvider` in PHP
with **no JS registration anywhere**. The consumer's drift test is correctly
catching it; the fix belongs upstream.

## ✅ Not every PR is blocked by the register scoper

shillinq: #506, #507 and #499 touch **no register JSON and no manifest**, so
gate-53's `ALL` scoper never triggers for them — they can land independently of
the 179 gate-51 titles and gate-54's 95. 🔑 Check what a PR actually TOUCHES
before inheriting a blocker from a sibling branch.

⚠️ Recurring: a **stale local `development`** (aa8ff276 while origin was
73db3c7f) made a branch-freshness table print "CURRENT" for three branches that
were 1 behind. **Measure against `origin/<branch>`, never the local ref.**

## ⚠️🔥🔥 A STATED authorization invariant with ZERO enforcement (openregister)

`clearInheritFromPublicCache()` — its own docblock says: *"Any path that mutates
authorization and then re-reads it within the same request must bust this cache
to avoid serving a stale verdict."* **Nothing in production calls it**; the only
callers are unit tests (gate-57).

🔑🔥 The rule is written down, the mechanism exists, and **no code path invokes
it** — so a request that mutates authorization can re-read a **stale verdict**.
Same shape as shillinq's `WriteOffReasonGuard` (declared one level above where
anything reads) — **a rule that exists and enforces nothing.** In the foundation
repo, so every app inherits it. Needs its own PR + tests.

⚠️ Also left red there: gate-32's single finding is a hand-rolled backdrop in
`BulkTranslateDialog.vue`, which **has no importer anywhere in the tree** —
unmounted UI. 🔑 Polishing it would fix a gate on **dead markup**; check whether
a finding's file is even reachable before styling it.

## ⚠️🔥🔥 A GREP SUBSTRING COLLISION mis-classified 3 services as orphans

procest gate-57, 2026-08-11. A triage reported "12 of 17 orphans have an existing
consumer, 5 have none". **The real split is 14 / 3.** The grep for
`ChecklistService` matched it as a **substring of the unrelated
`InspectionChecklistService`**, so three services with real consumers were
reported consumer-less.
🔑 Anchor the pattern (`\bChecklistService\b`, `->checklistService`, a `use`
statement) before classifying. **Service names nest inside each other constantly**
— `X` inside `FooXService` — and the error direction is "looks like dead code",
which invites deletion.
🔑 The headline conclusion survived and strengthened: **the large majority of
gate-57 "orphans" are WIRING GAPS, not dead code.**

## ⚠️🔥🔥 ECHOED SCRIPT SOURCE read as emitted output — 3rd instance tonight

An agent nearly filed a fleet-wide issue claiming coverage-enforcement and axe
were disabled. The `::warning::` lines it read were **the workflow's own script
source echoed into the log with ANSI codes**, not output the run produced. The
genuinely-emitted line said the opposite. Retracted before filing.
Two earlier instances the same night: a gate-60 "false green from missing node
deps" diagnosis built on echoed source, and the general case of **commit messages
quoting gate output via `git log`**.
🔑🔥 **A CI log contains at least four kinds of verdict-shaped text that are not
verdicts**: quoted commit messages, PR bodies, the gate's own summary reprint,
and **echoed script source**. Filter to timestamped emitted lines.

## ⚠️ STANDBY/REBOOT WIPES `/tmp` — worktrees and gate logs vanish

2026-08-11: the laptop slept, the root device changed on resume, `/` went 3.9G →
18G free, and **every agent worktree and gate log under `/tmp` was gone.**
🔑 After any resume: re-create worktrees, **re-pin the gate package to CI's SHA**,
and never trust a cached local count from before the sleep. Also assume any CI
run you were waiting on may have been cancelled — **cancelled is no verdict.**

✅ Good practice to copy: proving a coverage finding is credited by a REAL test
rather than an annotation — **measure both directions**: 126 findings with the
test file present, 127 without it.

## Reading CI verdicts — moved from MEMORY.md 2026-08-13

- ⚠️🔥🔥🔥 **A "green" baseline run may never have RUN the job** → [baseline-never-ran](reference_a-baseline-run-that-never-ran-the-job.md). OR dev: 32 jobs, 0 failures, **no Hydra Gates job at all**. Three times in one session an EMPTY/PARTIAL `gh` query read as a clean baseline. 🔑 print `jobs | length` + the job's OWN conclusion. ⚠️ your PR BODY is echoed into the gates log → decoy filename hits.
- 🔴🔥🔥🔥 **ONE bad push to `quality.yml@main` FAILS EVERY REPO** → [unpinned-shared-workflow](reference_unpinned-shared-workflow-fails-every-repo.md). Signature: **`total_count=0` jobs · `failure` · run NAMED BY ITS FILE PATH**; reads like "my merge broke it". ⚠️ add **`--event push`**; `gh run rerun` REFUSES them. ✅ `.github`'s **`quality.yml resolves (job count > 0)`** check is the positive control.
- ⚠️🔥🔥🔥 [`gh run list --branch X` returns the newest run of ANY workflow](reference_gh-run-list-branch-returns-any-workflow.md) — needs `--workflow "Code Quality"` + `--event push`. ⚠️ `gh run view --job --log` returns **0 bytes, exits 0**; use `gh api .../jobs/<id>/logs`. ⚠️ `gh api search/code` **lags and 403s at 30/min** — an empty hit list is not absence.
- ⚠️🔥🔥🔥 **VERDICTS THAT WERE MANUFACTURED, NOT MEASURED** → [controls-that-pass-wrong](reference_controls-that-pass-for-the-wrong-reason.md) (`require('ajv')` resolves **upward**; `git check-ignore -q` exits 0 **when a negation matches**) · [phpmd-baseline-autodiscovered](reference_phpmd-baseline-autodiscovered-self-comparing-test.md) (a self-comparing test reported "suppresses nothing"; it suppressed 153 — 🔑 ask of any A/B: **what would make these arms differ?**) · [spec-wording-a-noop-satisfies](reference_spec-wording-a-noop-satisfies.md) (**SEVEN** false "X doesn't exist" claims — evidence is `git show origin/<branch>:<path>`) · [403-parsed-as-empty](reference_a-403-body-parsed-as-empty-success.md) (**print the STATUS CODE in every probe**).

## 🔴 `| tail -N` ON A GATE HIDES THE FINDINGS IT EXISTS TO SHOW

Measured 2026-08-28. I ran `phpcs … | tail -4`, saw

```
--------------------------------------------------------------------------------

Time: 94ms; Memory: 8MB
```

and read it as clean. It was **163 errors in 4 files** — phpcs prints the
findings ABOVE the summary, so a tail shows only the footer, and the footer of a
failing run looks exactly like the footer of a passing one.

🔑 **Never judge a gate by a tailed transcript.** Use the tool's own summary
(`--report=summary`), its exit code, or a count — something whose value CHANGES
when there are findings. The same applies to `phpmd` (findings print before
nothing at all, so an empty tail really is clean — the opposite convention, which
is itself a reason not to eyeball either).

Postscript, on that particular run: `phpcs.xml` scans `<file>lib</file>` ONLY, so
test-file findings are outside the gate — pre-existing test files show the same
counts (28 in `CreateTaskHandlerTest`). The tail had hidden something that turned
out not to matter, which is the worst way to be right.

## Hydra gates only scope to a diff once the work is COMMITTED
Run `run-hydra-gates.sh --scope-to-diff` against a dirty tree and `origin/development` *is* `HEAD`, so the runner reads it as a mainline push and judges the **whole tree**. Measured 2026-09-04 (decidiq#1142): the first run reported 70 methods missing `@spec` in files the change never touched, plus manifest findings from a directory the diff did not contain. Commit first, then scope — and if a scoped run suddenly reports findings far outside your diff, check `git status` before believing any of them.

Corollary seen the same day: a **diff-scoped run cannot tell you whether `development` is green**. decidiq's diff-scoped run passed while a full-tree run on a pristine clone of the same base failed gate-22 (2), gate-53 (2) and gate-102 (6) — all pre-existing manifest debt the scoped run correctly never looked at. To claim "pre-existing", run full-tree on a **pristine clone of the base commit**, which is the only thing that separates your findings from the branch's inheritance.

## `grep` on this box is ugrep, and `?` is a quantifier

2026-09-22: `grep -c 'return is_array($p) === true ? $p : [];' <file>` printed
**0** for a line that was present, twice, in that file. The system `grep` is
ugrep, which reads `?` as a quantifier rather than a literal, so the pattern
never matched the ` ? ` in a ternary. A python `s.count(literal)` on the same
file returned 1. ugrep has also refused a `grep -oE` with `{0,400}` as
"exceeds complexity limits" on the same day.

🔑 This weakens CLAUDE.md's "measure the blast radius read-only first with
`grep -n`" rule exactly where it matters most, because **a pattern that
matches nothing looks the same as a change that is not needed.** For an exact
literal, count with `python3 -c` or `grep -F`, and make the edit script
ASSERT the count it expected before writing. The assertion is what caught it.

- 2026-09-27: the `~/.local/bin/composer` wrapper runs `$HOME/.local/share/composer.phar`, so under a PRIVATE HOME (the shared-cache rule) `composer check:strict` finds no phar; at least one lane recorded exit 0 on a run that never happened. Every lane hit it. Fix: `ln -s ~/.local/share/composer.phar $PRIVHOME/.local/share/composer.phar` (or run `php ~/.local/share/composer.phar` directly), and trust the log verdict line, not the exit code.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (12)

- [[sig-good-code-first-rating-second]]: SIG programme rule (Ruben 5 Nov 2026) - remove dead and duplicate code first even when the SIG rating estimate dips; fix size/complexity/params in the same touch, never a second pass
- [[speed-is-a-failing-test]]: Ruben 24 Nov 2026: speed is a failing test fleet-wide; every API request <= 100 ms and every main page usable <= 300 ms warm (CI ceiling 3x: 300 ms / 1 s), enforced by Newman response-time asserts, a Playwright perf spec and a hydra gate.
- [[sig-maintainability-thresholds-and-baseline-2026-10]]: SIG reviews openregister + Woo apps; its 4-star thresholds are far stricter than our phpmd defaults, and the 2026-10-29 baseline fails unit size, complexity and interfacing in all three apps
- [[a-403-body-parsed-as-empty-success]]: I read a 403 Forbidden as 'the feature returned nothing' for several debugging steps — d.get('pages', []) on {\"error\":\"Forbidden\"} prints an empty success
- [[a-baseline-run-that-never-ran-the-job]]: Attributing a PR failure by diffing against a 'green' development run is worthless unless you prove that run RAN the job. On 2026-08-12 openregister's development run had 32 jobs, ZERO failures — and no Hydra Gates job at all. Also: empty/partial gh queries read as clean baselines three times in one session.
- [[environment-failures-disguised-as-application-failures]]: Four fleet-wide defects found 2026-08-11 where a broken environment or gate reported itself as broken application code
- [[gh-run-list-branch-returns-any-workflow]]: gh run list --branch X --limit 1 returns the newest run of ANY workflow — reading it as the quality verdict mis-reported 4 of 17 apps as green
- [[opensourcehealth-five-stars-is-structurally-unreachable]]: The checker's opensourcehealth criterion cannot reach 5 stars for any app on @nextcloud/vue: axios caps freshness at 3, @nextcloud/vue's own tree caps activity at 3 (in practice 2), so the max mean is 21/5 = 4.
- [[our-sig-estimator-is-optimistic-calibrate-on-their-snapshot]]: Our openregister maintainability estimator (check_sig_maintainability.py) overrates unit size/interfacing/coupling by 0.4-0.65 and entanglement by 1.2-2.8 against SIG's real scan of c14c238; quote calibrated or structural facts, never raw ratings
- [[the-checker-floor-and-where-it-is-enforced]]: Every fleet app commits .checker-floor.json (Common Ground checker status per criterion, best seen, plus score); checker_floor.py in .github hydra-gates/scripts/lib compares (exit 0 holds, 1 worse, 2 NORESULT, 3 no floor, 4 improved); enforced by diff-check, fv-merge.py, integrate.sh and the enable-checker-floor job
- [[the-maintainability-floor-and-where-it-is-enforced]]: Every fleet app commits .maintainability-floor.json (overall + per-property ratings, tolerance 0.01); floor_check.py in .github hydra-gates/scripts/lib compares; enforced locally by diff-check, fv-merge.py, integrate.sh verdict and FV.txt; raised by raise-floors.sh
- [[unpinned-shared-workflow-fails-every-repo]]: Every repo does `uses: ConductionNL/.github/.github/workflows/quality.yml@main` — unpinned. One bad push there fails the whole fleet's CI at once, with a signature (0 jobs, run named by file path) that reads as though each repo broke itself.

<!-- MEMBERS:END -->
