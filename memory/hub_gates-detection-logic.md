---
name: hub_gates-detection-logic
description: "A gate's own matcher or helper is wrong: regexes that match nothing, FP/FN modes, planted-true-positive audits, helper exit codes, waivers and exclusions"
metadata:
  type: reference
  node_type: hub
  hub: dead-gates
  visibility: public
---
# Gates: detection logic

**Belongs here:** a gate that runs, has the right scope, and is still wrong about its subject: regexes and greps that match nothing or the wrong thing, false-positive and false-negative modes, per-gate planted-TP audits and fixes (gate-1 to gate-69), helper exit codes, manifest and licence validators, waivers / `exclude` reasons as testable claims.

**Not here:** a gate that never ran → [[hub_gates-workflow-wiring]] · an empty or wrong scope → [[hub_gates-scope-and-baselines]] · test suites and e2e that pass vacuously → [[hub_gates-tests-e2e-and-coverage]] · CI output reading → [[hub_ci-lies]]

Part of [[dead-gates]].

## Contents

- 🔑🔥🔥🔥 2026-08-09 — "ALL 64 GATES PROVEN" IS WEAKER THAN IT SOUNDS
- ⚠️🔥🔥🔥 2026-08-09 — A GATE WHOSE PRESCRIBED FIX DOES NOT EXIST (.github#310)
- 🏁 2026-08-09 — ALL 64 GATES PROVEN by planted true positives (.github#277, #278)
- 🔴🔥🔥🔥 Variant 13 (2026-08-04) — a MISSING HELPER made a SECURITY gate report PASS
- ⚠️ Green legs that certify an EMPTY document
- 🔴🔥🔥🔥 gate-7 is ANTI-CORRELATED with the property it checks
- ⚠️🔥🔥 A gate whose ADVICE introduces the vulnerability
- 🔑 Two more gate FP modes, and one real find
- 🔴🔥🔥 Variant 23 — an UNPARSEABLE ruleset exits 1 and prints NOTHING
- 🔴🔥🔥🔥 Variant 26 — ANSI COLOUR CODES make a log grep UNABLE TO MATCH
- 🔑 Licence-header traps found by doing the work
- 🔑🔥 Rewriting a guard's own DETECTION PATTERN disables it while looking like a fix
- ⚠️🔥 A SPEC TASK can be a live re-drift source
- 🔴🔥🔥 A NUL byte defeated the licence gate AND the agent's own verification grep
- ✅ A NEW GATE PREDICTED A DEFECT AND THEN CAUGHT IT IN PRODUCTION
- 🔴🔥 A VALIDATOR WIDENED TO MATCH THE MANIFEST RATHER THAN THE RENDERER
- 🔴 gate-48 matches a REMOVED COMMENT — third gate with this bug shape
- ✅ gate-64 green fleet-wide — and the green was CONTROLLED, not accepted
- 🔴🔥 gate-57: 29 findings, all traced — 19 dead · 9 zero-caller-but-REDUNDANT · 1 false positive
- 🔴🔥🔥 THE VALIDATOR WAS CHECKING AGAINST THE WRONG SCHEMA VERSION
- ✅ CLOSED AT SOURCE — the stale manifest validator in the scaffold every new app copies
- 2026-08-08 — gate-43 is PER-TABLE, AT-LEAST-ONE: one `scope=` turns a whole table green
- 2026-08-08 — a WIRING failure can MASK a real finding, and fake a fix in the before/after
- 2026-08-08 — gate-19's `_TEST_DECL_RE` could not match `test.describe.skip(` AT ALL
- 2026-08-08 — 🔴🔥🔥🔥 gate-30 reported PASS having MATCHED NOTHING (regex is lowercase-only)
- 2026-08-08 — 54 of 64 gate-5/gate-14 findings were ONE MISSING `-r`
- 2026-08-08 — a WIRING failure INFLATES the gate count *and* HIDES findings beneath it
- 2026-08-08 — gate-64 CANNOT SEE `Foo::class` — the DETECTION-side twin of .github#184
- 2026-08-08 — gate-50 is a FALSE POSITIVE and a FALSE NEGATIVE IN THE SAME FILE
- 2026-08-08 — 🔑🔥 gate-46 is a TREADMILL: the repo's OWN sniff GENERATES its findings
- 2026-08-08 — gate-3 is closable by a DEAD LINE; gate-38 still scopes admin surfaces
- 2026-08-08 — gate-63 prints PASS while its own log says "gate skipped"
- 2026-08-08 — 🔴🔥🔥 THE GATE RUNNER'S EXIT CODE IS A COUNT, NOT A STATUS
- 2026-08-08 — gate-14's REAL mechanism, and two more both-ways gates
- 2026-08-08 — 🔴🔥🔥🔥 variant 41: a `.gitignore` SUBSTRING GLOB HIDES SOURCE FILES FROM THE GATES
- 2026-08-08 — gate-38 flags a MOUNT POINT, not a root — 8 templates across 6 apps
- 2026-08-08 — 🔴🔥🔥🔥 ALL 13 a11y GATES SAID PASS BECAUSE THEY READ A DIRECTORY THAT DOESN'T EXIST
- 2026-08-08 — ✅ gate-19 FIXED, MERGED to main (#249), and re-tested from the merged tip
- 2026-08-08 — gate-46 fixed: 784 → 602, and the TREADMILL had THREE causes
- 2026-08-08 — a PLANTED true positive that the gate still passed, in both directions
- 2026-08-08 — the a11y family FIXED (PRs #247, #251, #259 merged) — and a verdict backed by mutants
- 2026-08-08 — route/registration gates fixed (#264): openregister's route pair 64 → 10
- 2026-08-08 — the `.gitignore` glob landmine, CONFIRMED LIVE and worse than I filed it
- 2026-08-08 — the LAST gate family fixed (PR #269): nine prose-matching gates, all merged
- 2026-08-08 — gates 34–44 PROVEN by planted TP in BOTH a `.vue` and a PHP-template app (PR #272)
- 2026-08-08/09 — gates 23–33 proven and repaired (PR #276), and THREE sharp findings
- 2026-08-09 — the WARN→BLOCK cliff: 11 of 18 repos would have hard-failed, and MOST of the evidence was false
- 2026-08-09 — gates 1–11 audited (PR #275): FOUR gates could not catch their own defect
- 2026-08-09 — gates 45–55 audited (PRs #280, #282). THREE could not fire on their own defect
- 2026-08-09 — gates 12–22 audited (PR #277). 🔴 gate-20 HAD NEVER FIRED IN ANY REPO, EVER.
- ✅ gate-47: a pathspec applied BEFORE rename detection made a `git mv` a security change
- ⚠️ CONTRADICTION TO RESOLVE: does archiving a change break gate-46?
- 🔥🔥🔥 gate-4 composer-audit had NEVER audited ANYTHING — `.gitignore` hid the lock
- 🔑🔥 gate-57's verb list makes the WRITER invisible while flagging the ERASER
- 🔴🔥🔥🔥 gate-57's caller index is NAME-BASED — it errs in BOTH directions
- 🏁🔥🔥 portaliq: FIRST app to ALL 58 APPLICABLE GATES GREEN (and all 58 RAN)
- 🔴🔥🔥🔥 gate-19 COUNTS A FILE-LEVEL `@e2e` TAG AS COVERAGE WITHOUT CHECKING ANY TEST
- 🔴🔥🔥 gate-49 is satisfied by a `@throws` DOCBLOCK ALONE
- ⚠️ gate-63 / ADR-079 D1 now blocks TWO apps
- 🔑🔥 gate-33's fleet-wide "core violations" excuse is NOW TESTABLE — docudesk proved it
- 🔴🔥🔥🔥 gate-63 D1 IS SATISFIABLE BY A RENAME — and the gate cannot tell
- ✅ "Anchor existing truth" paid off — a COVERED screen counted as uncovered
- ⚠️ CORRECTION to my "0 of 11 emergency-access waivers survive"
- ✅ gate-33 PASSES in CI — and CI is AUTHORITATIVE for it
- 🔑🔥🔥 A waiver whose own REASON names the correct fix is an ADMISSION
- 🔴🔥🔥🔥 gate-19 records `@e2e foo::bar exclude <reason>` as POSITIVE COVERAGE (.github#345)
- 🏁🔥🔥🔥 WHY COVERAGE GATES EARN THEIR KEEP: 3 screens were DEAD CODE, not undocumented
- 🔴🔥🔥 A DANGLING `@e2e` ANCHOR IS SILENT — gate-19 never reports the tag, only the scenario
- 🔥🔥 `xml-response` — a waiver false TWICE over
- ⚠️🔥🔥 DO NOT EXTRAPOLATE ONE APP'S WAIVER-FALSITY RATE ONTO ANOTHER
- ⚠️🔴 CORRECTION to "3 screens were dead code" — the SCREENS WORK; the FILES are dead
- 🔴🔥🔥🔥 gate-26 IS SATISFIED BY A COMMENT — a token match standing in for a test
- Moved from MEMORY.md 2026-09-11 (router over budget)
- gate-16 cannot see a `@spec` above a MULTI-LINE PHP attribute (2026-09-20, pipelinq)
- gate-46: its helper ALWAYS returns 0, and the VENDORED copy cannot see `@e2e` (2026-09-20)
- Archiving a change breaks its tags, and gate-46 is NOT the gate that catches it (2026-09-20)

## 🔑🔥🔥🔥 2026-08-09 — "ALL 64 GATES PROVEN" IS WEAKER THAN IT SOUNDS

**A planted true positive proves a gate CAN fire. It does not prove the gate
sees the shapes that actually occur in the wild.** Found *after* the 64/64
milestone, by apps rather than by the gate programme:

- **gate-13** — its regex requires a delimiter after the tag name, so it misses
  **every multi-line-opened dialog**: **0 of 9 real violations seen** in
  pipelinq (✅ `.github#321`). It passes its plant.
- **gate-45** — the a11y family scans **markup only**, so it **has never read a
  stylesheet**; openregister's `css/main.css` had **7 motion declarations and 0
  guards** while gate-45 said PASS (✅ `.github#287`).
- **gate-19** — cannot see `testIgnore` (✅ `#308`); **gate-60** can never run in
  CI at all (✅ `#295`, `#314`).

🔴🔥🔥🔥 **gate-46 PASSes over `@spec` targets that DO NOT EXIST** — the gate
whose name is *spec-anchor-existence*. `tasks.md` targets are never
existence-checked. Measured in three repos and it gets worse each time:
**353 on doriath (✅ `.github#322`) · 38 of 81 on decidesk · 1038 of 1175 on
pipelinq (✅ `pipelinq#760`)** — 1037 of pipelinq's point into ephemeral
`openspec/changes/` dirs that get **archived under date-prefixed names**, so the
target moves and nothing notices. **A green gate-46 is not traceability
evidence anywhere in this fleet.**

⚠️🔥 **`NODE_PATH` can be doing nothing while the ajv proof still "passes".**
pipelinq's worktree `node_modules` is a **SYMLINK to the main checkout**, so
`require.resolve('ajv')` resolved upward into the ambient checkout and
`NODE_PATH` was never load-bearing. 🔑 Printing the absolute path is necessary
but **not sufficient** — check whether `node_modules` is a symlink, and compare
the resolved path against the one you intended.

⚠️ **`git merge-tree --write-tree` exits 128 "unknown rev" on git 2.25.1** —
that is a **wiring failure, not "0 conflicts"**. A real trial merge showed
**563**. Same family as a crashed linter reading as clean.

🔴🔥 **gate-19's "covered" count is mostly WAIVERS, not tests** — measured:
procest **456 of 461** tags are `@e2e exclude`; shillinq **276 of 286** (only 1
named a test path, **and that file did not exist**); decidesk **168 of 186**,
with **none of the 18 real tags naming a test file**. A "covered" scenario
usually means *someone excluded it*, not *a test exercises it*.

🔑 **So design plants from the shapes the repo actually contains, not from the
minimal case.** A minimal plant and a real defect can differ in exactly the
feature the regex depends on.

⚠️ **And the fleet averages I broadcast were actively misleading**: gate-9 is
"36/39 FP fleet-wide" — **pipelinq measured 0 of 7 FPs**, the exact inverse.
gate-40 is "58% FP" — **40% on pipelinq, ~13% on openregister.** **An average
predicts nothing for a specific repo; make each agent measure.**

⚠️🔥🔥 **ONE GATE-PACKAGE VERSION REPORTED OUTLIER COUNTS — so any before/after
comparison SPANNING it is invalid.** On the same full-repo scope, package
**`48c88ba`** gave pipelinq **gate-19 = 1161** and **gate-57 = 17**, while the
packages on *either side* — `4eb12dc` before and `5907a4d` after — both gave
**369** and **4**. 🔑 **`48c88ba` was the baseline many agents were told to use
on 2026-08-09**, so fleet before/after deltas measured across it need
re-confirming at a single package. **Measure both ends at the SAME package**, and
treat a count that disagrees with its neighbours on both sides as the suspect.

⚠️🔥 **`gate-16`'s full-repo PASS is NOT evidence** — it is diff-scoped inside
its own helper, so with `base == HEAD` it calls `_pass` over an empty diff (the
#242 pattern). Against the root commit pipelinq measured **1467**. **gate-52 and
gate-61 hide the same way** (gate-61 at least `_skip`s honestly). ⚠️ And
gate-52's root-diff finding is an **artifact** (`base=0 head=28` because the root
tree is empty), not debt.

🔴🔥🔥🔥 **INVOKING A GATE HELPER DIRECTLY AND READING ITS EXIT CODE IS
MEANINGLESS — TWO WAYS.** Measured on gate-55 (2026-08-10):
1. **The helper exits 0 EVEN WITH FINDINGS.** It writes them to the log and
   returns 0; **the RUNNER decides FAIL by counting log lines.** So
   *"gate-55 exits 0"* is **not** evidence of a pass — `EXIT=0` is the expected
   code either way.
2. **`--app-dir` is not its interface.** Passing it yields **exit 0, zero
   output, zero stderr — a perfect silent false green over 28 real findings.**
   The real interface is `<logfile> <files…>`.
🔑 **Invoke a helper exactly the way the runner invokes it, and read the LOG,
never the exit code.**

⚠️ And two gates can BOTH be right about **different registries**: gate-60 reads
the app's own `src/icons.js` (decidesk: 101 imports → **PASS**); gate-55 rule 8
reads nc-vue's `CnWidgetGrid/widgetIcons.js` (**55 keys** → **FAIL 28**).
*"101 icons all resolve"* is the gate-60 result and says nothing about gate-55.
⚠️ Its message is also wrong about the symptom: `getIconComponent()` returns
`DASHBOARD_ICONS[name] || DASHBOARD_ICONS[DEFAULT_ICON]`, so an unknown icon
renders **ViewDashboard, not `?`** — the intent is lost **invisibly**.

⚠️🔥🔥 **A SYMLINKED `node_modules` CONTAMINATES A CLEAN WORKTREE.** openbuild
measured gates from a proper worktree at `origin/development` — but **symlinked
`node_modules` from the shared checkout**, so vitest, eslint and gate-60 all ran
against the wrong dependency tree. Re-measured on a real `npm ci`, the numbers
happened to reproduce (140 files / 1375 tests, gate-60 PASS) — and its own
verdict is the right one: ***"luck rather than vindication: the method was
unsound and I had no basis for asserting 1375 when I did."*** 🔑 **A result that
agrees does not validate the method that produced it.**
⚠️ It also salvaged the findings correctly by asking what corroborated them
**independently of the contaminated path**: the CI seed log listing
`applicationVersion`, and the CI failure count moving 48→45 on the slug fix
alone. *That* is what makes them safe, not the local probe.

🔴 **A version can sit on disk that does NOT EXIST in the registry.** The shared
openbuild checkout has `@conduction/nextcloud-vue@3.0.0-vue3.2` **installed**,
while `npm view` returns **E404** — so it arrived by something other than a
normal install (link/copy/local build). That is how a phantom pin propagates and
survives.

🔴🔥🔥🔥 **THE SHARED `apps-extra/nextcloud-vue` CHECKOUT IS PARKED ON A WIP
BRANCH AT THE VUE 2 LINE** — `wip/cnindexpage-export-action`, version
**`1.0.0-beta.184`** — while the apps install the **Vue 3** line
(`2.2.0-vue3.x`). **Different major lines.** A renderer trace taken from it
proves nothing about what any app runs. shillinq's sub-agent did exactly that;
re-verified off disk against the **shipped dist**, its two bugs happened to
survive — *"my first pass would have shipped on a Vue-2 WIP branch's
evidence."* 🔑 **Read nc-vue behaviour from the INSTALLED package in
`node_modules`, never from the shared checkout.**

⚠️🔥🔥 **EVERY SHARED `apps-extra/<app>` CHECKOUT IS STALE — 27 to 69 commits
behind, and TWO are on feature branches** (larpingapp `chore/eupl-badge-*`,
openbuild `chore/ncvue-3.0.0-vue3.2`). A "bad unpublished nc-vue pin" was
reported against scholiq **and decidesk**; **neither reproduces** — scholiq's
`development` was already repinned to `2.2.0-vue3.3` (commit `9233959`), and
decidesk declares and installs `2.2.0-vue3.3` with a `vue ^3.5.0` peer, no
`1.0.0-beta.*` anywhere. **Both readings came from stale trees.** 🔑 Never
measure an app from the shared checkout; and **do not fast-forward it while
parallel agents are running.**

⚠️🔥 **A LOCAL TOOL THAT CRASHES READS AS "CLEAN".** pipelinq's local PHP is
**8.2** and phpcs **dies on the composer platform check** — producing no
findings, which is indistinguishable from zero findings. It ran phpcs in the
**PHP 8.4 container** instead. 🔑 Confirm a linter actually inspected files
before believing its silence.

⚠️🔥 **A STALE BRANCH MANUFACTURES PHANTOM gate-16 FINDINGS.** A PR showed **13
"missing `@spec`" methods in `.vue` files it never touched**, purely because it
predated the tags two other PRs had added. **Merging `development` in cleared
all 13.** Before investigating a spec-coverage finding, check the branch is
current.

🔑🔥 **"The number didn't move" is not evidence a test covers something.**
pipelinq wrote that gate-19 holding at 369 proved its new scenario was covered —
but that spec carries a **pre-existing FILE-LEVEL `@e2e exclude`**, so its
scenarios were never in the 369 at all. *The test was real; the gate number was
not the evidence.* Corrected on the PR where it was read.

🔑🔥🔥 **THE MIRROR IMAGE: A RULE THAT CAN NEVER FIRE IS ALSO A DEAD CHECK.**
openbuild correctly tightened its merge gate to require a **completed** baseline
— and then **every merge restarted `development`'s 35-minute run, so the window
never opened: #167 was skipped ~20 times in a row.** Fixed by baselining against
the **last completed** development run rather than an in-flight one. ⚠️ After
tightening any check, verify it can still **pass** on a good input — the same
way you verify it can fail on a bad one. Over-tightening hides as diligence.

🔴🔥🔥 **THE MERGE BASELINE CAN BE POISONED BY ANOTHER WORKFLOW'S RUN.**
`/commits/<sha>/check-runs` returns check-runs from **every workflow run on that
SHA**. `development`'s SHA also carries the **"Release: merge development into
beta"** run, which diffs against **beta** and so fails `Hydra Gates`. Folding
that in made `development` *look* like it already fails Hydra Gates — and a PR
that **genuinely failed it read as READY**. 🔑 **Take the baseline from
`development`'s PUSH run only.** pipelinq's monitor had already printed READY;
the corrected check blocked it, and the PR did carry two real findings it had
introduced.

⚠️ **The strict-subset merge rule by job NAME is insufficient**: pipelinq merged
on matching names without reading *why*, and a real gate-16 finding landed on
`development`. **Compare failure CAUSES**, require a **completed** baseline and
a **minimum check count** — `Hydra Gates`/`Quality Report` are not created until
after E2E, so early on "nothing pending" means *the checks do not exist yet*.

✅ **The no-scripting-on-shipped-files rule earned itself again**: a scripted
edit normalised **CRLF→LF** and turned a 60-line change into a **1082-line
diff**. Reverted and redone with Edit.

## ⚠️🔥🔥🔥 2026-08-09 — A GATE WHOSE PRESCRIBED FIX DOES NOT EXIST (.github#310)

**gate-40 demands `input-id` on nc-vue fields. `inputId` IS NOT A PROP** on
`NcTextField` or `NcInputField` — absent from the published typings, and
`grep -ril inputid` across both component dirs returns nothing. So
**`:input-id="x"` falls through `$attrs` as a literal, INERT HTML attribute**:
the docblock's own example is not implementable on that family.

Root cause is an asymmetry *inside* the checker: its **native** branch already
accepts a plain `id` matching a `<label for>`; its **Nc\*** branch accepts only
`input-id`. Meanwhile `NcInputField` renders **`id: __props.id` directly onto
its `<input>`** (nc-vue 9.9.0), so `<label for="x">` + `<NcTextField id="x">` is
a real, working association the gate cannot see — **11 false positives in
openregister alone**, and it fires in every nc-vue repo.

🔑🔥 **The only two changes the gate accepts are an inert attribute or an
`aria-label` that overrides the visible label** — the exact WCAG 2.5.3
regression the gate was rewritten to prevent. **When a gate's only available
remediations are a no-op and a regression, the gate is the defect.**

**SECOND INSTANCE, different gate**: larpingapp's gate-54 finding on
`character.ownerRef` — **the prescribed `$ref` BREAKS the character create
dialog**, measured twice. Left red rather than shipped. 🔑 So "the gate's own
remedy is wrong" is now a *class*, not a one-off: **before applying any gate's
prescribed fix, check the remedy actually works in the running app.**

⚠️ Related correction: the hidden file inputs use **`style="display: none"`**,
NOT `.github#273`'s `aria-hidden`/`tabindex` spelling — **an exemption keyed to
that spelling misses all of them.** Key on *"not in the accessibility tree"*,
never on one spelling of it.

⚠️ **`.github#296` — a COMMENT naming `Routes::standard()` injected ten phantom
AppHost routes into gate-14** (rewording only the comment: `FAIL 4` → `PASS`;
doriath, a real adopter, unchanged as control). Affects larpingapp + scholiq.
🔴 **Same class, but a LIVE SECURITY HOLE**: `* @NoCSRFRequired removed to
close…` sat at **docblock-tag position**, and NC's reflector regex
`^\h+\*\h+@([A-Z]\w+)(.*)$` **reads that sentence AS the annotation** — so the
comment announcing the protection's removal is what **RE-ENABLED** it, on two
admin POSTs. 🔑 **grep controllers for any `@Word` at docblock-tag position
inside explanatory prose.**

⚠️ **gate-58 can be satisfied by a NO-OP**: 11 of openbuild's findings were bare
`waitForLoadState`, and swapping to `domcontentloaded` clears the regex while
changing nothing. ⚠️ **gate-29 FP (`.github#293`)**: patterns starting with `!`
make `git check-ignore -v` print NOTHING; deleting them would have ignored two
real test files.

🔑 **A can-fail proof that does NOT fire is information, not failure.** Deleting
one test method left gate-25 at PASS — because the gate is satisfied **per
ENDPOINT, not per test method**. Removing the endpoint's *last* exercising call
made it fail and name exactly that endpoint. **On per-item gates, deleting "a"
test proves nothing.**

## 🏁 2026-08-09 — ALL 64 GATES PROVEN by planted true positives (.github#277, #278)

**Only the planted-TP method ever exposed a blind gate.** Verdict-reading never did.

⚠️🔥🔥🔥 **gate-20 had NEVER fired in any repo in its entire existence.** Its
grep pattern began with `->`, which grep parses as **options** (exit 2), and
`2>/dev/null || true` on the same line destroyed **both the message and the
status**. Every gate-20 green in fleet history was a green over nothing. Fixing
the grep alone would have produced 19 FPs; the receiver had to become part of
the pattern, leaving **one real finding fleet-wide** — shillinq's
`BookingNotificationController` calls `ObjectService::findObject()`, **a method
that does not exist, inside its non-admin authorisation guard.**

⚠️🔥🔥 **Band 56–64: six gates (56–61) printed `PASS` over UNOPENED SCOPES.**
- **gate-59 was wrong in BOTH directions at once** and could never run a
  full-tree audit (`CHANGED_FILES` is empty unless `--scope-to-diff`): a
  `// TODO: setValueString(…)` **closed** the finding, double-quoted keys were
  invisible, and read `'k'` / write `"k"` was a false positive.
- **gates 56 and 57 reported `PASS` over a CRASHED INTERPRETER** — gate-57 had
  reported **20 real findings on the same tree one run earlier**. Identical to
  gate-46 passing over 277 it had just reported. 🔑 **prove the interpreter
  lived: a 0-byte `.err`.**
- **gate-56 called `enum`/`interface`/`trait`/`final readonly class` absent.**
- **gate-64 saw 1 of 4 class spellings** and flagged the *lazy* closure form its
  own header exempts.
- **gate-63's bug was WORDING, not scope**: `na` claimed "no settings placement
  to judge". ⚠️ **Do NOT widen it to read the controller — that was tried and
  reverted; it blocked every manifest-touching PR permanently.**

🔑🔥 **A suite can fail because the WORLD changed, not the code.**
`test_gate_45_to_55_acceptance.sh` fails 4 gate-53 assertions **identically on
pristine main** — it still expects *blocking* for pre-existing orphans that
#250/#260/#280 deliberately made **ADVISORY**. This is also the likely
explanation for the reported "gate-53 blindness" on larpingapp#286: a
**pre-existing** orphan warns rather than blocks by design. **Separate
absent-finding from advisory-finding before filing a defect** — re-plant as a
NEW orphan to tell them apart.

⚠️ **`test_gate_route_registration.sh` HARDCODED its runner**, ignoring
`HYDRA_GATES_RUNNER_UNDER_TEST` — a mutation check that **could not fail**, and
its first all-green result had to be discarded.

⚠️ **Findings no gate will ever report**: non-AppHost `OCA\OpenRegister\*`
probes at `register()` time — **larpingapp 3** (two carry its
server-authoritative skill-requirement/XP-budget enforcement on character
writes, **which therefore never registers**), **hermiq 3**, **nldesign 1**.
Shipped as a runner NOTE because gate-64 isn't diff-scoped and failing it would
block every PR in three repos over untouched code.


The recurring fleet failure. SIX independent causes, one shared signature:
**nothing is red, and nothing is running.** Grouped here because on encountering
any CI oddity the first question is always the same — *did the gate run at all?*

🔑🔥 **The universal check: count the JOBS, not the conclusions.**
`gh api repos/<org>/<repo>/actions/runs/<id>/jobs --jq '.total_count'`
Compare that count across the suspect commit. Healthy hermiq = **29**.

---

## 🔴🔥🔥🔥 Variant 13 (2026-08-04) — a MISSING HELPER made a SECURITY gate report PASS

**The worst instance found so far, because it was measured on real code rather than reasoned
about.** In `ConductionNL/.github` → `hydra-gates/scripts/run-hydra-gates.sh`, **16 gates** had
this shape:

```bash
if [ -f "$helper" ]; then python3 "$helper" ... >> "$log" 2>/dev/null || true
else echo "[gate-N] WARN: <helper> not found — gate-N skipped" >&2      # stderr
fi
_n=$(wc -l < "$log"); if [ "$_n" -eq 0 ]; then _pass N "name"; fi        # ← PASSES
```

The WARN goes to **stderr**, `_pass` to **stdout**. **An empty log because the helper never ran
is byte-identical to an empty log because there were no findings.**

Positive control on decidesk `2b65908`:

| | gate-6 orphan-auth | gate-7 no-admin-idor |
|---|---|---|
| helper **present** | `PASS` | **`FAIL` — 11 methods with `NoAdminRequired` and NO guard** |
| helper **renamed away** | `PASS` | **`PASS`** |

🔑🔥 **Eleven real unguarded IDOR endpoints reported as a clean pass**, and the run's own
`COVERAGE: 61 of 63` line printed **identically in both directions** — because `_pass` had
already added the gate to `_EMITTED_GATES`, so the coverage accounting could not see it.
**A gate that defeats the very mechanism built to catch it.**

✅ Fixed by `.github` **PR #147** — per-gate `_ran` flag → `_skip`, pass/fail untouched when the
helper runs. After: `SKIPPED` with a reason, coverage `61 → 59`, both named under
`GATES THAT DID NOT RUN`. Suite 19 → 25 passing.

🔑🔥 **A test had CODIFIED the bug.** `test_check_custom_widget_ratchet.py::test_helper_absent_warn_skips`
asserted `custom-widget-ratchet: PASS` with the helper absent — on a fixture containing a **real
finding**. It went red on the fix because it was pinning the defect. *When a test fails on a
correctness fix, ask whether the test was encoding the bug.*

⚠️ **`_SKIPPED_GATES` is write-only and must STAY that way** — I suggested wiring it into the
summary; that would have been a REGRESSION. Coverage derives from `declared − _EMITTED_GATES`,
which is strictly **broader**: it also catches gates that emit nothing when a prerequisite like
`if [ -d src ]` is false. Rewiring onto explicit skips would silently narrow it.

⚠️ Not the same shape, checked: `_filter_preexisting` is equally silent when its helper is absent,
but it *removes* findings — so its absence leaves **more**. **Fail-closed (noisier), not
fail-open (blinder).** Ask which direction an absent helper pushes the verdict.

⚠️ Still open: gates 6/7 also `_pass` when the **scope** is empty (no files in the diff). That one
is at least loud — `bin/hydra-gates` prints `SCOPE WAS EMPTY`.

## ⚠️ Green legs that certify an EMPTY document
**planix and nldesign pass `check:manifest` on a manifest with no `pages` and no `menu`** —
`pages: 0` → `PASS (0 errors)`. `check:vue-demi` is real (positive-controlled: it fails on a Vue-2
shim) but **passes silently when vue-demi is absent**.

## 🔴🔥🔥🔥 gate-7 is ANTI-CORRELATED with the property it checks

OpenRegister deliberately refuses cross-tenant reads with **`DoesNotExistException` (404), not 403**,
so a read cannot become an enumeration oracle. **#149's strict signal excludes bare throws**, so the
gate cannot see that guard.

🔑🔥 **The proof is brutal: gate-7 STILL flags `FlowController::state()` after the defect was fixed
— same rule, same line. Its verdict did not change when the defect did, and it would go GREEN if
the code were made to leak.** A gate whose output is independent of the security property is worse
than no gate: it trains you to dismiss it.
Also filed: **gate-9 rejects token-authenticated `#[PublicPage]`** — its advice either breaks
federation or opens it; **no correct action exists**.

⚠️ Pinned `v1.0.1` and `main` (with #149) give **identical** results for gates 1–61 on openregister
— **#149 changed nothing there.**

## ⚠️🔥🔥 A gate whose ADVICE introduces the vulnerability

**gate-9 semantic-auth: 39 fleet findings, 3 real.** The other 36 are
`public-page-annotation-with-auth-body` on webhooks and portal endpoints that **correctly** bypass
Nextcloud session auth and authenticate themselves (HMAC verification, portal subject token). The
gate's remediation text says *"remove `#[PublicPage]` or remove the body auth check"* — **either
action opens the endpoint.**

🔑 A gate can be worse than absent: **absent leaves the code alone; wrong advice actively degrades
it.** Read what a gate is measuring before obeying it, and never let an agent follow gate advice
mechanically.

Related FP modes worth knowing: **gate-7 misses `bool`-returning predicate guards** whose names
fall outside its whitelist (hermiq's 7 findings are all guarded by `canUserAccessAgent()` applied
per row inside the list loop); **gate-14 route-reachability is 22/30 FP** because it cannot see
routes supplied by `Routes::standard()`. All filed on `.github#158`.

## 🔑 Two more gate FP modes, and one real find

- **gate-7, new FP mode**: 4 stateless endpoints with **no object reference at all**, flagged
  purely for not reading a session identity. There is nothing to IDOR.
- **gate-7 FP**: capability-token auth (2^143 CSPRNG, one-shot, opaque payload) reads as unguarded.
- **gate-14 found a REAL one**: decidesk `PUT /api/settings` → `settings#update`, **no such
  method** → `ReflectionException` 500. Filed decidesk#409.

## 🔴🔥🔥 Variant 23 — an UNPARSEABLE ruleset exits 1 and prints NOTHING

A literal `<-` inside a `<description>` element made a `phpmd.xml` invalid XML. **PHPMD exited 1
and produced NO output** — to any grep- or `wc -l`-based harness that is **indistinguishable from a
clean run**. Caught only by reading the exit code directly.

🔑 Add XML validation of the ruleset to the check itself. And note the exit-code family now has
three members that all read as success to a payload-only reader: **255** (PHP too old, killed in
`platform_check.php`), **143** (SIGTERM — killed run), **1** (unparseable ruleset, silent).

## 🔴🔥🔥🔥 Variant 26 — ANSI COLOUR CODES make a log grep UNABLE TO MATCH

A check for webpack's `export ... was not found` reported **clean on a knowingly-broken build**.
Cause: webpack writes `was \e[31mnot found` — the colour escape **splits the phrase**, so the grep
can never match. The check was not wrong about the build; it was **incapable of ever firing**.

🔑🔥 Caught only by a positive control: the agent added a bogus `CnPositiveControlBogus` import,
rebuilt, and saw **nothing** — identical to a pass. ✅ Strip ANSI first
(`perl -pe 's/\e\[[0-9;]*m//g'`); the warning then appears and the count moves 2 → 3.

⚠️ **Any fleet grep over webpack / vitest / jest output needs ANSI stripped or it silently reports
clean.** This is the same family as the `\\\\`-in-a-heredoc detector that reported a known-bad tree
as clean — **a matcher that cannot match looks exactly like an absence of findings.**

## 🔑 Licence-header traps found by doing the work

- **10 files carried the full GNU AGPL GRANT PARAGRAPH**, not just a tag. Swapping only the tag
  leaves *"a header reading EUPL above four paragraphs of AGPL prose."* Replace the whole
  boilerplate.
- ⚠️ **`LICENSE` itself must NOT be swept** — the EUPL-1.2 text contains AGPL in its **own
  compatible-licence appendix**. A naive grep "fixes" the licence text.
- ⚠️ Same for a README listing EUPL-compatible licences, and for `openspec/`/`docs/` prose
  *describing* the rule.
- ⚠️ **A URL-suffixed `@license` value is not a valid SPDX expression** — using it in JSDoc added
  **29 new eslint warnings** (`jsdoc/check-values`). Use bare `@license EUPL-1.2` in frontend code.
- ⚠️ **`.phpunit.cache/test-results` is TRACKED despite being gitignored** — running phpunit dirties
  the diff. Restore it before committing.

## 🔑🔥 Rewriting a guard's own DETECTION PATTERN disables it while looking like a fix

The same sweep would have "normalised" the two `AGPL-3.0` strings inside
`scripts/check-license-headers.sh` — but those strings **are the guard's detection pattern and its
error text.** Changing them silently turns the guard off while the diff reads like a licence fix.
The agent refused. **Before mass-editing a token, ask which files USE that token as machinery
rather than as a declaration** — same class as test assertion strings, spec text that *prohibits*
the thing, and a LICENSE file whose EUPL text lists AGPL in its own compatible-licences appendix.

## ⚠️🔥 A SPEC TASK can be a live re-drift source

Two **open** openspec changes carried unchecked tasks instructing future implementers to write
`@license AGPL-3.0-or-later`. Fixing today's files without fixing those would have re-failed gate-28
the moment someone implemented them. 🔑 **Sweep the instructions, not just the artefacts.**

## 🔴🔥🔥 A NUL byte defeated the licence gate AND the agent's own verification grep

Confirmed end-to-end: `shillinq/lib/Service/InventoryValuationReportService.php` documented its key
as `"sku<NUL>warehouse"` using a literal 0x00. `file` classed the PHP source as `data`, grep went
binary, and gate-28's `awk '{print $3}'` **read the FILE PATH as the licence** — a false RED on a
correct header. ✅ Fixed by writing `\x00` (matching the code's own `makeKey()`).

🔑🔥 **The same trap then bit the agent's own "diff is licence-only" check**, which silently returned
nothing until `grep -a` was added. **A binary-mode grep reports success by reporting nothing** —
the verification and the gate failed identically, for the same reason, in the same session.

## ✅ A NEW GATE PREDICTED A DEFECT AND THEN CAUGHT IT IN PRODUCTION

gate-64 `apphost-autoload-prelude` (merged as `.github#174`) was dry-run before landing and
**predicted openbuild and scholiq would go red**. After the v1.5.0 bump, scholiq's run failed on
**exactly one gate — gate-64** — for exactly that reason.

The underlying defect is real and severe: NC registers apps **alphabetically**, so an AppHost
consumer sorting before `openregister` references it before it is autoloadable.
`OpenRegister AppHost\Bootstrap is not autoloadable` is logged on **every occ call**, and
openbuild's `class_exists` guard makes it **degrade silently** — so **`Bootstrap::register()` has
apparently NEVER run there**, leaving its generic dashboard/settings/preferences controllers,
observability controllers, install repair steps and deep-link listener silently absent.

🔑 **A prediction made before merging, then confirmed in production, is the strongest evidence a
gate is real.** Dry-run a new gate against the fleet and record what it should catch — then check
that it caught exactly that.

## 🔴🔥 A VALIDATOR WIDENED TO MATCH THE MANIFEST RATHER THAN THE RENDERER

shillinq declares a page `type: "report"`; the renderer dispatches only
`custom|index|detail|dashboard`, so **9 tests fail against a page that cannot render**. Yet
`check:manifest` PASSES — because `structuralLint` is the **no-Ajv fallback** (skipped in CI) and
its allowlist **was widened to include `report`/`roadmap` to match the manifest**.

🔑🔥 **A schema widened to accept what the implementation rejects converts a build failure into a
runtime one.** When a validator and a renderer disagree about the same enum, the validator is the
one that must be right.

⚠️ Also: **11 tests skipped with the FALSE reason "not available for this administration"** — the
wizard had simply moved routes and the migration was **partial** (its sibling spec had already been
updated). Now 11/11 pass.

## 🔴 gate-48 matches a REMOVED COMMENT — third gate with this bug shape

`.github#191`: gate-48 csrf-cochange fires on
`- * (#[PublicPage] + #[NoCSRFRequired]) and the response contract are owned by` — **prose in a
rewritten docblock**. The detector is `grep -E '^-.*(@NoCSRFRequired|#\[NoCSRFRequired\])'` with **no
code-position constraint**.

🔑 Same class as gate-64's `\s`-matches-newline bug (fixed in #184) and gate-28's NUL-byte hole:
**a detector that greps a diff without distinguishing code from comment, added from removed, or
string from identifier.** Flagged rather than fixed, because the cheapest way to clear it is to
reword a comment — the exact act that is forbidden.

## ✅ gate-64 green fleet-wide — and the green was CONTROLLED, not accepted

All 8 repos pass. Positive control on a real fleet file: appending one
`use OCA\OpenRegister\AppHost\Bootstrap;` to shillinq's own `Application.php` flips the gate to
`rc=1`; removing it returns `rc=0`. Six repos *do* reference AppHost in `lib/AppInfo/` — each resolves
at **closure-invocation time** or via compile-time `::class`, never during `register()`.

🔑 That is how to report a fleet-wide green: show the gate can still fail on a real file in a real
repo, not a synthetic fixture.

## 🔴🔥 gate-57: 29 findings, all traced — 19 dead · 9 zero-caller-but-REDUNDANT · 1 false positive

**The brief's own example was the trap it warned about.** I flagged softwarecatalog's
`publishEntryForFederation()` as an orphaned capability meaning "catalog entries cannot be published
at all". **Wrong** — `PublicationService::publish()` is live via `PublicationController::publish()`
(`routes.php:195`). The orphan was a **second, WEAKER seam**: no per-object IDOR guard, and its
signature dropped the optional `$when`. **Wiring it would have duplicated a live capability behind a
weaker guard.** ✅ Deleted instead (#447, MERGED); mutant with the guard removed → 3/3 FAIL.

🔑 **"Zero callers" has two very different fixes** — wire it, or delete it — and picking wrong adds an
unguarded path. Trace the *sibling* seam before assuming absence.

✅ A genuine one, same sweep: shillinq's `WidgetAuthService::createApiKey()` had **no route**, while
the admin button posted to `keys/rotate`, which answers *'No active key found for businessId.'* — so
**the FIRST key for any business was unobtainable and the public booking widget was
unbootstrappable.** (#460, open.)

⚠️ **Gate defect .github#200**: gate-57 doesn't model the **attribute-scanner seam**. pipelinq's
`LeadService::createLead` is live via `#[McpTool]` + an `IMcpScannableServices` DI alias +
OpenRegister's `AttributeToolScanner`. Acting on the finding would have **deleted a curated MCP write
tool**.

## 🔴🔥🔥 THE VALIDATOR WAS CHECKING AGAINST THE WRONG SCHEMA VERSION

`check:manifest` was **right that the manifest violated the schema it was checked against, and wrong
about which schema that is.** `tests/validate-manifest.js` **hardcoded v1**; portaliq's manifest
declares **v2**. openconnector and scholiq already select by `$schema`; portaliq's copy was stale.
Against v2 it passes with **0 errors**. ✅ portaliq#59 MERGED, with a positive control: pointing
`$schema` at v1 makes the validator select v1 and exit 1 with the original 21 errors.

⚠️ **`nextcloud-app-template` and `petstore` carry the identical stale validator and fail
identically** — and the template is the scaffold **every new app copies**, so it keeps reproducing.

## ✅ CLOSED AT SOURCE — the stale manifest validator in the scaffold every new app copies

`tests/validate-manifest.js` hardcoded the **v1** app-manifest schema while `src/manifest.json`
declares **v2**. The v1 schema sets `additionalProperties: false` on `$defs.widgetDef` and predates
the `content` / `icon` / `integrationId` keys `CnDetailPage` actually renders — so it reported errors
against a manifest that renders correctly and passes its own declared schema with **zero** errors.

Fixed in portaliq#59, then ported to **nextcloud-app-template#136** and **petstore#44** (both MERGED,
2026-08-08). `check:manifest` was **failing on `development`** in all three; both PRs are strict
subsets that drop it and add nothing.

🔑 **Fixing the scaffold matters more than fixing the instances** — the template is what every new
app copies, so the false failure was reproducing indefinitely. When the same defect appears in two
repos, check whether a generator or template is the actual source.

⚠️ The stale copies also carried **two hardcoded `/tmp/worktrees/...` schema candidates**, which
cannot resolve on a CI runner. A lookup list containing developer-machine paths is a silent
fallback-to-wrong-answer.

⚠️ Latent, noted not fixed: the `$schema` URL in these manifests points at **codeberg.org**, a
**retired** forge. Harmless today because the validator resolves the schema locally and only reads
the URL as an identifier — but any tool that actually fetches it will fail.

## 2026-08-08 — gate-43 is PER-TABLE, AT-LEAST-ONE: one `scope=` turns a whole table green

Found by **negative control**: removing one `scope=` attribute still reported **PASS**. So a green
gate-43 is *not* evidence a table's headers are scoped. ✅ launchpad #69 scoped all 19 rather than
taking the shortcut the gate would have accepted. Filed with gate-37 in **.github#222**.

⚠️ Also .github#218 (**gate-30**: `HealthPingController` is a per-placement badge that 401s anonymous
and runs `canViewPlacement()` first — adding `#[PublicPage]` would strip auth and expose an outbound-
ping **oracle**; gate-9's shape) and **#220** (**gate-31**: the only `&lt;img` is inside a `&lt;script&gt;`
block, in a **JSDoc comment** — third of the comment-matching family after #184/#191).

## 2026-08-08 — a WIRING failure can MASK a real finding, and fake a fix in the before/after

launchpad's first full-tree baseline said **16 gates**; the true figure was **15**. `gate-22` and
`gate-53` were failing for a *wiring* reason (**"Ajv not resolvable"**), and ajv became resolvable
mid-session. A naive before/after would have **credited an ADR PR with a gate-22 fix it never made**.

⚠️ Worse in the other direction: once ajv resolved, **gate-53 stopped reporting a wiring failure and
started reporting a real finding the wiring failure had been hiding.** 🔑🔥 **A gate failing for an
environmental reason is not measuring anything — and its number moves when the environment moves, not
when the code does.** Re-measure both arms under the same environment before attributing any delta.

**launchpad final: 15 gates / 71 findings → 13 / 39** (~35 real after 4 proven FPs).

## 2026-08-08 — gate-19's `_TEST_DECL_RE` could not match `test.describe.skip(` AT ALL

`.github#210` / PR #212. The issue said a tag *inside* `test.describe.skip` counted as live.
Reproducing it showed the regex could not match `test.describe.skip(` **at all**, so the issue's own
**"correctly dead" control was ALSO reported live**. 🔑 *Reproduce the control, not just the bug.*

**16 refs flip live→dead across 8 repos: openconnector 11, scholiq 5.** Nothing regresses. Making
`describe(` visible caused a *new* regression — one nested `test.skip(true)` condemned a whole group
— caught by measuring, fixed with an ownership rule.

⚠️ ✅ **#234 filed: gate-19 reads a genuinely asserting test as EMPTY when a TRAILING COMMA precedes
the closing paren** — a false RED, on `main` before and after. Deliberately not folded in, because it
would have made #212's fleet numbers unattributable. **Check for that comma before writing tests to
satisfy gate-19.**

## 2026-08-08 — 🔴🔥🔥🔥 gate-30 reported PASS having MATCHED NOTHING (regex is lowercase-only)

openregister's routes are `GenericMetrics` / `GenericHealth` / `chatHealth`. **gate-30's regex is
lowercase-only**, so it matched **zero** and its log was **0 bytes** — a falsely-GREEN gate over
`/api/metrics` and `/api/health`. ✅ **.github#213**.

🔑🔥 **The log's SIZE was the tell.** A gate that scanned nothing and a gate that found nothing print
the same verdict; only one of them prints bytes. **Assert the checker's output is non-empty before
reading its PASS.**

## 2026-08-08 — 54 of 64 gate-5/gate-14 findings were ONE MISSING `-r`

Namespaced route names (`Settings\Foo#bar`) **lose their backslash to a `read` without `-r`** at
three call sites. openregister: **gate-14 went 53 → 2**; the surviving 2 are a genuinely different
defect. Verified independently.

⚠️ And gate-14's `_HYDRA_APPHOST` **greps only `lib/AppInfo/Application.php`** — `.github#199` merged
a fix and it **still fires** for any app that delegates registration elsewhere (procest:
`Registrar/AppHostRegistrar.php:121`). ✅ **.github#237**. 🔑🔥 The bitter part: **the quality gates
push apps toward exactly the phpmd decomposition that blinds this gate** — procest#717 *was* the
decomposition, and it created the finding.

## 2026-08-08 — a WIRING failure INFLATES the gate count *and* HIDES findings beneath it

`ajv` unresolvable from the gates' own script dir ⇒ gates 22 and 53 print **"SCHEMA VALIDATION DID
NOT HAPPEN"**. Set `NODE_PATH` and both change: gate-22 **passes**, and **gate-53 stops being a
wiring failure and starts reporting 9 REAL findings it had been masking** (procest). Hit
independently by **three** agents (launchpad, openregister, procest).

🔑🔥 **A gate failing for an environmental reason is not measuring anything — and its number moves
when the ENVIRONMENT moves, not when the code does.** launchpad nearly credited an ADR PR with a
gate-22 fix it never made. **Re-measure both arms under the same environment before attributing any
delta**, and resolve ajv before recording any baseline.

## 2026-08-08 — gate-64 CANNOT SEE `Foo::class` — the DETECTION-side twin of .github#184

opencatalogi injected `class_exists(Foo::class)` as a positive control: **it PASSED.** Only the
string-literal form fails. So #184 fixed the *prelude* side (grepping a quoted literal) and the
*detection* side has the same blind spot.

⚠️🔥 **This weakens launchpad's control for the six-repo apphost sweep.** launchpad closed #58 partly
on *"I proved gate-64 discriminates"* — if that probe was string-literal, it proved discrimination
**for string literals only**, and says nothing about `::class`. Its conclusion still stands on an
independent grep showing all its OpenRegister touches are lazy closures, but the *gate* evidence is
weaker than it read. Relayed to all four remaining sweep repos.

🔑🔥 **A positive control proves the checker can fail IN THE FORM YOU TESTED — not in every form.**

## 2026-08-08 — gate-50 is a FALSE POSITIVE and a FALSE NEGATIVE IN THE SAME FILE

It **rejected** `DcatService`'s correct `if ($a === '' || $b === '')` (its regex cannot match a
compound condition) **and ACCEPTED the actual leak at lines 185-186.** ⚠️ Also **gate-39's regex
accepts static `title=` but not bound `:title=`**, so every Vue-bound title reads as missing.

🔑 A gate that is wrong in **both directions inside one file** cannot be swept — only adjudicated
per finding. That is now four unreliable a11y gates: **37** (counts `tabindex="-1"`, the attribute
that *removes* tab order, as focusable) · **39** (bound attrs) · **40** (58% FP) · **43** (per-table
at-least-one).

## 2026-08-08 — 🔑🔥 gate-46 is a TREADMILL: the repo's OWN sniff GENERATES its findings

**.github#228.** The blocking phpcs sniff instructs `@spec openspec/changes/{name}/tasks.md#task-N`.
**260 of portaliq's 385 tags obeyed it** — and every one dangles the moment that change is archived.
**Identical sniff in all 5 sibling repos.** ~331 findings fleet-wide.

🔑 **Grinding the findings without fixing the sniff just regenerates them.** portaliq left its 100
deliberately and said so. **Before burning down any large gate count, ask what CREATES the findings**
— if the repo's own tooling authors them, the count is a treadmill, not debt.

## 2026-08-08 — gate-3 is closable by a DEAD LINE; gate-38 still scopes admin surfaces

**.github#226**, by fixture: a true stub → flagged ✅ · a **real fail-safe delegation → flagged** ❌ ·
**delegation plus one inert `$unused = 1;` → PASSES**. It rewards adding a meaningless statement over
writing correct code — the purest form of comment-satisfaction yet found.
⚠️ **.github#227**: gate-38 still scopes admin surfaces after #201, and its implied remedy **nests an
app shell inside NC's settings page**.

## 2026-08-08 — gate-63 prints PASS while its own log says "gate skipped"

softwarecatalog's 15th failing gate, **never once measured**: diff-scoped to the manifest, so it
prints PASS over zero files. ⚠️ Also **gate-12's `grep -oE '<NcSelect[^>]*>'` truncates at the `>` in
`option => option.value`** — an **arrow function breaks an HTML-tag grep**, and both selects did have
`input-label`. And **gate-32 matched the agent's own newly-added COMMENTS** — rewording cleared it
with the element markup byte-identical. ✅ .github#236.

⚠️ The agent caught its **own** error the same way: it recorded `gate-60: PASS` from a run that
printed *"vue-material-design-icons is not installed — could not verify"*. **There are TWO icon
registries**; two replacements were in nc-vue's but not `src/icons.js` — trading a wrong glyph for
**no glyph**.

⚠️ Left deliberately: **softwarecatalog#459** — `GET /api/contactpersonen/organisation/{id}` is
`@NoAdminRequired` with only "is logged in", returning any org's contacts **plus usernames, group
GIDs and enabled state**, while every sibling handling that data guards with `isAdmin`. Also carries
the `""`-scope shape. **Filed rather than guessed — the policy is a product decision.**

⚠️ Structural: **PR #445's `target-branch: development` is INERT — Dependabot reads config from the
DEFAULT branch**, and `main` has no `.github/dependabot.yml`. Same root cause as procest's. ✅ #457.

## 2026-08-08 — 🔴🔥🔥 THE GATE RUNNER'S EXIT CODE IS A COUNT, NOT A STATUS

`exit N` where **N = number of failing gates**. So `exit 14` means *fourteen failing gates*, not
*error 14*. Anything **above 255 wraps**, and **a count of exactly 256 exits 0 and reads as PASS**.

🔑🔥 This is the **second** instance of the same lossy channel — the first made openconnector's
gate-19 report **266 findings as 10**. **Read the runner's STDOUT.** *"Read exit codes directly, never
through a pipe"* remains right for ordinary commands and is **wrong for this one program**, because
its exit status was never a status. Broadcast to all 9 remaining agents.

⚠️ Related counting defect: **gate-53's "240 structural violations" is ~132 DEFECTS** — 51 missing
`_note` entries each emit a **triplet** (`_note` + `then` + `else`). **A finding count is not a defect
count when one defect emits several findings.**

## 2026-08-08 — gate-14's REAL mechanism, and two more both-ways gates

⚠️ **My broadcast was imprecise.** `_HYDRA_APPHOST=1` **does** fire — but **the exemption is gated on
the controller file being ABSENT**, and doriath ships both the AppHost generic and its own controller
**on purpose**. That, not "greps only `Application.php`", is the mechanism (→ `.github#237`).

⚠️ **.github#224 — gate-34 fails BOTH ways**: false RED on a **comment**, false GREEN on
`window['confirm']()`. Third both-ways gate after **gate-50** and **gate-3**.
⚠️ **.github#240 — gate-63 reports PASS while its log says "gate skipped"** — independently confirmed
in softwarecatalog. **A full-tree audit is the one mode it never judges.**
⚠️ **gate-30's log is 0 bytes here too** — fourth repo.

⚠️ **Correction to `.github#228`'s scope**: doriath has **688 of 693** `@spec` tags in change dirs but
**ships no such sniff** — so fixing the sniff in the 5 repos will **not** stop doriath regenerating
them. A shared symptom does not imply a shared cause.

✅ **How to report an absence.** Asked to grep for the unscoped-read shape, doriath found **none** —
then **planted the vulnerable pattern and confirmed its scanner fired**. Its `?? ''` sites all *reject*
on `=== ''` (fail closed) and `ExpiryPolicyMapper` defaults to `isNull`. **That is a null result worth
reading.**

⚠️ `triage / Triage New Issue` is **not debt** — `PROJECT_TOKEN` is empty (*"Input required and not
supplied: github-token"*) and it only triggers on `issues` events.

## 2026-08-08 — 🔴🔥🔥🔥 variant 41: a `.gitignore` SUBSTRING GLOB HIDES SOURCE FILES FROM THE GATES

openbuild's `.gitignore` had `**/*references*`, which silently swallowed
**`lib/Controller/P`*`references`*`Controller.php`** and its test. Both were tracked, so nothing ever
complained.

🔑🔥 **gate-14 reported 7 findings against the working tree and 5 against a `git archive`-and-re-add
copy of the SAME COMMIT — identical bytes, two verdicts** — because the runner enumerates via
`git ls-files`. Deterministic 7/7 and 5/5. ✅ openbuild#149, plus a `check:gitignore` with a positive
control on its own input.

### Fleet scan — 6 of 16 carry the same globs, and 4 have tracked files caught by them

| repo | globs | tracked files caught |
|---|---|---|
| openregister | `**/*Analysis*` `**/*references*` `**/*encoding*` | **8+** incl. `PreferencesController.php`, `GenericPreferencesController.php`, `DeletionAnalysis.php` |
| decidesk | `**/*Analysis*` `**/*encoding*` | **7** incl. `NotificationPreferenceService.php`, 3 Vue components |
| shillinq | all three | 2 |
| portaliq | all three | 1 (`PreferencesController.php`) |
| doriath | all three | 0 |
| openbuild | `**/*references*` `**/*encoding*` | ✅ fixed |

opencatalogi, openconnector, docudesk, pipelinq, procest, scholiq, nldesign, launchpad,
softwarecatalog, larpingapp: **clean**.

🔑 **Nothing is broken *right now*** — the files are tracked, so `git ls-files` lists them. The trap
springs on any **re-add or tree reconstruction**, and it is silent both times. 🔑🔥 **An accidental
substring match (`*references*` ⊃ `P-references-Controller`) is invisible in review because the
pattern looks deliberate.**

## 2026-08-08 — gate-38 flags a MOUNT POINT, not a root — 8 templates across 6 apps

`templates/settings/admin.php` is a **mount point** (`<div id="settings">`); the real root is
`AdminSettings.vue` on `<CnAdminSettingsShell>`. **The same defect the gate already documents for
`CnAppRoot`.** ✅ **.github#216**. ⚠️ The implied remedy is to add a **skip-link to a div that is not
the page root** — an a11y regression to satisfy an a11y gate, third instance of that shape after
gate-40 and gate-37.

## 2026-08-08 — 🔴🔥🔥🔥 ALL 13 a11y GATES SAID PASS BECAUSE THEY READ A DIRECTORY THAT DOESN'T EXIST

nldesign stopped arguing about false-positive *rates* and asked the better question: **can this gate
detect anything here AT ALL?** It **planted one textbook true positive per gate** into the repo's only
markup file.

**All 13 said PASS.** Cause: **11 of them read `src/**/*.vue`, and nldesign has ZERO `.vue` files.**
Every green was a green over nothing. gate-38 — the one gate that *does* read this repo's markup — is
the known false positive.

Verdict, backed by a control rather than a hunch: **"trust none of them here for evidence."** The only
a11y statement it would stand behind was **hand-made**: 18 controls, 15 exposed and all
`<label for>`-associated, 3 `display:none` file inputs — zero findings. **No `aria-label` and no
skip-link added to satisfy anything.**

🔑🔥🔥 **This generalises past a11y and past this fleet: a gate's FP rate is a distraction until you
have shown it can produce a TP at all.** Plant one, confirm it fires, then read the number.

## 2026-08-08 — ✅ gate-19 FIXED, MERGED to main (#249), and re-tested from the merged tip

The first gate actually repaired rather than filed. Three defects, one real parse:

- **#234 trailing comma** — the body was found by stepping back from `)` over whitespace expecting `}`.
  **Prettier's default and ESLint `comma-dangle: always-multiline` put a `,` at exactly that index**, so
  `body` stayed `""` and the empty-body rule fired on a real, asserting test.
- **#239 conditional skip** — the discriminator was the **argument alone**; `true` is only Playwright's
  "skip from here" shape and **the call site carries the condition**. **111 guarded call sites fleet-wide
  vs 4 genuinely unconditional.**
- **#244's 34** — **two defects with one symptom.** nldesign writes tags *between the open paren and the
  title*, so a forward-only search bound each tag to the **next test in the file**; that alone yields no
  finding (the next test runs) — but every nldesign declaration ends `},\n)`, so the wrongly-bound test
  *also* read as empty. ⚠️ **The issue's suggested remedy (search backwards, prefer nearer) would have
  fixed these 34 and mis-bound the conventional layout.**

🔑 Fixed by **tokenising once** (comments/string contents/regex literals blanked, offsets preserved,
**delimiters kept** — "is arg 1 a string literal" is the only thing separating `test.skip('t', fn)`
from `test.skip(cond, 'reason')`), then building a real tree of header/body ranges. **#212 not undone**
and re-asserted.

**Honest numbers, root-commit-scoped:** openconnector **412 → 412** (its 6 dead are real
`test.describe.skip`) · nldesign **190 → 156** · scholiq **102 → 102** · larpingapp **101 → 101** (23
real `test.fixme`). Fleet-wide across 24 checkouts **8790 → 8698, −92** — every removal a false
positive, **zero findings added anywhere**, 517 spec files parsed, zero crashes.
⚠️ **openconnector's true figure is 412, not the 404 I quoted** — the tree moved.
⚠️ 24 *checkouts*, not 16 repos: **8698 is not a unique-repo total.** Per-repo figures are the honest view.

✅ **Signalling fixed and this is now the fleet convention**: exit is a **status only (0/1/2)**, count on
**stdout**, the runner **stops discarding stderr**, and **a crash reports `SKIPPED (wiring)`** — visible
to `--require-full-coverage` — instead of a fabricated verdict.

**Tests 75 → 105.** Six mutants killed including an **anti-widening control** (forcing `_ref_is_live`
always-True turns 25 red). ⚠️🔑 **One mutant initially SURVIVED** — deleting a header branch changed
nothing, because the fixture couldn't reach the branch it claimed to cover. **A surviving mutant is a
test that proves nothing.**

⚠️ ✅ **#252 filed: 93 surviving findings are CORRECT but have NO HONEST END STATE.** A scenario
quarantined behind a tracked blocker can only be closed by declaring it permanently out of e2e scope —
and **59 in larpingapp/openbuild already name their blocker in a comment the gate cannot read.** Same
shape as gate-46's treadmill: **a gate that produces work with no legitimate way to finish it.**

### Two self-disclosures worth more than the fix

1. 🔴 **It clobbered another agent's uncommitted work** — same scratchpad path, bare
   `git checkout -- run-hydra-gates.sh` reverted a ~92-line gate-38 rewrite. They recovered (PR #247).
   **THIRD shared-path incident today** (after `git checkout -b` moving a live HEAD and a bare
   `git stash pop` taking another agent's stash). **Unique clone paths per agent; never a bare
   checkout/stash/clean in a shared tree.**
2. ⚠️ **It published a wrong number** — the PR said "75 → 107 tests"; actual **105**. Written **from
   memory of an intermediate run** instead of re-reading the runner's line. Corrected publicly.
   🔑 *That is this gate's own failure mode, committed by its author.* **Re-read the number before
   publishing it.**

## 2026-08-08 — gate-46 fixed: 784 → 602, and the TREADMILL had THREE causes

✅ `.github` #246/#250/#254/#255/#248/#253/#260 merged; **12 consumer sniff PRs merged** (all 16 apps
+ template + petstore).

🔑🔥 **Repointing at canonical `openspec/specs/` was NOT durable either** — archiving does not reliably
promote the delta spec there, so procest carried **18 tags written exactly as the corrected advice
says** and still dangling. **Both available actions led back to a finding — that is what made it a
treadmill, not the sniff alone.** Fixed by resolving a spec **by capability across all three homes**
(in-flight / archived / canonical) rather than by change name. Two more sources: `#T3`/`#T02`
shorthand had **never** resolved (117 findings), and `nextcloud-app-template` seeds
`@spec openspec/changes/example-change/...` into `HealthController`/`MetricsController`/`Application.php`,
which dangles the moment a scaffolded app drops the example change (portaliq's 24, petstore's).

⚠️ **doriath's cause was genuinely different, and the control proved it: 79 → 79.** It ships no sniff;
its 79 tags name requirements (`Listing and download`, `Masked presentation`) that exist **nowhere, in
any home** — true positives. **The fix rescued none of them, which is exactly what a control should do.**

**Honest fleet number: 784 → 602 findings from 249 distinct targets**, 20 repos at
`origin/development`, same trees both columns. portaliq 100→24 · procest 82→15 · nldesign 15→0 ·
openregister 57→49 · **doriath 79→79 (control)**. **557 of 602 still point at `openspec/changes`.**

✅ **#194 proved by a LIVE Actions run (31259774225), not a simulation**: byte-identical failing jobs,
**BEFORE = `skipped`** (evidence gone, old tally `success`), **AFTER = `failure` +
`TEST TIER NOT EXECUTED — NO VERDICT EXISTS`**. `needs.security.result != 'failure'` on 4 test jobs.
✅ **#189 chose to gate honestly**: zero scenarios = `NOT MEASURABLE`, **failing even at threshold 0**;
default 75→0 so gating is opt-in. Only pipelinq had set it (honest number **22%**).
✅ **The triplet reproduced exactly**: 2 missing `_note` → **6** findings via nested `if/then/else`;
collapsed 10→5, verdict unchanged.
✅ **larpingapp#286 acceptance test, both directions against the real repo**: as-shipped not flagged ·
`component` removed → WARN naming `EventRoster` · renamed to a nonexistent component → ERROR at the
exact JSON path, exit 1.

### What it got wrong, self-disclosed
🔴 **It measured gate-53's blast radius on FIVE repos and shipped.** A full 20-repo sweep afterwards
found **38 new ERRORs across five repos it never checked — 34 of them FALSE** (hermiq's quoted
hyphenated keys `'agent-form'` captured as `agent`; and `customComponents.js`, a second registration
source). 🔑🔥 **The tell was inside its own finding message**, which quotes the runtime error *"not
found in registry **or customComponents**"* — **it quoted the fallback and did not implement it.**
✅ #260; hermiq 25→0, softwarecatalog 9→0.
⚠️ **A mutation reported `FAILs=0` and looked like a surviving mutant — it had never applied.** Every
mutation now asserts `old in source` first.

## 2026-08-08 — a PLANTED true positive that the gate still passed, in both directions

larpingapp reintroduced **#286 exactly** (`EventRoster` reachable only via a read-only `object-list`
tab, not the component) and **gate-53 printed PASS** — *after announcing "every finding blocks"* —
while the repo's own new spec went red. ✅ .github#238.

🔑🔥 **The gate announced its own scope confidence and was still blind.** A gate that describes how
thoroughly it is checking is not evidence that it checked.

⚠️ Same agent's other saves:
- **`$ref: "player"` on `ownerRef` BROKE the character dialog** — reproduced twice, reverted. **A
  gate-54 remediation causing a real regression.** Follow-the-advice is not safe by default.
- **The docs build PASSED with `lodash-es` deliberately corrupted** — a cache artifact. After clearing
  caches it failed correctly. 🔑 **A build that cannot fail on a corrupted dependency is not
  exercising it** — that is the positive control for "does this build actually use the thing".
- **`git check-ignore` without `--no-index`** reported a *tracked* file "not ignored" — second agent
  today to hit it. **A free clean bill of health.**
- **gate-60's 43 confident FAILs were entirely a missing `node_modules`** — independent confirmation
  of #233.
- **`pinia` "missing"** was a stale local `node_modules`, not a defect.

## 2026-08-08 — the a11y family FIXED (PRs #247, #251, #259 merged) — and a verdict backed by mutants

**gate-38 skip-link** — 🔑🔥 **WCAG 2.4.1 is a property of a DOCUMENT, and the gate asked it of two
things that own none.** Measured: **all 30 app templates in the fleet are fragments — not one emits
`<html>`/`<head>`/`<body>`**; the typical body is `<div id="procest-settings"></div>`. Plus
`AdminRoot.vue`, which renders *into* core's Settings page. **The implied remedy was a second "skip to
content" anchor announced ahead of core's real one — a 2.4.1 regression demanded by a 2.4.1 gate.**
FP-gone on the real files: 8 templates + 2 `AdminRoot.vue` across 6 apps → **0**.

**gate-37** — `tabindex` with *any* value counted as focusable, but **`-1` is the attribute that
REMOVES an element from tab order, so the gate's own subject was inverted.** nextcloud-vue **2 → 0**.

**gate-43** — one `scope=` anywhere greened the whole table. ⚠️ **The naive tightening produced 8
findings in openconnector, ALL 8 FALSE** — empty `<th aria-hidden="true" />` **spacer columns**, where
`scope=` associates nothing. Exemption encoded; openconnector back to 0. 🔑 *Tightening a gate creates
its own false positives — measure after tightening, not just before.*

**gate-39** — `(:?aria-label|…|title)`: **the `:?` bound to the FIRST alternative only**, so `:title`
read as missing. **All 22 of openbuild's findings were `:title="t('openbuild', …)"` — 22 → 0.** Fleet
**77 → 44**. ⚠️ The rewrite also exposed a **FALSE NEGATIVE nobody had counted**: `[^>]*` ended a tag
at the `>` inside `pin.length >= 6`, **hiding 19 buttons across 6 apps.**

✅ **Acceptance test done properly**: one TP per gate planted into **larpingapp (.vue) AND nldesign
(PHP)** — **all five fired in both**; every control stayed quiet (`tabindex="-1"`, bound `:title`,
empty spacer `<th>`, slotted switch); plants removed → larpingapp all PASS, nldesign retains **3+1
genuine** findings.

### The verdict, finally backed by evidence
**Trust 37, 38, 39, 43** — mutation-checked both ways on real fleet markup. **Trust 40** (verified, not
its work; the slot fix landed in #175/#202). ⚠️ **DO NOT trust 41** — it reproduced **gate-38's exact
defect** in it: **a PHP *comment* containing `<html>` makes a mount point read as a page root.**
✅ #266.

**How much of the a11y debt was real:** procest ~320 → **11 removed, all false** (3 skip-link, 8
bound-title); its 193/28 unchanged, and none of the remaining 24 gate-39 findings carries any naming
attribute. openbuild 54+22+8 → **the 22 were 100% false**, the 8 gate-43 are **real** (named headers,
`unscoped=3/3`), the 54 are gate-40's and untouched. **One element yields one finding in all four
gates — no triplet effect.**

⚠️ 🔑🔥 **Its branches rewrote the exact blocks #261 changed — merging wholesale would have SILENTLY
REVERTED the glob fix for gates 37/39/43.** It resolved toward `_a11y_markup_files` and converged
gate-38's private PHP enumeration onto it, **so there is no third scope definition.** *Two agents
fixing adjacent halves of one file is where a merge quietly undoes a merge.*

⚠️ It also **found the `set -e` leak independently** (a crashing helper killed the runner, 21 gates
lost), then **dropped its own workaround when #243 fixed it upstream**, because a trailing `set -e`
violates the new invariant. And it was the agent whose in-progress edits a shared-scratchpad peer
wiped — it moved to a private path and rebuilt.

## 2026-08-08 — route/registration gates fixed (#264): openregister's route pair 64 → 10

**#213** — gates 5/14 were fixed by #217, but **gate-30 still carried the defective `read` line**, and
its selector `(metrics|health|…)` **matches no capital**, so `GenericHealth`/`GenericMetrics`/
`chatHealth` selected **zero** and it printed PASS over a **0-byte log**. 🔑🔥 Also found the DI key
#217 left open: **NC's `RouteParser` appends `Controller` to a namespaced route-name VERBATIM**, with
no `OCA\<App>\Controller\` prefix — so openregister's `'AppHost\Controller\GenericHealthController'`
binding was invisible. **openregister gate-14 2 → 0.**

**#223** — ten canonical `Routes::standard()` names now count as declared. **doriath 5 → 0.**
**#237** — `_HYDRA_APPHOST` read only `Application.php`; procest's `Bootstrap::register()` lives in
`Registrar/AppHostRegistrar.php` **because phpmd demanded the decomposition**. Now searched across
tracked `lib/`. **procest 4 → 0.**
**#218** — 🔑 **the discriminator is the ROUTE SHAPE, not the name**: a monitor issues an
**unparameterised GET**. `healthPing#show` is `{placementId}`-parameterised, `healthPing#validate` is
POST; `health#index` still strict. **launchpad 2 → PASS.**
**#221** — 🔑 **`#[PublicPage]` means *login not required*, not *no session*.** Session identity now
counts; sibling helper bodies inlined **one frame, same file**. Rule 1 (`requireAdmin()` under
`#[PublicPage]`) untouched. **doriath 1 → PASS.**

⚠️ **It disproved a claim inside the PR it had just merged.** #217's body called openregister's
`FileSettings#getFileExtractionStats` *"a true finding"* — **it is false**: `@NoCSRFRequired` sits on
line 301, the declaration on 323, **outside the 20-line lookback**. New shared `_head_block` takes the
contiguous annotation run *or* the 20-line slice, **whichever starts earlier — the window can only
grow, so nothing passing today starts failing.**

⚠️ 🔑🔥 **Its own first cut had the gate-64 bug**: the fixture written to *disprove* the #237 widening —
whose docblock reads *"NOTHING in this app calls `…Bootstrap::register()`"* — **exempted itself with
its own explanation.** Comments now stripped before matching; **the trap is kept in the fixture.**

**Post-merge re-test:** openregister route pair **64 → 10** vs the pre-#217 baseline · procest gate-14
4→PASS · doriath gate-9 1→PASS, gate-14 5→PASS · launchpad gate-30 2→PASS. **gate-30 now prints an
evidence line with its inspected count and can only say PASS having opened ≥1 method.**
**11 mutants, 11 killed**, three anti-widening controls.

⚠️ **Attribution discipline worth copying:** runner exit codes shifted (procest 20→22, doriath 12→13)
**from ~30 unrelated parallel merges, not its change** — verified by confirming its four gates were
identical between its branch arm and post-merge `main`. **On a day with 18 merges to one repo, a
before/after that straddles them is unattributable unless you isolate your own gates.**

✅ **#265 filed, deliberately not folded in**: `Routes::standard()` supplies `settings#update` and
**doriath's `SettingsController` has no `update()`** → `PUT /api/settings` resolves to a nonexistent
method. ⚠️ **procest had this exact defect** (its `PUT /api/settings` 500'd, fixed in #766) — **so it is
a cross-repo class, not a one-off.** Catching it needs the canonical ten fed into gate-5's judging
stream, which *adds* findings across 16 apps and needs its own fleet A/B.

## 2026-08-08 — the `.gitignore` glob landmine, CONFIRMED LIVE and worse than I filed it

I filed the substring-glob issue as a *gate-scope* problem (shillinq#476, portaliq#66; wrongly filed
then closed openregister#2388, which pairs every glob with a `!…php` negation).

**The real bite is worse.** A peer tried to create a capability directory named **`user-preferences`**
in nextcloud-app-template and portaliq. `**/*references*` matches **"user-p·references·"**, so:

🔑🔥 **the spec file resolves LOCALLY, is ABSENT from the commit, and CI reports the `@spec` tag as a
missing file — while the file sits in the author's working tree.** A defect that exists only for
everyone else. Caught with `git check-ignore` before it shipped. petstore is clean.

## 2026-08-08 — the LAST gate family fixed (PR #269): nine prose-matching gates, all merged

✅ #191 #196 #220 #224 #226 #230 #235 #236 #266 closed with per-issue evidence. **All six families now
fixed and merged to `.github@main`.**

✅ **It found and REUSED prior work instead of redoing it** — the 27-test baseline was already on
`main`; the "unpushed shared helper" did not exist on any branch; but **PR #219 did** (open, green, no
longer merging cleanly). Its checker + 17 tests were carried over **verbatim**, rebased, converged onto
the shared scope, and #219 **closed as superseded, not rejected, branch left in place.**

### 🔑🔥 The #196 design gap was JUDGED, not grepped away
I warned that closing gate-5's false negative would turn every **admin-only-by-default** write into a
permanent finding, and suggested teaching the gate to accept bare absence. **It considered that and
REJECTED it — correctly**: *absence is the only thing gate-5 reports, so accepting it empties the
gate.* Shipped instead as an explicit `@auth admin-only <reason>` (≥20 chars, docblock-tag position),
and since gate-5 is diff-scoped per ADR-020 it **arrives per-PR, not as a fleet wave**.
🔑 **When a fix would make a gate unfalsifiable, the answer is a narrower affirmative declaration — not
a wider silence.**

### Three defects that only MEASUREMENT found
1. A lazy `<template…>(.*?)</template>` **ended the SFC at the first NESTED SLOT** and deleted a real
   finding at openconnector `EditMapping.vue:376`.
2. **gate-34 reported openbuild's 7 dialogs as 14** by counting each feature-detection guard.
3. 🔴 **CodeQL flagged `py/bad-tag-filter` (HIGH) in its own `</script\s*>` fix** — and **its first test
   for that survived the mutant**, because the test exercised a function that never touches the regex.
   *It introduced a security finding while fixing security gates, and its own mutation discipline
   caught it.*

⚠️ **8 mutants killed with `old in source` asserted first; 2 EARLIER mutants SURVIVED and drove real
changes** (a keyword-set drift assertion, and a bad-tag test hitting the wrong function).

### Two corrections to things I relayed
- ❌ **openbuild's 8 gate-14 findings are NOT real.** Measured on current `main`: **PASS with an empty
  log**; #264 covers it via `_apphost_supplies_route`. **That report came from a STALE `.github`
  checkout** — I forwarded it as a live question.
- ⚠️ **gate-48 had a SECOND defect hiding behind the first**: the old regex could not see a
  fully-qualified `#[\OCP\…\NoCSRFRequired]` — **a false negative concealed by the false positive that
  #191 reported.** 🔑 A gate wrong in one direction is worth re-reading for the other.

⚠️ Confirmed again: **the session scratchpad is shared** — a `pr-body.md` briefly failed to resolve
mid-run. Seventh instance of shared-path interference today.

## 2026-08-08 — gates 34–44 PROVEN by planted TP in BOTH a `.vue` and a PHP-template app (PR #272)

**All 22 arms fired and NAMED the plant**; all 22 returned to baseline on removal; clean fixtures
stayed clean. **#261's `_a11y_markup_files` fix holds.**

### 🔑🔥 TWO defects the planted-TP test CANNOT see
1. **Four gates report `NOT APPLICABLE` over a repo full of markup.** 35/40/42/44 were still guarded on
   **`[ -d src ]`** while the applicability table listed the whole family. On a templates-only repo,
   **same run, same files**: seven gates ran and four *failed* on plants, while these four said *"this
   repo ships no frontend"* — **contradicted three lines above in their own output.**
   🔑🔥 **`na` REMOVES A GATE FROM COVERAGE ACCOUNTING** — so this is a gate silently leaving the
   denominator, not a cosmetic label. ⚠️ **nldesign is one `rm` from it**: its `src/` holds a single
   `manifest.json`. ✅ **#274** — gate-45 and gate-12 are the same guard drift, in other bands.
2. 🔴 **A CRASHED CHECKER REPORTED PASS.** With `python3` exiting 1, **gate-40 printed PASS over the 13
   real findings it had reported one run earlier.** Gates behind a helper correctly said `SKIPPED`;
   the inline ones did not. (#147/#249's shape, still live in 40/42/44.)

🔑 **Neither is visible to "plant a TP and see if it fires"** — the plant fires *when the gate runs*.
These are failures of **whether it runs at all**. **The acceptance test needs a third arm: break the
interpreter, and break the scope, and confirm the gate says so.**

### A blind spot shaped like attribute order
Writing the tests exposed that **gate-44 judged an input on the FIRST of `name`/`id`/`v-model` and
stopped** — `<input id="e" name="email">` passed. Fleet effect: **openregister 0→1** (an OpenAI
Organization ID field), **pipelinq 4→5** (a "Colleague email" field), **both genuine**. A 15-repo
before/after showed every other verdict identical — **the rewrites removed nothing.**

### The verdict, which is the deliverable
- **Trust as evidence (8):** 34, 36, 37, 38, 39, 41, 43, 44 — each fired in both arms **and survived the
  specific evasion its own history warned about** (34's comment/bracket pair, 37's `tabindex="-1"`,
  38/41's commented `<html>`, 39's bound `:title` and `>`-in-attribute, 43's `aria-hidden` spacer).
- **Trust the finding, discount the count (2):** **42** (pattern-matching prose — "Read more" can be
  descriptive in context) and **35** (still inline shell with a `[^>]*` tag boundary; **a zero from it
  is not proof**).
- 🔴 **Do not trust for triage (1): gate-40.** ✅ **#273** — it flags
  `<input type="file" aria-hidden="true" tabindex="-1">`, **the exact element gate-37's own repair
  declared canonical.** 🔑🔥 **Two gates in one band contradict each other**, and `aria-label` on an
  `aria-hidden` element is **inert**, so the finding **cannot be closed honestly**. Zero fleet
  occurrences today, so it was **reported rather than widened on a guess.**

## 2026-08-08/09 — gates 23–33 proven and repaired (PR #276), and THREE sharp findings

Package `cdfbd7ab` → merged `34370f60`. **8 of 11 now trusted; 2 with a stated limit; 1 explicitly not.**

### 🔴 gate-26 returned its FINDING COUNT as the EXIT STATUS — #209 in a SECOND gate
Measured on openregister: **260 uncovered pages → exit 4 → `FAIL — 4`**; **256 → exit 0 →
`visual-coverage: PASS`**, while the helper's own stdout said **`FAIL — 256`** on the same run.
🔑🔥 **A count of exactly 256 wraps to zero and reads as PASS.** It also never reached full-repo mode
(#242) — **doriath has 10 uncovered page components CI has never seen.**

### 🔴 gate-30 could not see the endpoint it exists for — and a SHARED helper suppresses security findings
`AppHost\Controller\GenericHealth#index` **PSR-4-maps** to `lib/Controller/AppHost/Controller/…`, while
openregister **DI-binds** it to `lib/AppHost/Controller/`. The gate called the file *"not present in
this repository"* — **inside the repository containing it** — so `/api/health` and `/api/metrics` were
judged by this gate **NOWHERE IN THE FLEET**.

🔑🔥🔥 **Underneath it, worse: `filter_preexisting_methods.py` compares method BODIES from the
`function NAME(` line.** So **deleting `#[PublicPage]` leaves the body byte-identical and the finding
is moved into `.preexisting` — suppressed.** **Gates 5, 9 and 30 all judge that region and all
inherited the hole.** *The exact edit that changes a method's auth posture is the one the filter cannot
see.* Forwarded to the 1–11 band, with #264's `_head_block` (annotation run *or* 20-line slice,
whichever starts earlier — the window can only grow) as the ready-made remedy.

### ⚠️ gate-23 flagged 33 of openregister's OWN canonical classes
Its `grep -v -i openregister` exclusion reads the **file path**, which inside that repo never contains
the string. **It is WARN-only until 2026-08-13, at which point it would have started hard-failing the
foundation repo on its own source.** ⚠️ **doriath will also fail on 2026-08-13** on a pre-existing
`lib/Listener/AuditListener.php`. **That date is now four days away.**

### Verdicts
**Trust (8):** 25, 26, 27, 28, 30, 31, 32, 33 — each fires, names, returns to prior verdict on removal,
passes a clean sibling differing by exactly the detected thing, **and now states the size of its
evidence or says `na`.**
**Trust with a stated limit (2):** **24** — proven to fire, and proven to stop reporting PASS over a
self-declared skip, but where the wrapper cannot find the canonical JS check it now reports
`structural`/`na`, i.e. **unverified, not clean**. **29** — correct, but **can only ever speak on
`--scope-to-diff` runs.**
🔴 **Do not trust as a clean bill of health: 23.** It detects and names correctly but **cannot block
until 2026-08-13**, so *"a green gate-23 today means it found N things and chose not to fail"* — the
count is now printed; **read the number, not the verdict.**

⚠️ Still quarantined for absent fixtures, untouched: `test_gate_glob_recursion_fixtures.sh` and
`test_gate_orphaned_capability_fixtures.sh`.

## 2026-08-09 — the WARN→BLOCK cliff: 11 of 18 repos would have hard-failed, and MOST of the evidence was false

Package `34370f60` → `a608b4fc` (PR **.github#279**).

### 🔴 The epoch's own comment named TODAY — reconciling it literally would have caused the outage
`BLOCK_AFTER_EPOCH=1786636800` renders **2026-08-13 16:00 UTC**. The comment's arithmetic
(2026-05-11 + 90d) is **2026-08-09 00:00 UTC = 1786233600** — **today**. The committed value **is not
even a midnight boundary**, which is the tell it was hand-entered.
🔑🔥 **I told the agent to "reconcile them and state which is intended." Following that literally would
have flipped the gate to BLOCK eight hours ago.** *A discrepancy between a constant and its comment is
not always a typo in the constant — check which side is load-bearing before aligning them.*

### 🔴 The PDOK rule was `grep -rl api.pdok.nl` — it was MEASURING PROSE
**Two of three fleet findings were the OPPOSITE of a violation:**
- **procest `src/services/pdokService.js` IS the openconnector shim**
  (`generateUrl('/apps/openconnector/api/pdok')`). Its only match was **a docblock saying direct calls
  are not permitted — citing this rule by name.**
- **openregister `PdokGeocoder.php`** matched a **`const` it hands to OpenConnector's `CallService`**;
  it owns no HTTP client. **Now 0 findings, no longer blocking.**
❌ **I reported openregister's PdokGeocoder to Ruben as its "one real finding". It was a false
positive.** Only **procest `PdokLocatieserverService.php`** was real — `callDirect()` `fopen()`s the
endpoint by default.

### 🔴 The reroute CANNOT ship — proven against the live instance, not assumed
openconnector's PDOK adapter serves **2 of 4** routes: `suggest`/`free` **200**; `lookup/{id}` **500**;
`reverse` **500**; **`lookup?id=` — what procest's shim actually calls — 404.** Root cause:
`PdokConnector.php:574` does `$docs[0]['fetchedAt']` where `$docs` is `ObjectEntity[]` from OR's
`findAll()`. 🔑 **`suggest`/`free` are green only because they never reach that line.** ✅ openconnector#1197.
**Routing procest through the adapter today would swap a working call for a 500.**

### ⚠️ Rules 2–7 are FILENAME matchers that flag correct CONSUMERS — 4 repos failing on false evidence
docudesk's listener **subscribes to OR's own `ApprovalStep*Event`s**; zaakafhandelapp's controller
**reads OR's audit trail** and maps it to the ZGW shape; openconnector's `AuthorizationService` is
**inbound JWT/OAuth authn, not object RBAC**. ✅ .github#281. 🔑 **Deliberately NOT redesigned under a
four-day clock — "narrowing a matcher in a hurry is how a gate gets widened by accident."**

### ✅ The epoch moved, for the right reason
**2026-08-13 → 2026-10-03**, aligning with the ADR-051 capability epoch already in the same file, so
**ADR-022 now has ONE fleet enforcement date instead of two cliff edges.** 🔑 *"A gate must be
believable before it is made blocking"* — and the majority of its findings were matcher artefacts.
**Nothing waived per file, no threshold changed, no comment added to satisfy a matcher.**
Under the shipped script: **10 of 18 block, on 3 October.**

## 2026-08-09 — gates 1–11 audited (PR #275): FOUR gates could not catch their own defect

| gate | planted TP | result |
|---|---|---|
| **2 forbidden-patterns** | `var_dump ($x);` · `die;` · `exit;` | 🔴 **ALL THREE PASSED** — the gate had never caught the debug helpers it exists for |
| **7 no-admin-idor** | IDOR under a **fully-qualified** attribute | 🔴 **PASSED** |
| **10 initial-state** | two-step `getElementById`→`.dataset` | 🔴 **PASSED, then `na` over 4 REAL findings** |
| **11 admin-router** | doriath `/settings → AdminRoot` — the ADR-004 case it was written for | 🔴 **PASSED — DEAD** |
| **8 unsafe-auth-resolver** | tab-indented `catch(\Throwable){return null;}` | ⚠️ fired **by over-capture to EOF** — *"detection was luck"*, and the same over-capture flagged **correct fail-closed code** |
| **5 route-auth** | routed method, no attribute | ⚠️ fired, but **called a shipped file "NOT visible from this repository"** |

🔑🔥 **gate-8's green was worthless on any tab-indented repo** — it fired for the wrong reason, so a
pass proved nothing either way. ⚠️ **gate-5 punted to a package it was standing in**: in openregister,
which ships `lib/AppHost/Controller/GenericHealthController.php`, it said the attribute *"is NOT
visible from this repository"* — **two routed methods judged by nobody.** Same PSR-4-vs-DI path defect
as gate-30. 🔑 **A derived path is a guess; it needs a positive control.**

⚠️ 🔑🔥 **`na` IS NOT A SAFE DEFAULT.** gate-10 announced *"this repo ships no frontend"* over
nldesign's **`js/admin.js`, which reads `data-token-sets` off a server-rendered element — the doriath
defect, in an admin script.** Because **`na` removes a gate from coverage accounting, it LEFT THE
DENOMINATOR** rather than merely under-reporting. **Any gate whose surface is a hardcoded directory
needs the same check.**

### ❌ Three corrections to MY brief, all measured
1. **`_filter_preexisting` is called by gates 6, 7, 8 — NOT 5 and 9.** I told the band the opposite.
2. **#276 had already fixed its annotation-head blindness**, verified both directions on one fixture
   (`cdfbd7a` → gate-7 PASS with the finding in `.log.preexisting`; `34370f6` → FAIL) and pinned as ARM 4.
3. 🔴 **`.github#160`'s "gate-7 is ANTI-CORRELATED" DOES NOT REPRODUCE** — a leak FAILs and **all four
   correct-fix shapes PASS**. **I repeated that claim in ~8 briefs today.** It is false as stated.

### ⚠️ A security claim that CONTRADICTS an earlier live probe — unresolved
This band calls docudesk **`EmlPreviewController::preview` a genuine IDOR** (un-redacted EML by
caller-supplied `fileId`, no ownership check). ⚠️ **Earlier today the docudesk agent probed it live
with two users and found session-scoped resolution DENIES cross-user access** — `IRootFolder::getById()`
filters mount-cache hits against the current session's mounts. **Both can be partly right**: there is
**no ownership check**, and the protection is incidental. **Do not report this as an exploitable IDOR
until a two-user probe says otherwise.**

**Verdicts:** trust **1, 3, 4, 5, 6, 7, 9, 11**. Trust with a bound **2, 8, 10** — all text-shaped over
masked source, not parsers; **gate-10 deliberately UNDER-reports** (an identifier that is ever a
function parameter is dropped rather than guessed). ⚠️ **gate-4 is the only one never planted against**
— verified by reading plus a live `--locked` run, not by injecting a CVE.
✅ Mutation-checked against **whole pre-fix files** (19/2/2/3/1 failures). **Four repo shapes** used:
larpingapp (vue-router 3) · docudesk · scholiq (vue-router 4 + AppHost) · nldesign (no router), plus
openregister for the resolver.

## 2026-08-09 — gates 45–55 audited (PRs #280, #282). THREE could not fire on their own defect

| gate | planted TP | result |
|---|---|---|
| **47 security-change-has-tests** | `#[\OCP\…\NoAdminRequired]` added, no test | 🔴 **PASS** |
| **50 security-config-fail-mode** | unguarded read using `Application::APP_ID` | 🔴 **PASS** |
| **53 effective-manifest-crossref** | **larpingapp#286 reintroduced exactly** | 🔴 **PASS** |
| 45 prefers-reduced-motion | `transition:` with no reduce-media | 🔴 `na` on a templates-only repo |
| 52 custom-widget-ratchet | crash | ⚠️ **rendered as `FAIL — 1 finding`** |

### Three cross-cutting defects, none visible to a plant
1. **All 11 printed PASS on a README-only diff**, while the summary claimed **`53 of 53 applicable
   gates ran`** — **that line was false.**
2. **8 printed PASS with `python3` exiting 1** — **gate-46 did it over the 277 findings it had
   reported one run earlier.**
3. gate-45 was `.github#274` residue; **removing its name from ARM 4's skip list is the test.**

### 🔑🔥 Two self-corrections, both about HOW it measured
1. **Its first sweep compared VERDICTS, not counts** — so a **23 → 64 regression on softwarecatalog
   reached `main` as FAIL → FAIL**. ✅ #282: **47 of those were settings read-outs with nothing to
   guard.** 🔑 **FAIL → FAIL hides an arbitrary amount of regression. Compare COUNTS.**
2. **Its "7 reads across 5 repos" used a HAND-WRITTEN repo list that omitted pipelinq — which alone
   has 291.** pipelinq's entire gate-50 surface was invisible; it now reports **38**.
   🔑🔥 **A hand-written list is a silent filter. Enumerate, don't list.**

**Trust:** 46, 48, 49, 51, 54, 55 (each fails on its own textbook defect **in two repo shapes** and
returns to its prior verdict); 52's ratchet moves one way only.
🔴 **Do not trust:** **50** — still cannot see a read whose app id is a **plain variable** (stated and
pinned by arms C9/C10, **not silently enforced**). **53** — direction 1 stays **advisory for legacy
orphans**, so a *pre-existing* unreachable surface still reports PASS with a WARN; **only newly-orphaned
components block.** **47** — path-based classification unchanged and unaudited.

⚠️ **Deliberately reported and NOT gated**: `title == key` on schema properties — **148 occurrences, all
in softwarecatalog, all VNG-standardised element names.** Renaming them would be a conformance break.

⚠️ **An inconsistency left for the 34–44 owner**: gate-45 now answers an empty scope with **`na`**,
gate-40 with **PASS** (a deliberate #272 choice). Both are expressible now that the invariant
discriminates on the *reason* — **the family should pick one.**

## 2026-08-09 — gates 12–22 audited (PR #277). 🔴 gate-20 HAD NEVER FIRED IN ANY REPO, EVER.

Package `ff8869d`. Shapes used: **openregister** (hand-declared `routes.php`), **shillinq** (ADR-040
`Routes::standard()` adopter), **pipelinq**, an nldesign-shaped fixture, and a **DI-bound controller**
fixture.

### 🔑🔥🔥 gate-20 or-objectservice-api: never once fired since it was written
**Its pattern starts with `->`, which grep parses as OPTIONS** (exit 2) — and **`2>/dev/null || true`
ate both the message and the status.** So it matched nothing, forever, and printed PASS.
⚠️ **Fixing the grep alone would have produced 19 FALSE findings**, so the receiver is now part of the
pattern. That leaves **exactly one real finding fleet-wide**: shillinq's `BookingNotificationController`
calls **`ObjectService::findObject()`, which does not exist — inside its non-admin authorisation
guard.** 🔑 *A leading `-` in a grep pattern is an argument, not a needle; and `|| true` on the same
line destroys the only evidence that it was.*

### Others that could not fire on their own defect
- **gate-17 redundant-controller — PASS** on a literal `return new JSONResponse($this->objectService->findAll([]))`. Two causes fixed.
- **gate-14 failed 2 of 4 plants**: `settings#update` on an **AppHost adopter**, and a **DI-bound `AppHost\Controller\GenericHealth`** (the PSR-4-vs-DI path defect again). ✅ **#265 closed.**
- **gate-16 failed on DELETING an `@spec` tag** (it caught an untagged method, but not a removal).
- **gate-15/16/18/19 printed PASS with a crashed checker**; **gate-22's ajv non-determinism** fixed.
- **gates 12/13** reported `na` on a zero-`.vue` `src/` — `.github#274` residue.

**Trust now:** 12, 13, 14, 15, 16, 18, 19, 20, 21, 22 — each fired on a plant, named it, returned to
its prior verdict, and has a mutation-checked regression test.
🔴 **Not yet fully trusted: gate-17** — its receiver regex matches **any** `$this->*Service->`, so its
precision rests on the CRUD-name filter alone; **0 findings across three real repos is consistent with
either correctness or remaining narrowness.**
⚠️ **gate-19 has `.github#283` open against its HELPER by another session**; this band's change is in
the **runner**. Independent, but **the combined behaviour is unmeasured.**

### 🔑🔥 Two process findings worth more than the fixes
1. **`test_gate_route_registration.sh` HARDCODED its runner**, so `HYDRA_GATES_RUNNER_UNDER_TEST`
   silently kept testing the **fixed** code — **a mutation check that could not fail.** Its first
   attempt came back all-green and had to be redone. 🔑 *A test harness that ignores the
   system-under-test parameter is the purest form of the defect this programme exists to remove.*
2. **A CI failure it chased as a gate defect was a STALE TEST PREMISE** — #276 had added `.vue` files
   to a fixture whose assertion claimed it had none. 🔑 *With eight package merges in a day, a failing
   assertion may be describing a world that no longer exists.*

## ✅ gate-47: a pathspec applied BEFORE rename detection made a `git mv` a security change

pipelinq, 2026-08-11. gate-47 ran `git diff -U0 -- <destination>`. **A pathspec is
applied before rename detection**, so the source side vanishes and git reports a
100%-similarity `git mv` as `new file mode` with **230 added lines**. The file
contains `requesttoken`, so it classified as a security change — on a diff of
`0 insertions(+), 0 deletions(-)`. Fixed in **.github#336** (read the rename map
unscoped, pass both spellings) — MERGED.

⚠️ The gate's documented opt-out is a **PR-body** marker, so it cleared the PR
run and could do nothing for the **push** run. **An escape hatch that only
exists on one event type is not an escape hatch.**

## ⚠️ CONTRADICTION TO RESOLVE: does archiving a change break gate-46?

Two agents, same gate, opposite claims — one is wrong:
- **pipelinq**: the resolver **FOLLOWS archived dirs**, which is why **2246** tags
  naming `openspec/changes/…` produced only **10** findings (all anchor
  failures, not file failures).
- **openconnector**: ~**900** such tags across `lib/`/`src/`/`tests/` (52 change
  dirs; 73 in `openconnector-flow-nodes` alone) — claims gate-46 passes *only
  because those dirs still exist* and **"archiving turns it red en masse."**

🔑 Probable reconciliation: archiving preserves **file** resolution but promotion
**rewords headings**, so the **anchors** die. That predicts a partial, not
en-masse, failure. **Test it before believing either**: archive one change dir in
a scratch branch and count.

## 🔥🔥🔥 gate-4 composer-audit had NEVER audited ANYTHING — `.gitignore` hid the lock

zaakafhandelapp, 2026-08-11. `.gitignore:6` was `/composer.lock`, so gate-4
reported `audit COULD NOT RUN (no installed packages and no lock to audit)` —
**a wiring gap wearing the costume of a finding.** No CVE check had ever run in
that repo, and every CI job resolved its own dependency set.

🔑🔥 **Proven in THREE states, not two** — this is the pattern to copy for any
"the check now runs" claim:
| lock absent | `audited NOTHING` |
| lock present | **PASS** |
| lock present + `php_codesniffer` pinned to vulnerable `3.13.5` | **FAIL naming CVE-2026-67434** |
The third row is the planted true positive; PASS alone would not have
distinguished "clean" from "still not looking". Incidental confirmation:
`roave/security-advisories` **refused to resolve** the vulnerable version until
its policy was lifted — independent evidence that guard is live.

Result: zaakafhandelapp non-coverage **8 → 4** (gate-4, 40, 43, 58 fixed).
softwarecatalog independently confirmed at **ZERO**.

## 🔑🔥 gate-57's verb list makes the WRITER invisible while flagging the ERASER

`WRITE_VERB_PREFIXES` contains **`clear` but not `register`**. So
`ConflictOfInterestService::clearConflict` is flagged while `registerConflict` —
**the actual writer, equally orphaned** — is invisible. *"I'd be removing the
eraser and leaving the writer."*
🔑 **A gate's verb/prefix list is a scope decision.** Check what it CANNOT see
before treating its finding set as the whole picture.

⚠️ **Correctly refused BOTH moves** on that finding, and said why:
- **Not deletable** — the capability is required by the **canonical** spec, and
  `checkConflict()` consults `$registered[$zaakId]` **first, ahead of every
  automatic path**. Deleting the clear half leaves a **one-way latch on a
  fail-closed authz check.**
- **Not wirable** — `$registered` is a `private array` on a per-request service,
  persisted nowhere. A clear endpoint would 200 forever and change nothing:
  **gate green over a 100% dead capability**, the exact failure the gate exists
  to catch.
- 🔴 **Phantom-ticked task on an AUTHORIZATION path**: the archived `tasks.md`
  ticks it complete citing `registerManualConflict`, **a method that does not
  exist**. `git log -S` shows one commit ever, introducing them with their tests
  and no production caller. The canonical scenario is **unimplemented in
  production while marked done**.

## 🔴🔥🔥🔥 gate-57's caller index is NAME-BASED — it errs in BOTH directions

procest, 2026-08-11. Three separate name-collision failures in one night:
1. A triage reported 12-of-17 orphans as "has a consumer" because the grep matched
   `ChecklistService` as a **substring of `InspectionChecklistService`**. Real
   split 14/3.
2. I briefed an agent that `ComplaintHearingController` injects
   `Service\Bezwaar\HearingService`. **It injects
   `OCA\Procest\Service\HearingService` — a DIFFERENT class with the same short
   name.** In fact **no controller anywhere injects anything from
   `lib/Service/Bezwaar/`**; the namespace has two entry points, both listeners.
3. `Bezwaar\DecisionService` (`draft`/`publish`/`applyToBezwaar`) has **zero
   consumers and gate-57 does not flag it**, because `->publish(` occurs on four
   unrelated services.

🔑🔥 **So gate-57 both OVER-reports (flags a live method whose namesake is dead)
and UNDER-reports (misses a dead method whose namesake is live).** Any "N of M
orphans have a consumer" triage built on it is unreliable until each is confirmed
by **FQCN / `use` statement / constructor property**, never by short name.
⚠️ Combined with its **verb-prefix scope** (`clear` yes, `register` no), the
finding set is not the capability set.

✅ **Two correct refusals worth copying.** `recordCouncilDeviation` was wired into
an existing **listener, not an endpoint** — as a POST it would let any
authenticated user **forge an Archiefwet-1995 audit entry from three unvalidated
strings**, and it is not a user action. And `recordJudgment` was left unresolved
because the manifest already ships a live `beroep-judgment` widget editing
**exactly and only** those three fields, with the **identical 7-value enum** — so
wiring it manufactures the gate-17 redundant-controller shape.
🔑 The real question ("is beroep a domain API or manifest CRUD?") governs several
findings at once — **one finding is the wrong place to settle it.**

⚠️ **Baseline numbers must be measured, not inherited**: `git stash push -u` →
run → `pop` in the agent's OWN worktree gave phpcs **502** and phpunit **1742**;
a sibling PR's quoted "721" and "1746" **do not reproduce**.

## 🏁🔥🔥 portaliq: FIRST app to ALL 58 APPLICABLE GATES GREEN (and all 58 RAN)

2026-08-11, PR #94, verified by a **post-merge `workflow_dispatch`** — not a PR
run. gate-19 **39 → 0**, gate-26 **1 → 0**, closed by **10 real e2e tests that
ran and passed in CI**.
🔑🔥 **The proof the gate reads TESTS and not annotations**: removing the new
spec file put gate-19 back to exactly **15** — the number of scenarios those
tests anchor — and deleting one anchor gave exactly **1**.
⚠️ **PR-scope runs are diff-scoped**: launchpad#90 reports "ALL 27 APPLICABLE
GATES GREEN", not 58. **Only a post-merge dispatch is the honest verdict.**
✅ The agent wrote **7 extra PHPUnit tests because three exclusion reasons it was
about to write named tests that DID NOT EXIST** — catching itself mid-authoring
of false waivers.

## 🔴🔥🔥🔥 gate-19 COUNTS A FILE-LEVEL `@e2e` TAG AS COVERAGE WITHOUT CHECKING ANY TEST

Filed **.github#343**, proven not asserted. `_ref_is_live()` **returns `True`
unconditionally** when no declaration owns the tag — so a **file-level** `@e2e`
tag is credited as live coverage with **nothing behind it**.

On launchpad this produced **6 false coverage claims across two files.** 🔑🔥
**They only surfaced because those files happened to be excluded from the running
Playwright config — had they been in it, gate-19 would have reported PASS on six
scenarios backed by no test at all.**

🔑🔥 **So gate-19 is unreliable in BOTH directions**: false *waivers* suppress
real findings (~37-59% false, see
[[an-exemptions-reason-is-a-testable-claim]]), and file-level tags
**manufacture coverage that does not exist**. Its FAIL count is neither a floor
nor a ceiling until both are audited.

## 🔴🔥🔥 gate-49 is satisfied by a `@throws` DOCBLOCK ALONE

Proven by planting: try/catch deleted, tag left → **still `PASS`**. The agent
therefore **removed all 30 `@throws` tags it had added**, so the gate passes on
**code only**. 🔑🔥 **A gate an annotation can satisfy will eventually be
satisfied by annotations.** Fix the code and delete the tag.
Two live defects surfaced en route: `TakenController::update()` dereferenced
`$oldObject->jsonSerialize()` with **no null check — a fatal `Error` on an
unknown id** — and seven `destroy()` methods returned **bare integers**. Coverage
**29.56% → 37.41%**.

## ⚠️ gate-63 / ADR-079 D1 now blocks TWO apps
decidesk and zaakafhandelapp both ship a `type:settings` page duplicating the
admin-framework surface. In zaakafhandelapp it is literally the **same
component** the framework already mounts. **Deleting it closes gate-52 and
gate-63 together** — but it is a product decision, and gate-63 is diff-scoped, so
it now blocks every PR touching `src/manifest.json` in both repos.

## 🔑🔥 gate-33's fleet-wide "core violations" excuse is NOW TESTABLE — docudesk proved it

Several apps (openconnector, zaakafhandelapp, ~11 callers) leave `enable-axe`
unset with the recorded reason *"vanilla NC34 core routes report serious/critical
violations that DOM scoping does not remove."* That was **never a surface
absence — it is a recorded CHOICE**, so runtime a11y (contrast, landmarks, ARIA
validity, live regions) is enforced **nowhere** in those repos.

🔑🔥 **The reason is now falsifiable, because docudesk turned it on and passed**
(.github#338 fixed the runner, which had **never resolved `@playwright/test` in
any repo**). docudesk shipped a **scope control** proving DOM scoping works —
*inside probe reported, outside probe not* — and its own DOM had **zero
violations**. So the exemption was **doubly expired** there.
🔑 **Next session: re-test that reason per app rather than inheriting it.** It is
a state-of-the-world claim, which is the family that rots.

⚠️ zaakafhandelapp census on merged `development`: **50 PASS / 10 NOT APPLICABLE
/ 4 FAIL**. Nine of the ten NA are genuine — absent surfaces, or gates 29/47/48/61
which are **intrinsically diff-scoped and only run on a PR**. **NA is not a pass;
count it separately.**

## 🔴🔥🔥🔥 gate-63 D1 IS SATISFIABLE BY A RENAME — and the gate cannot tell

`check_store_and_settings_surface.py` D1 fires only when a `type:"settings"`
page's **`id` or `title`** is in `RESERVED_SETTINGS_NAMES = {"settings",
"appsettings", "app settings"}`. **So renaming the page turns the gate GREEN
while leaving the duplicate settings surface exactly where it is.**
🔴 **ADR-079 D1 asks for the page to be DELETED.** In zaakafhandelapp — where it
is literally **the same component the admin framework already mounts** — a rename
would be the worst possible outcome: the finding disappears and the duplication
ships. **Any brief that sends an agent at D1 must say "delete, never rename".**

**D4 is separable and is ONE STRING**: a *menu entry* whose `section=="settings"`
and whose **label** is reserved. Renaming that label clears D4 without touching
the page or D1. ⚠️ But **gate-63 then goes 2 → 1, not green** — only D1 unblocks
manifest changes. ⚠️ A second D4 branch reads `menu-layout.json`'s
`settingsSection` and checks the **entry id**; decidesk's (`SettingsMenu`) does
not fire, but **check zaakafhandelapp** — if its entry id is literally
`Settings`, that repo has a second D4 finding.

## ✅ "Anchor existing truth" paid off — a COVERED screen counted as uncovered

decidesk `UserSettings.vue` was **already driven by a passing browser test**
(`user-settings.spec.ts:289` navigates and asserts the component's own body).
**gate-26 matches on the literal token `\bUserSettings\b`, and every mention in
that file was the kebab-case ROUTE** — so a screen with a running test was
reported uncovered. Fixed by **writing the component name where the test already
was**; no new test, no `@visual exclude`.
🔑 Planted TP proved the two remedies independent: moving the *new* spec aside
gives `FAIL — 4` with UserSettings **staying closed**.

⚠️ Four `*Integrations.vue` screens by contrast were genuinely undriven — the
spec navigated there but asserted only on the **shared sidebar**, so all four
could render an **empty shell and stay green**. 🔑 Navigating is not asserting.

## ⚠️ CORRECTION to my "0 of 11 emergency-access waivers survive"
Overstated. Those waivers are **compound**: the substantive half is **TRUE** —
`EmergencyAccessServiceTest` has **17 methods** covering designate / request /
decline / approve-by-timeout, the release gate with wrong-state and wrong-caller
refusals, and the no-secret-material audit invariant, and **all three named
listener methods are exercised.** ✅ Your sharpened rule again: **specific
`Class::method` reasons survived.**
**What was false in all ten was the trailing excuse** — *"the worktree is not
deployed and deploying to the shared dev instance is prohibited"* — when the
Playwright job **provisions its own NC32 and already passes**.
✅ Correct remedy applied: **keep the true grounds, replace the dead excuse with
an explicit "the DOM flow is genuinely uncovered, not excluded"** — so the next
reader inherits accurate debt rather than a false all-clear.
🔑 **Report a compound waiver clause-by-clause; "all false" hides which half held.**

✅ Instinct worth copying: emergency-access has 22 scenarios — **11 waived, 11
gate-flagged, no overlap**. The agent verified the reconciliation *because*
"an 11/11 coincidence is exactly what a parsing failure would look like."

## ✅ gate-33 PASSES in CI — and CI is AUTHORITATIVE for it
zaakafhandelapp merged with `axe self-test OK: rule=button-name impact=critical`,
`passes=14 violations=0`, and a **scope control** (inside probe reported, outside
not). ⚠️ **The local suite still reports gate-33 NA, because the axe report is a
CI artifact.** 🔑 For this gate, a local NA means nothing — read CI.
Census: **52 PASS · 9 NA · 3 FAIL** counting CI's real gate-33 verdict.

## 🔑🔥🔥 A waiver whose own REASON names the correct fix is an ADMISSION
An agent waived all 24 gate-26 findings with `@visual exclude` whose reason read
**"Correct fix is deletion."** The coordinator replaced it with the deletion.
🔑🔥 **Dead code is TRANSITIVE**: removing the 24 orphaned **8 more** reachable
only through them — the fixpoint was **32 files**, and the gate went 24 → **8**,
not 24 → 0. **Iterate to a fixpoint before quoting a post-fix number.**
✅ Kept the one genuinely good thing in the agent's work: a real e2e for the only
manifest detail page with no test.

## 🔴🔥🔥🔥 gate-19 records `@e2e foo::bar exclude <reason>` as POSITIVE COVERAGE (.github#345)

`_E2E_SHORT_RE` **stops at the slug** — everything after it, including the word
`exclude` and the whole reason, is trailing text the regex never reaches. **The
author wrote "this is excluded, here is why"; the gate heard "this has a test."**
Evidence: `contract-renewal-tracking` has **22 scenarios**, gate-19 flags **2** —
so 20 count as covered, and **15 of those were explicitly marked excluded.**
**60% of pipelinq's 25 inline references take that form.**

🔑🔥🔥 **Compounds with .github#343** (a file-level tag is credited without
checking any test body). Together: **"has a test" and "somebody typed its name"
are currently indistinguishable.** Any *"N of M already carry `@e2e`"* baseline
is overstated by an unknown amount.

## 🏁🔥🔥🔥 WHY COVERAGE GATES EARN THEIR KEEP: 3 screens were DEAD CODE, not undocumented

decidesk gate-26. Writing tests for 4 flagged screens, **3 failed** —
`[data-testid=…] not found`:

For a page declared **`type: "detail"`**, `CnPageRenderer` mounts `CnDetailPage`
**generically and never resolves a `component`**. Two of the three **already
declared `"component": "..."`** — the key was **silently ignored because of the
type**. `MeetingIntegrations` had a second independent reason: **never imported
into `src/registry.js` at all.**

🔑🔥 So three `.vue` files — **each whose own docblock says "routed from the
manifest at /…/integrations"** — were **dead code**, and those routes quietly
served **a generic detail page instead of the intended surface.** The only one
that passed was the single page declared `type: "custom"`.

⚠️ **decidesk had hit this exact defect before.** The registry comment beside the
passing screen records it verbatim: *"nothing registered it — resolution fell
through and the page rendered NOTHING."* That one was caught. **These three were
not, because nothing ever opened them — precisely the state in which this bug
survives.**

🔑🔥🔥 **THE GENERALISATION: a coverage gate firing on a screen is evidence that
screen may not work.** "Untested" and "unrendered" look identical from outside.
gate-26's finding was never "these lack a baseline" — it was **"no test has ever
rendered these"**, and that was load-bearing.

📊 Tally of those 5 gate-26 findings: **2 real product defects · 1 real coverage
the matcher could not see (kebab-case route vs `\bComponentName\b`) · the rest
documentation.** Nobody predicted that split — including me, twice.

## 🔴🔥🔥 A DANGLING `@e2e` ANCHOR IS SILENT — gate-19 never reports the tag, only the scenario

openconnector: `mapping-and-search.spec.ts` was tagged `…-creation-surface`; the
spec heading is *"…creation **modal**"*. The anchor **resolved to nothing**, so
the scenario counted **uncovered while a running, passing test sat directly
beneath the tag.**
🔑🔥 **gate-19 reports the scenario as missing; it never reports the tag as
dangling.** A one-word slug drift is indistinguishable from having written no
test at all. Add to the list with #343 (file-level tag credited unchecked) and
#345 (`exclude` read as positive coverage).
✅ Result: **360 → 349 with ZERO new e2e tests** — eleven scenarios were already
proved by CI-running tests carrying no valid anchor. Four further candidates were
**deliberately left visible with reasons** rather than stretched.

## 🔥🔥 `xml-response` — a waiver false TWICE over
`tests/Http/XMLResponseTest.php` **declares its own copy of `XMLResponse` and
asserts against the copy** — *and* `tests/Http` is in **no `<testsuite>`**, so it
never ran at all. 13 scenarios rested on it. Replaced with 18 real tests driven
through the public surface.
🔑 **A test asserting against a local copy of the class it names is testing
nothing**, and a directory outside the testsuite is a second, invisible way to
achieve the same.

## ⚠️🔥🔥 DO NOT EXTRAPOLATE ONE APP'S WAIVER-FALSITY RATE ONTO ANOTHER
docudesk measured **~20% correct when pathless**; applying that to openconnector's
506 pathless markers would imply ~455 false scenarios — **but openconnector's own
sample (36 markers, 10 false) gives a materially lower rate.**
🔑🔥 The agent named the failure mode exactly: *"extrapolating another app's rate
onto this one is exactly the move that made the `ARInvoice.customerId` error."*
**Each app needs its own census.** I had been quoting a fleet-wide "37–59% false"
as if it were one number.

📊 openconnector triage: **524 `@e2e exclude` markers — 18 path-bearing, 506
pathless (96.6%). 37 whole-spec markers waive 592 scenarios (49% of ALL
exclusions), and 35 of those (569 scenarios) are pathless.** One line waives an
entire spec — **that is where the leverage is.**

✅ gate-33 falsified for openconnector too, verified as a REAL verdict: the
Playwright producer job succeeded, no `axe report was REJECTED` / `NO axe report
reached this job` annotation, the withheld-flag warning did not fire.
**`enable-axe: true` can go on today.**

## ⚠️🔴 CORRECTION to "3 screens were dead code" — the SCREENS WORK; the FILES are dead

I reported this as the finding justifying the coverage programme. **Half of it
was wrong, and the wrong half was mine to check.**

The discriminator is **`config.widgets`, NOT `type`**:

| page | type | widgets | what renders |
|---|---|---:|---|
| MotionIntegrations | custom | 0 | the `.vue` file |
| MeetingIntegrations | detail | 4 | the widget grid |
| DecisionIntegrations | detail | 3 | the widget grid |
| AgendaItemIntegrations | detail | 3 | the widget grid |

**A page declaring `config.widgets` is composed declaratively** — `CnPageRenderer`
lays out the grid and **never mounts the `.vue`** — and that holds for `type:
custom` too, which is exactly why flipping `detail → custom` changed nothing
(CI returned the identical three failures; reverted).

✅ **Still true and still worth acting on**: those three `.vue` files are **dead
code** — nothing mounts them, one is not even imported into `registry.js`, and
each docblock still claims *"routed from the manifest"*. **Filed, not deleted** —
three components is not a call to make alone.
🔴 **No longer true**: that the routes served "a generic detail page instead of
the intended surface". **The screens work.** They are simply not served by the
file they are named after.

🔑🔥 **THE CAUSE OF MY ERROR: a correlation with n=1.** The one passing page was
the one `custom` page, so `type` was taken as the mechanism — **while the
`config.widgets` data was already in hand**, printed during unrelated work and
never checked against the hypothesis.
🔑🔥 The agent's own tally, which I should have applied to my relay: **"two of my
three confident root causes on this branch were wrong — all three came from
reading an instrument I hadn't verified was the one CI uses."**
🔑 The replacement spec asserts **what each route actually renders**, with both
arms able to fail: a component testid on a widget page **can never pass**, and
"the route loaded" **can never fail**.

## 🔴🔥🔥🔥 gate-26 IS SATISFIED BY A COMMENT — a token match standing in for a test

decidesk. A spec file's **header listed four component paths as documentation**.
gate-26 matches a page component to its coverage on the **bare PascalCase token
anywhere in the e2e corpus** — so **three screens no test touches were reported
as COVERED, by prose.** Measured both ways:
```
file present:      [gate-26] visual-coverage: PASS
file moved aside:  [gate-26] FAIL — 4
```
With the names written nowhere, it now reports `FAIL — 3`, which is true.

🔑🔥🔥 **GENERALISATION: when a gate matches on a TOKEN rather than on a TEST, a
comment can satisfy it.** Same shape as .github#343/#345 (gate-19) and the
dangling-anchor defect — **four instances now, one family.**
🔑🔥🔥 **THE CONTROL: anything that closes a finding must be re-measured with the
REMEDY REMOVED**, or the check is measuring the wrong thing. It was nearly
skipped here; it is what caught this. (The tell was gate-26 reporting **PASS
after three of four tests had been deleted**.)

## Moved from MEMORY.md 2026-09-11 (router over budget)

- 🔴🔥**A FORMAT EXAMPLE IN A DOCBLOCK IS SCANNED AS A REAL CITATION**: 6 of gate-46's 15 findings were `#<scenario-slug>` in a TAG CONVENTION block, red on `development` itself → [example-as-citation](reference_a-format-example-in-a-docblock-is-scanned-as-a-real-citation.md). 🔑backticks defeat the regex; a prose period ends the path too.
- 🔴🔥**CI RESOLVES hydra-gates AT `@main`, NOT THE VENDORED TAG** → [gates-at-main](reference_ci-resolves-hydra-gates-at-main-not-the-vendored-tag.md). 🔑COMPARE THE GATE COUNTS: local 76 vs CI 83 meant a gate was ABSENT locally.

## gate-16 cannot see a `@spec` above a MULTI-LINE PHP attribute (2026-09-20, pipelinq)

gate-16 (spec-coverage) locates a declaration's docblock by walking UP from the
declaration and skipping lines that start with `#[` or `]`. A multi-line PHP attribute
ends on **`)]`**, which matches neither, so the walk STOPS there and every `@spec` tag
above it is invisible. The gate then reports the method as untagged.

Found on three `#[McpTool]` attributes in pipelinq. All three already carried a correct
`@spec`; the gate could not see any of them.

The lane's workaround was to put the **attribute above the docblock**, with a comment at
each site saying why. Single-lining the attribute would be tidier but ran ~370 chars
against a 150-char phpcs budget, so the two gates disagree. It verified the attribute
still binds (21 tests pass).

🔑 **This is a FALSE POSITIVE, so it costs code changes rather than hiding debt** — but
it is still the gate being wrong, and the fix belongs in the walker (accept `)]` as a
continuation), not in every app's source order. Expect it anywhere a multi-line
attribute sits above a tagged method: `#[McpTool]`, and likely NC's route attributes.

Same session, same repo, also worth knowing: **`check:schema-l10n`'s baseline can go
DOWN**. pipelinq translated all 2,111 uncovered strings rather than the 208 needed to
clear its ratchet, and lowered the baseline 1903 → 0, following dossiq's 2,969 → 0. A
baseline that only ever rises is how debt becomes permanent.

## gate-46: its helper ALWAYS returns 0, and the VENDORED copy cannot see `@e2e` (2026-09-20)

Two separate defects in the same gate, both verified by reading
`vendor/conduction/hydra-gates/hydra-gates/scripts/lib/check_spec_anchors.py` in dossiq.

**1. The exit code is always 0, findings or not.** `main()` appends every finding to a
log file and ends `return 0`. The runner decides pass/fail by **counting lines in that
log**. So anyone verifying this gate the normal way — `run it; echo $?` — gets a green
no matter what it found. This is the purest form of the family: the instrument reports
success by construction.

🔑 For gate-46 specifically, **read the log, not the exit code**. And note the runner's
own verdict line says "Exit code is the failure COUNT, not a boolean", which is true of
the RUNNER and false of this helper — two different numbers, easy to conflate.

**2. The vendored v1.16.1 helper contains ZERO occurrences of `@e2e`** (14 of `@spec`).
CI does not use it: the shared workflow defaults `hydra-gates-ref` to `main`, and a CI
gate-46 run the same night reported `13 unresolved finding(s) (5 @spec, 8 @e2e)`.

So a lane that verifies locally against `vendor/` gets a confident green on `@e2e` tags
that CI will then reject — and one lane concluded from the vendored copy that "gate 46
does not read `@e2e` at all", which is true of what it ran and false of what judges it.
It had to resolve its 11 `@e2e` tags by hand.

🔑 **Local gate verification must use hydra-gates `main`, not `vendor/`.** Same lesson as
[[gh-api-contents-reads-the-default-branch-which-is-months-stale]]: the copy
you can reach is not the copy that decides.

**Controls that make a zero mean something here**, both used successfully: point a
`@spec` at a nonexistent file and confirm it is reported; point an `@e2e` fragment at a
missing heading and confirm the same. If control B produces nothing, you are running a
helper that cannot see `@e2e`.

## Archiving a change breaks its tags, and gate-46 is NOT the gate that catches it (2026-09-20)

I told four lanes "archiving MOVES the directory and breaks every `@spec`/`@e2e` tag
naming it — repoint them and re-run gate 46". **The second half was wrong**, and a lane
proved it with a planted control: of three deliberate breaks in one file, the bogus
anchor and the missing file were reported and **the stale archived path was not**.

Verified in `check_spec_anchors.py`: `resolve()` carries a tag from
`openspec/changes/<slug>/` to `openspec/changes/archive/<date>-<slug>/` **on purpose**,
via `build_archive_index`, and its docstring says it covers "both the archive move and
the promotion that follows it". So gate-46 answers the same zero before and after you
repoint. Repointing is a project rule with **no mechanical enforcement**.

🔑 **Gate 19 (`e2e-coverage`) is what actually bites**, and only once the requirements
reach `openspec/specs/`: promoting them makes gate 19 read their scenarios.

🔴 **And the two gates want OPPOSITE anchor spellings.** Gate-46 resolves a GitHub
anchor, so `#### Scenario CT-15a: Tab layout` is `#scenario-ct-15a-tab-layout` — one
lane fixed five tags by ADDING that prefix. Gate-19 computes a **prefix-free slug**, so
another lane found five scenarios reading as uncovered *because* the tags carried
`#scenario-`, and fixed them by REMOVING it. Both lanes were right about their own gate.
Repo-wide the convention is already split: **339 bare vs 109 prefixed**, and **120
`#scenario-`-prefixed `@e2e` tags** still carry the gate-19 defect — each becomes an
uncovered scenario the moment its spec is touched.

🔑 So before "fixing" an anchor, know **which gate you are satisfying**, and measure
gate-19 as a delta: run it on `origin/development` via `git archive` into a temp tree,
run it on your branch, and compare the SETS. One lane did exactly that: 1301 baseline,
1306 on its branch, 1301 after, empty set difference. A raw count would not have
separated its five from the 1301 inherited.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (26)

- [[a-dangling-spec-anchor-usually-lives-in-an-open-change]]: gate-46 unresolved @spec/@e2e anchors almost never mean missing spec text: the scenario exists in an open OpenSpec change and the tag points at the published spec, where a change's text only lands on archive
- [[a-deploy-guard-grepping-a-dev-url-matched-tutorial-text]]: A conduction.nl deploy guard that failed on any localhost:8080 in the bundle would have blocked every deploy, because 19 bundle files carry that string in academy tutorials; match the config key and prove the guard both ways
- [[a-format-example-in-a-docblock-is-scanned-as-a-real-citation]]: gate-46 failed on openregister development itself for months; 6 of its 15 findings were TAG CONVENTION examples using placeholder text, and the vendored gate could not see any of it
- [[a-gate-that-cries-wolf-gets-its-silences-believed]]: 2026-08-11 — gate-7 accepted a 401 authentication check as an authorisation guard and reported 0 in all 18 apps, hiding 167 hand-read IDORs; plus the lint convention that manufactured a two-month money outage
- [[a-gate-that-supplies-the-condition-it-tests]]: hrmq's widget-key gate passed green in CI while two widget keys resolved to nothing in the running app — its probe imported the self-registration module by path, supplying the very side effect the app was missing
- [[a-review-filter-keyed-on-words-misses-refactors-of-access-code]]: A hold-for-review filter that greps diffs for access words (_rbac, hasPermission) lets refactors of access code through unreviewed; key it on the author's own [access] label and on access paths, and fail closed when the PR cannot be read
- [[a-wrong-measurement-is-worse-than-a-short-exemption-list]]: ADR-114 told gates to measure an exemption rather than name apps; every reading of the measurement excused the wrong app
- [[an-exclusion-can-hide-a-feature-that-was-never-built]]: 26 of 39 fleet exclusions cite a PHPUnit class whose IMPLEMENTATION is also absent, so the scenario is not untested, it is unbuilt.
- [[an-exemptions-reason-is-a-testable-claim]]: Every waiver/allowlist reason names a condition — test that condition. 8 selectors excused 'for older Nextcloud releases' were dead on the OLDEST supported server, and CI had been running there all along.
- [[architecture-tests-in-check-strict-count-swallowing-catches-and-read-group-constants]]: dossiq's check:strict has two architecture tests that fail on innocent code: ServiceCatchReturnsNullTest caps swallowing catches in lib/Service (251, only goes down) and AccessControlGroupsAreProvisionedTest treats any `*GROUP*` constant as a list of group ids.
- [[check-l10n-js-cannot-see-a-php-or-schema-string-missing-from-every-catalogue]]: Every vendored check-l10n.js computes missing strings only from t() calls in src/, so a PHP or schema string absent from every catalogue never shows; hydra gate 117 replaced it (Sep 2026)
- [[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]]: the shared workflow defaults hydra-gates-ref to @main, so a locally-vendored tag can pass a gate that CI fails, and vice versa
- [[gate-101-pairs-a-register-without-a-schemas-list-with-every-schema-in-its-file]]: Hydra gate-101 (demo-data-coverage) pairs a register block that has no schemas list with every schema block in the same register.d file, so mixing register-level authorization blocks and schema blocks in one fragment fails 36 schemas that are not even on that register
- [[gate-102-manifest-l10n-coverage-reads-source-label-field-paths-as-copy]]: check_manifest_l10n_coverage.py (gate 102) reported a toggle-table's `source.label: 'title'` as missing user-facing text, and still flags single-brace placeholders.
- [[gate-119-allowlist-entries-match-case-insensitively-in-every-app]]: In hydra gate 119 (procedure-code ratchet) allowlist paths match case-insensitively and across all apps, and directory names count too, so excusing one app's file can excuse another's
- [[gate-19-count-returned-as-exit-status]]: gate-19 returned its finding count as a process exit status — a byte — so 266 findings reported as 10 and 256 would have reported PASS
- [[gate-23-audit-trail-check-fails-at-random-under-pipefail]]: Hydra gate 23's audit-trail check runs _code_lines | grep -q under pipefail, so it fails about one run in four on compliant code (SIGPIPE race, Oct 2026)
- [[gate-23-exceptions-are-adrs-that-name-their-rules]]: Hydra gate 23 (or-abstraction) accepts an exception only as an ADR that declares which rule numbers it covers and a sunset; suppression is per rule, and rules 4 and 5 match on file name
- [[gate-25-counts-a-touched-controller-method-as-a-new-endpoint]]: Hydra gate-25 (contract-coverage) flagged two keepiq team-folder endpoints as new on a PR that left routes.php unchanged, because the PR edited those controller methods; it also reports EMPTY SCOPE when no controller changed.
- [[gate-66-reads-a-rethrowing-catch-as-an-unconditional-dependency]]: Hydra gate-66 (openregister-dependency-shape, ADR-083) fails a container lookup behind a catch that rethrows; it accepts an isInstalled('openregister')-style guard or a catch that degrades, and it is file scoped so one guard per file clears every lookup
- [[gate-9-admin-rule-never-matched-a-real-guard]]: Gate-9's admin rule used [^)]* so it never matched isAdmin($uid) === false — 25 attribute-vs-body mismatches across 10 repos were invisible while every run said PASS
- [[gate7-sees-guards-only-through-a-typed-collaborator]]: Gate 7 resolves a delegated guard only through a typed constructor collaborator one level deep: moving HumaniqRoles into a DI bundle ($this->caller->roles) made it report guarded methods as unguarded.
- [[hydra-gates-validate-manifests-against-their-own-schema-copy]]: Gates 22 and 53 validate an app manifest against the copy of app-manifest-v2.schema.json vendored in hydra-gates, not the app's installed nextcloud-vue; a library schema change without a version bump leaves that copy stale and turns every adopter red
- [[spec-tags-are-checked-for-existence-not-for-a-resolvable-target]]: The @spec traceability sniff (phpcs SpecTag, gate-16) only checks that a tag exists, never that its path resolves; ~300 inherited hermiq tags point at archived openspec/changes paths, and phpcs exits 0 on the warnings
- [[the-merge-gate-had-four-permissive-defects]]: The parity tool that authorised 58+ fleet merges was wrong in four independent ways, every one of them permissive — and the fix for 'a check that did not run looks like one that passed' was itself a check that could not run
- [[two-forms-of-publicpage]]: Nextcloud honours BOTH #[PublicPage] and the legacy @PublicPage annotation; a sweep that counts one reports zero for the other and reads as a clean fleet

<!-- MEMBERS:END -->
