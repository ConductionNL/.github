---
name: hub_gates-scope-and-baselines
description: "Diff-scoped gates over an empty or wrong base, full vs diff scope, ratchets and baselines, suppression counts"
metadata:
  type: reference
  node_type: hub
  hub: dead-gates
  visibility: public
---
# Gates: scope and baselines

**Belongs here:** a gate that ran but examined nothing or the wrong set: diff-scoping, empty or stale base, `base == HEAD` push runs, NOT APPLICABLE read as PASS, full scope vs diff scope, ratchets and baselines (coverage, phpmd, l10n), suppression stripping and baseline shrinks.

**Not here:** workflow wiring that stops a gate running at all → [[hub_gates-workflow-wiring]] · a gate whose matcher is wrong → [[hub_gates-detection-logic]] · CI output reading → [[hub_ci-lies]]

Part of [[dead-gates]].

## Contents

- 8. A ratchet that is red because things got BETTER
- 🔴🔥🔥🔥 Variant 15 (2026-08-04) — DIFF-SCOPED GATES: 291 failures behind green ticks
- 🔑 "Recency is not provenance"
- ✅ When a gate is UNREACHABLE, run its measurement by hand
- 🔴🔥🔥 A gate whose FP RATE makes its own burn-down UN-MERGEABLE
- ✅ A committed build ARTEFACT is a perfect old-pin baseline
- 🔑 Strip suppressions with a LENGTH-PRESERVING RENAME, never by deleting lines
- ✅ The load-bearing control when removing suppressions
- 🔑 A baseline shrink is only real if a rule family leaves ENTIRELY
- 🔴🔥🔥🔥 Variant 30 — a GREEN BASE RUN is VACUOUS: `SCOPE WAS EMPTY: 0 files differ`
- 🔴🔥🔥🔥 Variant 30b — a base run GREEN in 22 SECONDS: *"diff base did not resolve, or the app checkout is shallow"*
- ❌❌ BOTH of my vacuous-scope TELLS were WRONG — corrected 2026-08-06
- ✅ THE SOUND TEST: reconcile the header's file count against the REAL diff
- ⚠️ ROLLING v1.5.0 TURNS GREEN RUNS RED — and why that is not simply good
- 🔴🔥🔥🔥 A MAINLINE-PUSH GATE GREEN SAYS ALMOST NOTHING — it scopes ~1 FILE
- ✅ "ZERO CHEAP WINS" — reported with positive controls in BOTH directions
- 🔴🔥🔥🔥 Variant 37 — a STALE BASE makes BASE-ONLY failures look like PR regressions
- ✅ RECONCILING A SCOPE COUNT: 35 vs 36 were BOTH right
- ✅ A GATE THAT DOCUMENTS ITS OWN SCOPE COLLAPSE — the best kind of proof
- 🔴🔥🔥🔥 THE `development → beta` SYNC PR IS *NOT* THE FULL-TREE INSTRUMENT EITHER
- 2026-08-08 — doriath: 19 → 18 (honest) → 12, and #180 built so it CANNOT go green blind
- 2026-08-08 — 🔴🔥🔥🔥 "63 OF 63 APPLICABLE GATES RAN" IS OVERSTATED — 436 findings hid behind it
- 2026-08-08 — ✅ THE RECIPE for the three hidden gates: `--scope-to-diff --base <root>`
- 2026-08-08 — 🔴🔥🔥🔥 1,465 FINDINGS HIDDEN BEHIND GREEN LINES IN 3 OF 16 REPOS. Fixed and merged.
- 2026-08-08 — ❌❌ the diff-scoped-inside-helper family is SIX gates, not three or four
- 2026-08-08 — gate-19 is diff-scoped PER FILE: editing a spec pulls PRE-EXISTING scenarios into scope
- 2026-08-08 — 🔴🔥🔥🔥 #258 — THE FIX I CELEBRATED — INTRODUCED A REGRESSION. Wrong category.
- 2026-08-08 — #268 fixed (PR #270): the four outliers reclassified `na`, all coverage-98 runs clear
- 🔴🔥🔥🔥 A GREEN `Hydra Gates` on `development` does NOT mean the tree is clean
- 🔑🔥🔥 CORRECTION TO MY OWN RULE: full scope is not a SUPERSET of diff scope
- 🔑🔥 Diff-scoping turns a PARTIAL disposition into a blocker
- 🔴🔥🔥 `HYDRA_GATE_BASE_REF` makes gate-19/26 SELF-DESCOPE while printing "Scope: full repo"
- ⚠️🔥 NOT APPLICABLE is not a PASS — gate-26 over an EMPTY scope
- 🔴🔥🔥🔥 "NON-COVERAGE ZERO at full scope" DOES NOT MEAN CLEAN — the diff-only gates are invisible
- Moved from MEMORY.md 2026-09-08 (index over budget)

## 8. A ratchet that is red because things got BETTER

openregister `Coverage Baseline Check`: baseline 55.54 recorded, **58.8
measured** — coverage improved and nobody committed the recomputed value, so
development sat red. A permanently-red gate stops working: the next genuine
regression lands on an already-red branch and is indistinguishable from the
standing noise. Fix is the value the job's own error message hands you
(or#2319).

---

## 🔴🔥🔥🔥 Variant 15 (2026-08-04) — DIFF-SCOPED GATES: 291 failures behind green ticks

Enabling Hydra Gates in 19 repos produced **"19 of 22 green"**. That number was **worth nothing**.
The log says so outright:

```
[hydra-gates] Scope: diff vs origin/development — 3 changed file(s)
```

Three files, **all of them the enablement PR's own** — the caller, `.coverage-baseline`,
`coverage-guard.php`. **No `lib/`, no `src/`, no `routes.php`.** **58 gates "passed" in ~1.5 s
having read nothing.**

Re-run against the **full tree**: **291 failing gate-checks across 16 repos** (range 6–24),
**every one behind a green tick**.

🔑🔥 **Worst is openregister at 24 — including gate-6/7/8/9, the ENTIRE ADR-005 authorisation
family** — in the repo that had the flow `retry()` open IDOR and the default-open `authorization`
block. The only three gates that went red in CI (docudesk/procest/scholiq, gate-5 route-auth,
11 unreachable endpoints) are simply **the ones that are not diff-scoped**.

🔑🔥 **A diff-scoped gate's green certifies only the diff.** Turning one on in a CI-only PR proves
nothing about the repo. **Always re-run a newly-enabled diff-scoped gate against the FULL TREE
before believing its verdict** — and note that `ajv` must be installed, as CI does, or you measure
a fallback path instead (a fleet-wide "roadmap enum defect" was reported and then withdrawn for
exactly that reason).

Same family, milder: **`gate-53 effective-manifest-crossref`** scopes on
`lib/Settings/*register*.json` and emits an **informational pass** on an untouched base — decidesk
and shillinq each had **9** and **246** violations that had always been there.

## 🔑 "Recency is not provenance"
Two coverage baselines were read from **the newest artifact**, which turned out to be *another
branch's* PR run — docudesk 52.88 vs the true **61.39** (10 961 vs 16 778 statements). **Check
which run an artifact came from, not just that it is the latest.**

## ✅ When a gate is UNREACHABLE, run its measurement by hand

Gate-4 is diff-scoped to `composer.json`/`composer.lock`, so a PR not touching those can never
satisfy it. Rather than waive it, an agent **ran the check the gate would have run** —
`composer audit --locked` → *"No security vulnerability advisories found"*, exit 0, on all three
affected repos. 🔑 That converts an unreachable gate into real evidence instead of an excuse.

## 🔴🔥🔥 A gate whose FP RATE makes its own burn-down UN-MERGEABLE

**gate-40 form-label-association: 1,365 findings, 790 FP (58%).** **gate-46: 2,630, 1,479 FP (56%).**

Because these gates are diff- AND file-scoped, touching a file drags in its pre-existing findings —
and when the residue is 100% false positives, the PR **cannot** go green without either suppressing
or writing something wrong. The measured example: adding `aria-label` to
`NcCheckboxRadioSwitch` elements that already name themselves from their default slot would
**OVERRIDE the visible label** — an accessibility regression to satisfy an accessibility gate.

🔑 **Fix the GATE before sweeping the fleet with it**, or you queue up PRs that are all
un-mergeable for the same reason. FP modes filed on .github#158: gate-46 prefix-vs-equality in its
own `:`-tail rule (351), trailing parenthesised requirement IDs (944), `- [~]` checkboxes invisible
to the task rule (28, and it silently shifts positional `#task-N` resolution); gate-40
`NcCheckboxRadioSwitch` default-slot labels (461), implicit `<label>` wrapping (268), dynamic
`:id`/`:for` (56), matches inside comments (5).

## ✅ A committed build ARTEFACT is a perfect old-pin baseline

nldesign's nc-vue bump was the one that genuinely could have changed rendering — its
`scripts/build-icons.js` deep-imports `src/icons/*` and materialises **tracked** SVGs. Because those
SVGs are committed, rebuilding and diffing them proves the change: **zero asset drift across all
2526 icons**, confirmed twice. 🔑 When a repo commits generated output, use it — it is a free,
exact before/after that needs no running instance.

## 🔑 Strip suppressions with a LENGTH-PRESERVING RENAME, never by deleting lines

Measuring "true" counts by **deleting** `@SuppressWarnings` lines shifts every subsequent line
number, so findings no longer match on `path:line:rule` and the masked set inflates — an agent got
**470** where the truth was **162**. ✅ Rename the annotation in place (same byte length) instead.

## ✅ The load-bearing control when removing suppressions

Remove N annotations and confirm the finding count does **not rise**. launchpad: **48 annotations
deleted, zero rise in the 349** — proving none of them was masking a live finding. Without that
check, deleting a suppression and deleting the evidence look identical.

## 🔑 A baseline shrink is only real if a rule family leaves ENTIRELY

launchpad's baseline went 235 → 106 entries, and the point is not the number: **Cyclomatic (39),
NPath (33) and LongMethod (23) left completely**, so a newly-complex method now FAILS CI instead of
being pre-forgiven. Two families (`MissingImport` 4, `ShortVariable` 2) were **already dead
licences** — entries covering nothing, pure standing permission. Since an entry is
`(rule, file)`-scoped, only whole-family removal restores enforcement.

## 🔴🔥🔥🔥 Variant 30 — a GREEN BASE RUN is VACUOUS: `SCOPE WAS EMPTY: 0 files differ`

In CI the gates are diff-scoped, so **on a `development` push the scope is empty and every
diff-scoped gate reports PASS having examined nothing.** Measured: larpingapp's base run printed
`SCOPE WAS EMPTY: 0 files differ` and **gate-28 PASS on the very tree whose 5 files carried AGPL.**

🔑🔥 **NEVER use a green base run as a per-repo baseline.** This session leaned on
"also red on the base" as merge evidence throughout — that reasoning is sound for a RED base, and
worthless for a GREEN one. A green base may simply mean nothing was in scope.

✅ The honest per-repo baseline is a full-tree measurement, or a PR whose diff actually contains the
files in question. Confirm the scope line before reading any gate verdict.

## 🔴🔥🔥🔥 Variant 30b — a base run GREEN in 22 SECONDS: *"diff base did not resolve, or the app checkout is shallow"*

shillinq's `development` Hydra Gates job **passed in 22 seconds** having put **zero files in scope**,
so all **63 diff-scoped gates reported PASS over nothing**. Run locally unscoped, that same commit
fails **18 gates**.

🔑🔥 Two distinct ways the scope silently empties, both producing a fast green:
`SCOPE WAS EMPTY: 0 files differ` (push to the base branch) and
**`diff base did not resolve, or the app checkout is shallow`** (a shallow clone).
**DURATION is the cheap tell** — a full gate run does not finish in 22 seconds.

⚠️ This invalidates "also red on the base" reasoning wherever the base was green. Only a **red**
base is evidence. Check the scope line and the duration before using any base run as a baseline.

## ❌❌ BOTH of my vacuous-scope TELLS were WRONG — corrected 2026-08-06

I told the fleet to detect a gate run that examined nothing by (a) the string
`SCOPE WAS EMPTY: 0 files differ` and (b) a short duration. **Neither survives measurement:**

- **The phrase appears ~3× as COMMENT TEXT** in the gates source, so a bare `grep -c` proves
  nothing. And a **hydra-gates reporting bug** prints that epilogue while the same log's header says
  `Scope: … 10 changed file(s)` and every gate ran — a false positive.
- **Duration is not the tell**: scholiq's **genuinely red** gate run finished in **28 seconds**.

✅ **The reliable discriminator is the EMITTED, timestamp-anchored line**:
`^<timestamp>Z \[hydra-gates\] SCOPE WAS EMPTY` — a real log line, not the phrase anywhere in the
file — cross-checked against the header's own `Scope: … N changed file(s)`.

🔑🔥 Note what happened here: **I invented a heuristic from one observation and broadcast it to nine
agents.** It was wrong in both directions. The lesson is the session's own lesson turned inward —
*a discriminator is a claim about the instrument and needs its own positive control.*

⚠️ Duration DOES cleanly separate the two **cancellation** kinds: a concurrency cancel lands within
~9 seconds of start; the shared workflow's `timeout-minutes: 45` lands at **45m16s–45m28s**.

## ✅ THE SOUND TEST: reconcile the header's file count against the REAL diff

Better than both greps I proposed, and better than the emitted-line match:

```
[hydra-gates] Base ref: origin/development (auto-detected) = af1a1bcd
[hydra-gates] Scope: diff vs origin/development — 33 changed file(s)
git diff --name-only af1a1bcd 2729239e | wc -l   ->  33
```

🔑🔥 **It catches what NO grep can: a scope that is non-empty but WRONG.** A mis-resolved base or a
shallow checkout yielding 4 files instead of 33 prints a perfectly healthy-looking
`Scope: … 4 changed file(s)` and silently gates **12% of the PR**. **Non-empty ≠ complete.**

🔑 And a useful asymmetry the same agent pointed out: **the emitted-line grep can only ever produce
a false "vacuous" reading, never a false "non-vacuous" one.** So a `0` result from it was never in
the risky direction — my retraction did not invalidate merges made on it. **When a test can only
err in one direction, say which** — it decides whether a correction is urgent or merely tidy.

## ⚠️ ROLLING v1.5.0 TURNS GREEN RUNS RED — and why that is not simply good

Every push-to-mainline scoped run has **`base == HEAD`** (the gate diffs `development` against
`origin/development`), so scope is 0 files: v1.3.0 passed vacuously, **v1.5.0 exits 99**.

🔑 **Neither is useful.** A permanent red on every mainline push is as uninformative as a permanent
green, and it trains people to ignore the gate — the exact failure this programme exists to end.
✅ The fix is to scope a push against **`github.event.before`** (what actually changed in that push),
reserving exit 99 for genuinely unresolvable bases. Dispatched before rolling.

## 🔴🔥🔥🔥 A MAINLINE-PUSH GATE GREEN SAYS ALMOST NOTHING — it scopes ~1 FILE

The push-scoping fix I championed (scope `github.event.before`..HEAD instead of HEAD..HEAD) is
correct, **and it has a consequence I celebrated past**: a push to `development` typically contains
**one commit**, so the gate scopes **1 file**.

Measured across the fleet's passing push runs:

| repo | files gated |
|---|---|
| openconnector, pipelinq, nldesign, portaliq, softwarecatalog, openbuild | **1** |
| procest **5** · scholiq **5** · openregister **6** | |

🔑🔥 **So "Hydra Gates = success on development" is a statement about one file.** ✅ The honest
full-tree measurement is the **`development → beta` sync PR**, whose base is `origin/beta` and whose
scope is the whole accumulated release delta (146–3118 files).

❌ **This invalidated my "openregister and procest are fully green" claim a second time.** Measured
against `origin/beta` with the same gate binary:
- **procest — 25 failing gates, 640 findings** (scope 1317), including gate-57 ×13
- **openregister — ≥18 failing gates, ≥594 findings** (scope 5478)

Their CI green came from a 5- and 6-file scope. **True fleet scale: 8 repos = 139 failing gate
instances / 2,845 findings; with procest + openregister, >3,900.** Worst: gate-16 spec-coverage
**924**, gate-19 e2e-coverage **706**, gate-46 **331**, gate-40 **174**, gate-58 **143**.
gate-19 alone means ~700 honest Playwright tests.

## ✅ "ZERO CHEAP WINS" — reported with positive controls in BOTH directions

doriath's phpmd: reported **35**, true **143** (80 suppressions mask 108). The agent proved there was
nothing easy left rather than asserting it:
- dead-dependency scan found **0** unused injected deps — **control: an injected `$neverUsed` WAS
  detected**;
- all **75 distinct `(file, rule)` suppression pairs are load-bearing**, 0 dead — **control: an
  injected impossible pair WAS reported dead**.

🔑🔥 **A null result needs a positive control exactly as much as a finding does.** "I found nothing"
and "my scanner is broken" are otherwise identical.

⚠️ Four of the 35 sit **exactly at** the coupling threshold of 13 — clearing those by deleting one
type reference is **rule-dodging, not debt reduction**. Correctly left.

## 🔴🔥🔥🔥 Variant 37 — a STALE BASE makes BASE-ONLY failures look like PR regressions

I reported nldesign #235 as introducing a Newman failure, on evidence that looked airtight: the PR
failed Newman, `development` passed it, and I had specifically checked that development's Newman
**genuinely ran** rather than being skipped. **All true, and the conclusion was still wrong.**

| | |
|---|---|
| #235's only CI run started | **11:23** |
| #238 `fix(newman): fixture src paths` merged to development | **15:21** |
| development's "green Newman" run | sha `d7f723c` — **which IS #238** |

The branch ran **four hours before the fix existed**, and I compared it against a development run
that *was* the fix. Development had been red for the same reason until 15:21.

> **The branch was measured against a future it hadn't been given.**

🔑🔥 **Compare run TIMESTAMPS against base-branch merge times BEFORE comparing job outcomes.** The
decisive check is stronger: **diff the subsystem the failing job actually reads.** Here #235's diff
was `playwright.config.ts`, three specs, `tsconfig.json`, `composer.lock` — **nothing that reaches
Newman** — and its `tests/integration/` was strictly *behind* development's. Empty-in-the-direction-
that-matters plus strictly-behind is the signature of a **stale base**, not a regression.

⚠️ This gets worse the more active the base branch is, and it is invisible in a job-level table:
mine was accurate and the inference from it was not. **Seventh of my own errors this session, and
the subtlest.**

✅ The underlying defect (#238's, verbatim): `src: "tests/integration/fixtures/…"` is relative to the
app root, but the shared workflow `cd`s into `tests/integration` first, so newman resolved
`tests/integration/tests/integration/fixtures/…`. **One unresolvable path produced 14 assertion
failures** across six cases, because each depended on the token set the first upload should have
created.

✅ Positive control worth copying: a **dead-port run** isolated file resolution from the API — 3
`no such file` errors on the broken tree, **0** after the merge, then **10** when `fixtures/` was
hidden on the *fixed* tree, and 0 again on restore. **The instrument was shown to fire before its
silence was trusted.**

✅ nldesign #235 **MERGED** 2026-08-07T08:04:42Z — Newman 94/14 → **108 passed / 0 failed**.

## ✅ RECONCILING A SCOPE COUNT: 35 vs 36 were BOTH right

Gate header said `35 changed file(s)`; local `git diff --name-only origin/development...HEAD | wc -l`
said **36**. The delta was `composer.lock`, and neither number was wrong:

- **CI checks out the MERGE REF**, so `development` is an ancestor and the three-dot merge-base *is*
  the development tip — the diff is tip-vs-merge-tree.
- **Locally the merge-base is OLDER** (the branch never contained a later PR), so the diff reaches
  back past the point where both sides *independently* made the same CVE bump.
- The blob is **identical** at development, at the branch head, and at the merge ref — it differs
  only from the older merge-base.

🔑 **A local `...` diff and CI's scope can legitimately disagree when both sides made the same change
independently.** Compare the BLOB, not the path list, before calling a scope count wrong.

✅ And the right way to prove a gate finding is pre-existing: **run the checker against the BASE tree
with the file forced into scope.** Identical FAILs ⇒ diff-scoping is the only reason base pushes are
silent. (gate-63 on decidesk, filed as #422 rather than widening the PR.)

## ✅ A GATE THAT DOCUMENTS ITS OWN SCOPE COLLAPSE — the best kind of proof

I held shillinq#461 because it added a Hydra Gates red, and the only evidence it was pre-existing
was a **count match** (240 on both sides), which I had recorded as the weaker proof. Reading the
gate's own log settled it by MECHANISM:

```
[gate-53] diff scope is INDETERMINATE for this PR (new/untracked manifest input,
          or a register JSON changed) — every finding blocks.
[gate-53] FAIL — 240 structural violation(s) in the ASSEMBLED manifest
          (base+fragments+menu-layout)
```

🔑🔥 **The gate states that touching a register JSON collapses its diff scope and makes every
pre-existing finding block.** The 240 are violations in the *assembled* manifest — the whole tree —
not the PR's diff. ✅ Merged on that basis (2026-08-08T07:51:35Z), 16 Newman assertions fixed
(35 → 19).

🔑 **Read the gate's own output before reasoning about it from the outside.** A well-written gate
often declares exactly when its verdict stops being about the diff — which is a stronger claim than
any count comparison, and it was there the whole time.

⚠️ The general shape stays true and is worth watching: **a gate whose scope goes INDETERMINATE turns
every pre-existing finding into a merge blocker for one class of change** — here, any PR touching a
register JSON in shillinq. Same family as gate-62/pipelinq and gate-63/portaliq.

## 🔴🔥🔥🔥 THE `development → beta` SYNC PR IS *NOT* THE FULL-TREE INSTRUMENT EITHER

I recorded that the honest full-tree gate measure is the `development → beta` sync PR. **Wrong.**
Those PRs' Hydra Gates jobs are **push runs on `development`**, not PR events, so they re-scope:

```
[hydra-gates] Base ref 'origin/development' resolves to the SAME COMMIT as HEAD.
[hydra-gates] Base ref: 1d814511 (github.event.before (push))
[hydra-gates] SCOPE-FILE-COUNT: 0
[hydra-gates] ALL 59 APPLICABLE GATES GREEN — and all 59 of them ran.
```

**A green over ZERO files.** Measured on procest #18 — the same repo an agent measured at **25
failing gates / 640 findings** by running the checkers directly over the whole tree.

🔑🔥 **No CI job in this fleet reports a full-tree gate verdict.** Push runs scope to ~1 file; PR
runs scope to the diff; the sync PR's own run is a push run scoping to 0. **The only reliable
per-app number comes from running the checkers directly at the repo tip.**

🔑 Note the shape: the line *"ALL 59 APPLICABLE GATES GREEN — and all 59 of them ran"* is **true and
useless simultaneously**. The gate is honest about coverage of its scope; the scope is the lie. Any
per-app agent must measure full-tree itself and must not read this number.

## 2026-08-08 — doriath: 19 → 18 (honest) → 12, and #180 built so it CANNOT go green blind

✅ **#180 implemented, not deferred.** Two tiers: `L10N_PARITY_ENFORCED` (full parity) plus a committed
`parity-ratchet.json` — **36 entries summing to exactly 20,433**. Coverage and debt print every run.

🔑🔥 **It corrected the issue's own recommendation.** `nl,en` does not work: `nl` is 413 short, and
**`en` enforces NOTHING** — it is the source language, absent from the required set. Its first draft
defaulted to `en` and **passed while enforcing zero locales**; its positive control caught that. Then
**#186** closed three more holes where the merged version printed `OK` over nothing — worst,
`L10N_REQUIRED_LOCALES=" "` printed *"OK — every required locale is at full parity"*. All now exit 2.
⚠️ Its gate signals **only 0/1/2** and puts 20,433 on **stdout**, so it never had the count-through-a-
byte defect. **That is how to build a ratchet: the failure mode you are fixing must be unreachable in
the fixer.**

Can-fail across **7 arms**, including the decisive one: the same mutation against the **pre-fix**
`check-l10n.js` exits **0, green** — *that A/B is the dead gate*.

⚠️ It also **caused two regressions and caught them by re-measuring** (an inline dialog: gate-13 5→6;
missing `@spec` anchors: gate-16). **Re-measure after your own fix, not just before.**

## 2026-08-08 — 🔴🔥🔥🔥 "63 OF 63 APPLICABLE GATES RAN" IS OVERSTATED — 436 findings hid behind it

Gates **19, 25 and 63** are *unconditionally* **diff-scoped inside their own helpers**, **below the
runner's base resolution**. With an empty diff they call **`_pass`, never `_skip`** — so
`--require-full-coverage` **cannot see them**. **gate-63 literally prints `PASS` while its own log
says `gate skipped`.**

Run directly against the root commit (openconnector):
- **gate-19: 404 scenarios with no running e2e test**
- **gate-25: 32 public endpoints with no contract test**

✅ **.github#242.**

🔑🔥🔥 **This invalidates the coverage line itself — the one artefact this whole programme leaned on to
prove a run was honest.** `openconnector` reported *"62 of 62 applicable gates ran"* with **zero
structural/wiring skips**, and that sentence was true, complete, and concealing 436 findings. **A
coverage assertion can only see the skips its own subordinates choose to report.**

⚠️ Every full-tree baseline recorded today by every agent is missing these three gates unless the
helper was invoked directly. Broadcast to all 4 remaining agents.

⚠️ **And the exit byte is worse than recorded**: `gate19_exit=255` while stdout said **404**. So the
byte carries **neither the count nor a status** — the earlier "exit N = failing-gate count" reading is
itself unreliable. **Read stdout. Only stdout.**

## 2026-08-08 — ✅ THE RECIPE for the three hidden gates: `--scope-to-diff --base <root>`

`Scope: full repo` **cannot** measure gates 19/25/63 — confirmed independently of openconnector.
Re-measured with `--scope-to-diff --base <root-commit>`:

| gate | "full repo" | actual |
|---|---|---|
| gate-19 | **PASS** | **190** (156 real, 34 FP) |
| gate-29 | **PASS** | 8 (5 real, ≈81 files) |
| gate-17 | **PASS** | `FAIL — 0` — **the checker had CRASHED**, and the crash was reported as a finding |
| gate-58 | 46 | PASS (genuinely fixed) |
| gate-22/53 | FAIL | PASS — tooling, not findings |

⚠️ **`FAIL — 0` is a new shape**: a crashed checker producing a *failing* verdict with an empty finding
list. Neither a pass nor a real failure. ✅ `.github#245`. Also filed **#214** (gate-38), **#225**
(empty-scope greens), **#244** (gate-19's 34 FP).

## 2026-08-08 — 🔴🔥🔥🔥 1,465 FINDINGS HIDDEN BEHIND GREEN LINES IN 3 OF 16 REPOS. Fixed and merged.

Measured, not extrapolated, **in the unscoped mode the fleet's CI actually uses**. gate-19 alone = 1,357.
Five PRs merged to `.github` `main` (#256, #258, #261, #262, #263) and re-tested at merged `main`.

| # | cause | before → after |
|---|---|---|
| **242** | gates **19/25/62/63** diff-scoped *inside* their helpers, below the runner's base resolution, **unconditionally** — the base ref was defaulted even when no scoping was asked for. Verdict was `PASS`, not a skip, so `--require-full-coverage` had nothing to catch | openconnector gate-19 **5 → 412**; gate-25 **PASS → 32** |
| **240** | gate-63's helper `return 0` on its skip path — the log said `gate skipped` on the line *above* `PASS` | now `SKIPPED (structural)` |
| **225** | 12 a11y gates globbed `src/**/*.vue` only; the guard `[ -d src ]` **passed because nldesign's `src/` holds only `manifest.json`** | planted 1 TP per gate: **0 of 12 caught → 12 of 12**; removing the plants surfaced **8 genuine** pre-existing findings |
| **243** | **27 blocks** read a trailing `set -e` as a *restore* — it is an unconditional **enable**; errexit was never on | crashing `python3` ⇒ **37 of 64 gates, 27 never ran → 64 of 64** |
| **245** | the scope list was passed as **ONE argv string**, and a single arg is capped at **128 KiB regardless of `ARG_MAX`=2 MB**. E2BIG → crash → `grep -c` on the error text → **`FAIL — 0`** | openregister's list is **404,828 bytes / 7,224 files**; now travels in a file → real PASS |
| **233** | the 43-FAIL symptom was **already fixed on `main` — by swinging to the OPPOSITE error**: a silent `PASS` over a rule that never ran | now `SKIPPED (wiring)`, names the dependency |
| **183** | `exit 99` when a push's previous tip is unresolvable | **0 gate lines → 64 report** |

**Re-test at merged `main`, unscoped:** nldesign **7 → 11** FAIL (gate-19 +156, gates 40/43/44 +8) ·
openconnector **6 → 8** (gate-19 +407, gate-25 +32) · openregister **22 → 24** (gate-19 +794,
gate-25 +66). **No regressions** — no gate went FAIL→PASS or fell silent; 64+ gate lines in all six
runs; one *false* FAIL removed.

🔑🔥🔥 **The two numbers to remember: CI reported 5 gate-19 findings on openconnector where there are
412.** The gate-19 agent's own root-scoped measurement said 412 all along — **both were right, and the
gap between them WAS the defect.** ⚠️ Correction to my earlier note: it is **four** gates (19/25/**62**/63),
not three.

### Method notes worth more than the fixes
- Every suite carries an **anti-widening control**: a clean fixture must still pass.
- ⚠️ **Two mutants initially SURVIVED and both taught something**: a single-site errexit revert is
  absorbed by the *other 25 sites* (**the honest mutant is the whole pre-fix file**), and a control
  "passed" **without ever reaching the gate it tested**, because its fixture lacked `routes.php`.
- 🔑🔥 **Two of its first planted true positives were WRONG and the gates were right to ignore them —
  it corrected the PLANTS, not the gates.** When a gate ignores your plant, suspect the plant first.

⚠️ **Fourth shared-clone incident**, self-disclosed: it branched off
`fix/gate-38-mount-point-vs-page-root` while that branch held uncommitted work, and **`git add -A`
swept the gate-38 agent's files into its own commit**. Verified byte-identical to #247's head before
discarding, so nothing unique was lost. 🔑 **`git add -A` reaches beyond your own work exactly as
`git checkout --` does.**

## 2026-08-08 — ❌❌ the diff-scoped-inside-helper family is SIX gates, not three or four

I said 19/25/63, then corrected to 19/25/62/63. larpingapp's agent found **gate-16 and gate-29 too**.
Its own baseline: `run-hydra-gates.sh .` reported **4** failures; `--scope-to-diff --base <root>` gave
**8**.

| gate | "full repo" | against root |
|---|---|---|
| 16 spec-coverage | PASS | **4** |
| 19 e2e-coverage | PASS | **78** |
| 25 contract-coverage | PASS | **2** |
| 29 gitignore-then-commit | PASS | **2** |

🔑 **Full set so far: 16, 19, 25, 29, 62, 63.** Each correction came from a different agent measuring
its own repo — **nobody enumerated the family; it accumulated.** Treat any "N of N gates ran" line as
a lower bound until the helper source is read.

## 2026-08-08 — gate-19 is diff-scoped PER FILE: editing a spec pulls PRE-EXISTING scenarios into scope

Proven by an incremental control: sniff change only → **PASS** · + code repoints → **PASS** ·
+ spec edits → **FAIL 23**. Of those 23, **10 were the agent's own new requirements and 13 were
pre-existing** scenarios its edit dragged into scope.

✅ It shipped `@e2e exclude` for **only the 10 it authored** and deliberately left the 13 it did not:
*"annotating someone else's scenarios to clear a gate my own edit put them in front of is suppression,
not coverage."* CI confirmed 23 → 14. 🔑 **The blast radius of a spec edit is not the spec.**

## 2026-08-08 — 🔴🔥🔥🔥 #258 — THE FIX I CELEBRATED — INTRODUCED A REGRESSION. Wrong category.

I reported #258 as surfacing **1,465 hidden findings**, and its substance IS right: at `68254af`
gates 62/63 printed **PASS over an empty scope** — a real false green. **But it categorised the
empty-diff-scope case as `structural`**, and `structural` counts against
`hydra-gates-require-full-coverage`, so the run exits **98** and a PR fails for a gate that had
**nothing to judge**.

🔑🔥 **The runner's own header text draws the line #258 crossed:**
- **`na`** = *"subject matter absent from this repo **or this diff**"* ← the empty-diff-scope case
- **`structural`** = *"the subject matter EXISTS and nothing produced the gate's input"* ← the axe case

**A/B on an unchanged branch, nothing differing but the package:** `68254af` → *61 of 61 applicable
gates ran, no coverage gap*; `846baed` → **exit 98**, gates 19/62/63. Provenance nailed by
`git log -S'_skip 63 "settings-surface" structural'` → `e069225`, merged as `c1f7deb` **14:21:55Z**.

⚠️ **Control inverted the premise: `development` is red too.** Same commit `4bfeab7c8`, zero PR
changes, today's package, its own 2-file push scope → **four** structural skips (19/25/62/63),
`EXIT=98`. **Measured blast radius: 4 runs across 3 repos** (doriath ×2, larpingapp, softwarecatalog)
failing on nothing.

✅ **The agent refused both escapes and was right**: it would not edit `src/manifest.json` in a
controller-plus-tests PR to manufacture the gate's input, and would not set
`require-full-coverage: false`. **Both are worse than the bug.** ✅ .github#268; #191 held red.

### 🔑🔥🔥 THE BIGGER FINDING — the strict-subset merge rule is UNSOUND while the package moves

> *"comparing a live measurement against a 30-second-old build of a different program — unsound today
> for any repo floating at `@main`."*

**Every merge decision made across the fleet after 14:21:55Z compared a PR's fresh run against a
`development` baseline built with an OLDER gate package.** The whole fleet floats `@main` unpinned —
which is correct policy — and **21+ gate PRs landed today**, so the reference set was moving under
every comparison I made.

🔑 The rule assumed the *measuring instrument* was constant while only the *subject* changed. Today
the instrument changed ~21 times. **A baseline is only a baseline if the program that produced it is
the program producing the comparison** — so a gate run should emit the package SHA, and any
before/after must state which package produced each side. Same family as *"a wiring failure inflates
the count and hides findings underneath it"* and *"attribution discipline: isolate your own gates when
30 unrelated merges land the same day."*

## 2026-08-08 — #268 fixed (PR #270): the four outliers reclassified `na`, all coverage-98 runs clear

🔑 **The decisive evidence was INTERNAL CONSISTENCY**: gates **4, 6, 7 and 28 already called the
identical situation `na`** ("0 lib/Controller PHP file(s) in this diff"), and the summary header has
always read *"absent from this repo **or this diff**"*. **The four gates #258 touched were the
outliers, not the standard.** Audited every remaining `structural` site (24, 28×2, 30, 33) — each is a
genuine gap inside a **non-empty** scope. #258's real fix survives, because it lives in the
*rendering*: an unopened scope prints `NOT APPLICABLE`, never `PASS`.

**Both properties proven:** empty diff scope → `NOT APPLICABLE`, **exit 0** · genuine structural gap →
`SKIPPED (structural)`, **exit 98**. **All four coverage-98 runs 98 → 0** (doriath#191, doriath
`development`, larpingapp, softwarecatalog) with the **emitted gate count identical on both sides**
(57→57, 53→53) — *nothing widened away; only the denominator moved.*
✅ **doriath#191 merged** — `Hydra Gates` success, failing set `{phpmd, Quality Report}` a strict
subset of development's `{phpmd, Quality Report, triage}`. ⚠️ And that comparison **is** sound here,
*because phpmd comes from the app's own vendor, not the gates package.*

### ❌ MY mid-task correction was WRONG, and it checked instead of complying
I suggested gate-63 should treat a changed `SettingsController.php` as its subject. **Refuted from
source**: every rule in `check_settings()` reads a manifest or `src/menu-layout.json`; ADR-079 governs
*where a settings surface is declared*, not what an endpoint does; and `lib/Controller/` is not
`lib/Settings/`. **Decisively, `check_store()` records that this exact widening was already tried and
reverted — it *"blocked EVERY manifest-touching PR in that repo, permanently."***
🔑🔥 **Second time today an agent correctly refused a suggestion of mine** (the first: gate-5 bare
absence). Both times my instinct was to widen a gate's scope, and both times widening was the known-bad
move. ✅ It kept the *useful* half: my inverse invariant became **ARM 5 — the only test that kills
mutant M3** (gate-63 always `na`), which ARM 3 misses because a clean manifest returns rc=0 and passes.
🔑 **"There is no global scope the gates agree on; each declares its own inputs."**

### ✅ The package SHA is now emitted — and it proved itself on its own verification run
The runner prints `[hydra-gates] gate package: <sha>` (env → git → `VERSION` → a **loud UNKNOWN, never
silence**). **Its verifying CI run reported `cdfbd7ab` — not its own merge commit — because #269
landed on top mid-verification. That line is the only reason it knew rather than guessed.**

🔴🔥 **And the drift is ASYMMETRIC, favouring merge**: a **more lenient** PR-side package makes real
findings vanish against a stale baseline, **and leaves no artifact to notice it by**. Filed as **#271**
with a recommendation; making the comparison *sound* is a fleet CI policy decision.

⚠️ Environment, confirmed twice today: **`gh` is snap-confined and cannot read `/tmp`** — `--body-file`
there fails. And **gates 22/53 need `ajv`**, so any local run with a manifest in scope exits 2 for
reasons unrelated to the code under test; that briefly looked like a widening regression.

## 🔴🔥🔥🔥 A GREEN `Hydra Gates` on `development` does NOT mean the tree is clean

Measured on shillinq 2026-08-10, and it recontextualises every fleet health
table I produced that day. `development`'s push run on `aa8ff276` printed:

```
[gate-53] effective-manifest-crossref: PASS
   261 PRE-EXISTING finding(s) on manifest entries this PR did not touch
   (ADR-020, not blocking)
```

**A push whose diff scope is DETERMINATE marks untouched findings non-blocking
and PASSES.** So Hydra Gates was green on a branch carrying **152 real crossref
findings**. 🔑🔥 **The green means "the last commit didn't touch a register
JSON" — not "there is nothing wrong."**

⚠️ **Corollary that bit a merge plan:** `manifest_diff_scope.py:194-197` prints
`ALL` for ANY changed file matching `lib/**register**.json`, which makes every
finding block. Measured per branch:

| branch | register JSONs touched | scope |
|---|---:|---|
| fix/gates-manifest | 0 (1 menu-layout) | ALLMENU |
| fix/gates-notification-and-titles | 20 | **ALL** |
| fix/gates-registers | 22 | **ALL** |
| fix/verplichting-duplicate-declaration | 2 | **ALL** |

So a PR of 74 *proven* fixes could not merge: touching 20 register JSONs
unscopes gate-53, gate-51 **and** gate-54 at once, and merging would have turned
`development`'s own Hydra Gates red. **Check the SCOPER, not just the gate.**

🔑 Practical rule: the honest per-repo number is the **`workflow_dispatch`
full-scope** run. A push-scope green is compatible with hundreds of findings.
Never quote a push run as evidence a repo is clean.

## 🔑🔥🔥 CORRECTION TO MY OWN RULE: full scope is not a SUPERSET of diff scope

I have been telling every agent *"only the `workflow_dispatch` full-scope run is
honest."* That is right about **masking**, but incomplete: **gates 29, 47, 48 and
61 are structurally UNMEASURABLE in a full-scope run — they need a diff**, and
report `NOT APPLICABLE` on dispatch. They ran and passed on the
`development → beta` PR for the same SHA.

🔑🔥 **Two honest measures exist and neither dominates**: the full-scope dispatch
(no masking, but 4-5 gates cannot run) and the big sync PR (all 63-64 gates run,
but diff-scoped). **Quote both, or say which one you used.**
⚠️ gate-61 prints a diff-scoped reason ("the diff against 'origin/development'
put every post-event registration out of scope") **even on a dispatch run where
no diff exists** — misleading text, but the gate is not dead.

## 🔑🔥 Diff-scoping turns a PARTIAL disposition into a blocker
Editing a spec pulls **all** its scenarios into gate-19's scope. An agent closed
one scenario and deliberately left its sibling open (it deserves a real test).
Exits: write it, exclude it, or **stop touching the file**. Excluding was the
dodge this programme exists to prevent, so it **reverted the file and took its own
count DOWN 23 → 22**, then reproduced CI's condition locally with
`--scope-to-diff` before pushing.
🔑 **You cannot half-finish a spec file under a diff-scoped gate.**

## 🔴🔥🔥 `HYDRA_GATE_BASE_REF` makes gate-19/26 SELF-DESCOPE while printing "Scope: full repo"

Locally HEAD == `origin/development`, so their internal diff is empty, both
report **NOT APPLICABLE**, and the run exits **0 with "ALL GATES GREEN"**.
🔑🔥 **The tell was the accounting line, not the verdict: 54 applicable locally
vs 57 in CI.** `env -u HYDRA_GATE_BASE_REF` immediately gave 99/12 and exit 2.
🔑 **Diff the APPLICABLE-GATE COUNT against CI before believing any local green.**

## ⚠️🔥 NOT APPLICABLE is not a PASS — gate-26 over an EMPTY scope
zaakafhandelapp, like-for-like full-repo: `FAIL — 24` → **`NOT APPLICABLE — this
app has no page component at all`**. The 24 orphaned components were correctly
deleted (32 files, transitively) — but the app's live screens are manifest
declarations rendered by **library** components, so gate-26 has nothing left to
inspect. **The visual-regression gap is real and open** (`tests/e2e/visual/`
covers only 2 pages). The agent appended the correction to its own **merged** PR
rather than let "24 → 0" stand.
🔑 *"Comparing the two modes without noticing would have turned 'I deleted the
code the gate was measuring' into 'I fixed it'."*

## 🔴🔥🔥🔥 "NON-COVERAGE ZERO at full scope" DOES NOT MEAN CLEAN — the diff-only gates are invisible

pipelinq, same commit `c4022ee9`: the **push** run **succeeded**, while the
standing **`development → beta` PR** run **FAILED** — and has failed continuously
since at least 08-09 (checked, not assumed: pre-existing debt, not a regression).

What only the wide diff surfaces:
```
gate-16 spec-coverage            185 changed methods missing @spec
gate-61 listener-work-placement    4
gate-6 / gate-25 / gate-57     1 / 2 / 3
```
🔑🔥 The same agent's **full-scope** run recorded **gate-16 PASS** and **gate-61
NOT APPLICABLE** — the latter explicitly because *"the diff against
`origin/development` put every post-event registration out of scope"*. **A
full-tree run has no diff, so the diff-only gates report NOT APPLICABLE, which
reads like a pass and is not.**

🔑🔥🔥 **THIS QUALIFIES EVERY "non-coverage = 0" FIGURE IN THIS PROGRAMME,
INCLUDING THE ONES I REPORTED.** The honest form is: *"green at push scope and on
the gates measured; the `development → beta` gate may still be red with debt no
full-scope run can see."*
✅ **Three honest measures, none dominant**: push scope (masks untouched
findings) · `workflow_dispatch` full scope (no masking, but 4-5 gates cannot run)
· the **`development → beta` PR** (all gates run, widest diff). **Only the third
exercises gate-16/61 properly — and it is the one nobody was reading.**
⚠️ Only **portaliq's** claim survives unqualified, and only because it was
verified by `workflow_dispatch` at 58/58 *and* on push after merge.

## Moved from MEMORY.md 2026-09-08 (index over budget)

Both are gate MECHANICS rather than a class of mistake, so they live here.

- 🔴🔥**A DELTA GATE WITH THE WRONG BASE INSPECTS NOTHING AND CALLS IT A PASS** (16,29,47,48,61) → [delta-gates-need-base](reference_the-five-delta-gates-report-not-applicable-without-a-base.md). 🔑read the COUNT INSPECTED first.
- 🔴🔥**A CHECK NOT IN `frontend-checks:` RUNS NOWHERE**: a budget 33% over, red for months, all gates green → [check-not-wired](reference_a-check-not-listed-in-frontend-checks-runs-nowhere.md).

🔴🔥**GATES 52, 68 AND 69 ARE REGISTERED AND NEVER RUN**: their base is passed only under `--scope-to-diff`, which no workflow sets, so ADR-100's custom-page ratchet has printed a bare PASS while counting nothing since 2026-08-21 → [[three-ratchets-are-registered-and-never-run-because-their-base-is-scope-gated]]. 🔑a ratchet with no base must NAME the half that did not run.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (10)

- [[a-coverage-guard-on-a-branch-behind-development-counts-the-drift]]: The new-statement coverage guard in the PHPUnit pgsql cell measures against the merge base, so a branch behind development is charged for development's own new code; merge development first
- [[a-diff-scoped-gate-passes-by-not-looking]]: gate-55 detail-page-discipline went PASS→FAIL(70) on a refactor because it is diff-scoped — the PASS meant 'no page in scope', and the 70 findings were false positives against the wrong icon registry
- [[a-sig-floor-goes-stale-when-the-scope-changes-after-it]]: A gate-123 SIG floor (.github/sig-floor.json) measured before a sigrid.yaml scope change can go red on development with no code at fault; rewrite the floor after any scope PR
- [[every-coverage-number-is-a-floor]]: 2026-08-11 — gate-16 PASSed over an empty scope, exclusion inheritance hid 3.8x the debt, and exclude_reason stores a sentinel; every coverage figure quoted before this was understated
- [[learniq-l10n-parity-ratchet-fails-on-improvement-too]]: learniq's l10n parity ratchet (#1329, baseline l10n/.l10n-parity-baseline.json) fails on any new nl gap or lost translation and also on an improvement until the baseline is rewritten
- [[openregister-has-two-architecture-checks-the-modularity-ratchet-misses-component-edges]]: openregister's modularity ratchet allows Files -> Core, but ComponentDependencyRulesTest forbids any cross-component edge outside lib/Kernel/Contracts; a merge that runs only the first turns main red
- [[parity-not-green-is-the-merge-gate]]: When the base branch is itself red, the merge question is whether a PR makes it worse — not whether the PR is green
- [[push-to-development-diffs-gates-against-origin-beta]]: A diff-scoped gate judged against origin/beta evaluates the whole dev→beta delta, not your change — but WHICH event does that has changed, so correlate the run's event before believing either.
- [[the-five-delta-gates-report-not-applicable-without-a-base]]: Gates 16, 29, 47, 48 and 61 need `--base`; run locally without one they report NOT APPLICABLE, so a local \"all gates green\" can be five gates short of CI's.
- [[three-ratchets-are-registered-and-never-run-because-their-base-is-scope-gated]]: hydra gates 52, 68 and 69 pass their delta base to the checker only under --scope-to-diff, which no workflow ever sets, so ADR-100's custom-page ratchet has printed PASS while counting nothing since 2026-08-21

<!-- MEMBERS:END -->
