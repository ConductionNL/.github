---
name: hub_quality-phpmd
description: "PHPMD rules, rulesets, exclude-patterns, baselines, @SuppressWarnings counts and measuring a true phpmd number"
metadata:
  type: reference
  node_type: hub
  hub: quality-tooling
  visibility: public
---
# PHPMD

**Belongs here:** PHPMD rule behaviour (ElseExpression, BooleanArgumentFlag, coupling, thresholds), ruleset exclude-pattern placement, baselines and suppressions, measuring reported-vs-true phpmd counts.

**Not here:** Psalm/PHPStan/phpcs/eslint suppressions and caches → [[hub_quality-analysers-and-lint]]; coverage ratchet and test quality → [[hub_quality-coverage-and-tests]]; hydra-gate and CI verdict traps → [[hub_quality-gates-and-ci-verdicts]]

## ⚠️🔥🔥 An `else`-removal is NOT complexity-neutral (2026-08-04, scholiq)

Clearing PHPMD `ElseExpression` by turning `if/else` into two `if`s **ADDS cyclomatic
complexity**. On scholiq that created **two brand-new findings absent from the baseline** —
`LtiAgsScorePollJob` class complexity **52 > 50** and `pull()` CC **10 > 10**. The class had been
sitting at **exactly 50**, so it tipped.

🔑🔥 **A class already at a threshold will tip when you fix a different rule in it.**
Re-measure after each rule you clear, not only at the end — and fix the overflow **structurally**
(extract a collaborator) rather than by reverting the else-removal.
🔑 Correct remedies for `ElseExpression`: early return · `continue` · initialise-then-override.
⚠️ **Ternaries are NOT a remedy** — `Squiz.PHP.DisallowInlineIf` forbids them in several repos
(32 phpcs errors on softwarecatalog).

## 🔑 `BooleanArgumentFlag` fires on the DEFAULT, not the parameter

Splitting `loadConfiguration(bool $force = false)` into `loadConfiguration()` /
`reloadConfiguration()` over a private `importRegisterConfiguration(bool $force)` **with no
default** clears it legitimately — verified **in the rule's source**, not assumed. Keeping a bool
parameter is fine; giving it a default is what the rule objects to.

## 🔑 Prove a phpmd zero is a REAL pass, not an unscanned path

Every scholiq batch positive-controlled its own zero:
- force a threshold to 1 (`ExcessiveClassComplexity maximum=1`, `CyclomaticComplexity
  reportLevel=1`) over the same paths and confirm findings appear — proves the files are parsed;
- or inject violations into the tree (119 → 122) and confirm the count moves.

⚠️ A **scoped** run exiting 0 while the **repo-wide** run exits 2 is the healthy signal when other
agents are mid-flight: it shows the tool ran and can still report.

## 🔴🔥🔥 A phpmd gate can be STRUCTURALLY UNREACHABLE — prove reachability BEFORE refactoring

doriath (2026-08-04): `Db\Secret` (19 fields) and `Db\SiemSink` (18) are NC `Entity` subclasses
where **one property IS one DB column** — verified against
`lib/Migration/Version000008Date20260604000002.php`, each an actual `addColumn()` on
`doriath_secrets`. Getting under `TooManyFields` (15) means **splitting the app's core secrets
table in a destructive schema migration**.

🔑🔥 **No amount of decomposition turns that gate green.** The agent proved this FIRST, then
decomposed only one safe class (`DashboardService` → `DashboardSummaryService`, coupling 16→<13,
38→37) and **stopped** — refusing to accumulate crypto-refactor risk for a gate that stays red
either way. **Correct call.** Ask "can this gate reach zero at all?" before opening the work.

⚠️ `lib/Db/*` Entities are a recurring false target for `TooManyFields`/`ExcessiveClassLength`.
The remedy is a **decision** (exempt entities in the ruleset, or accept red), not refactoring.

## 🔴🔥🔥 A phpmd count is measured OVER existing suppressions — strip them to see the truth

doriath's `lib/` carries **138 `@SuppressWarnings`**. Stripping them in a throwaway copy:
**38 → 208 findings** (88 `UnusedFormalParameter`, 17 `UndefinedVariable`, 14 `StaticAccess`,
3 CyclomaticComplexity, 3 NPathComplexity, 2 ExcessiveMethodLength). 128 predate the cleanup;
PR #144 added 10.

🔑🔥 So **"every method-level rule is already at zero" was true only because those rules are
suppressed.** scholiq showed a milder version: 5 annotations hiding 5 (124 vs 119).
**Always report a phpmd number as "N over M suppressions", and measure M.**
See also [[phpmd-baseline-autodiscovered-self-comparing-test]] — docudesk's
`phpmd.baseline.xml` hides **246**.

⚠️ **`git stash` does NOT stash untracked files** — a new file stays on disk and contaminates a
"before" baseline. Use `git stash -u`. (Caught mid-flight on doriath; the first phpcs baseline
was wrong.)

## 🔴🔥🔥 PHPMD exclude-patterns: one placement is INERT, the other is TOO BROAD

**A nested `<exclude-pattern>` inside a `<rule>` element does NOTHING.** PHPMD reads them in
`RuleSetFactory::getIgnorePattern()`, which walks only elements **directly under `<ruleset>`**.
doriath carried `*Migration*` on `UnusedFormalParameter` that had **never suppressed anything** —
removal changed neither findings nor exit code. **When auditing suppressions, check WHERE an
exclude-pattern sits; a nested one is decoration, and counting it as active overstates the hidden
set.**

**A top-level `<exclude-pattern>` is filtered in PDepend**, so the file drops out of **every**
rule — it would have hidden a real `TooManyPublicMethods` finding while excluding for
`TooManyFields`.

✅ **The working shape for a per-directory exemption: a SECOND ruleset + a two-leg invocation.**
`phpmd-db.xml` refs the main ruleset and excludes the two rules by name; `composer phpmd` runs the
full ruleset over `lib` with `*/lib/Db/*` excluded, then the second ruleset over `lib/Db`, **worst
exit code winning** so neither leg can short-circuit the gate.

## 🔑 Rule configuration surfaces VARY — check the rule, don't assume

- `StaticAccess` → **`exceptions`** (comma-separated class list). Used on scholiq to except one
  named class in `phpmd.xml`, with a probe proving other static calls still report.
- `TooManyFields` → only **`maxfields`**; `ExcessiveClassLength` → only `minimum`/
  `ignore-whitespace`. Both **global thresholds** — no per-class exception, so a bump would stop
  reporting a 19-field *service* too.

**Always probe a scoped exemption in BOTH directions**: two byte-identical classes, one inside the
exempt path and one outside, and show the outside one still reported.

## ❌ CORRECTED: "rule type predicts a hidden defect" is NOT reliable

I advised that `UndefinedVariable` / `UnusedFormalParameter` / `UnusedPrivateMethod` suppressions
usually hide real defects. Audited against doriath's 138: **mostly false.**
- **All 17 `UndefinedVariable` were FALSE POSITIVES** — `openssl_*(output: $var)` **by-reference
  named arguments**, which PHPMD cannot model.
- **75 of 88 `UnusedFormalParameter` are interface-mandated** (64 `IMigrationStep`, 11
  `QueuedJob::run`); 7 more are read via a `${$field}` **variable-variable** loop.
- **122 of 138 carried a written reason.**

🔑 **The reliable signals are (a) is there a written reason, and (b) does it still hold** — not the
rule name. Read the code at each site.
🔑🔥 The one real defect found: `CertificateAuthorityService:889` suppresses
`UnusedFormalParameter` on **`$fallbackCn`** — *a fallback argument accepted and never used means
the fallback path does not exist.* That is the shape worth hunting.

⚠️ doriath: 138 suppressions hide **170 of 207** findings (82%). `lib/Db` was **2 of 37** — never
the blocker. `SettingsService`, tied for highest complexity at **95**, has **no test file at all**.

## 🔴🔥🔥🔥 FLEET AUDIT 2026-08-04: reported **185** PHPMD violations, TRUE figure **8766** (+8581)

**17 of 21 PHP repos report a green ZERO over a non-zero true count.** Summary issue
`.github#155`, 24 issues filed. The auditor reproduced known figures first (doriath 37→**207**,
scholiq 119→124) before trusting its harness on the rest — do the same.

**Worst single case: launchpad reports 0, true count 694**, via a 235-entry
`phpmd.baseline.xml` that applies **even though the command passes no `--baseline-file`**.
Positive-controlled: same ruleset+command, **4 violations/exit 2** without the file,
**0/exit 0** with it. 🔑🔥 **Dropping the flag does not disable a baseline — only deleting the
FILE does.**

⚠️ **Nested `<exclude-pattern>` is inert in 19 of 21 repos** — openregister has the only working
direct-child one, and is correspondingly the only repo with 0 Migration hits. **This cuts BOTH
ways:** 153 of openconnector's 200 `UnusedFormalParameter`, 80 of launchpad's and 64 of doriath's
are **interface-mandated Migration signatures** a one-line template fix retires legitimately.
✅ **Fix the template, re-measure, THEN burn down** — the raw number overstates the real debt.

⚠️ **Orphans**: docudesk's `psalm-baseline.xml` is referenced by nothing; **hrmq had a full
quality apparatus with baselines captured to green a gate that never ran at all.**

✅ **Exit-swallowing is a NON-issue on live CI** — the `E=0 … || E=1 … exit $E` idiom is correct.
(My first grep for `||` produced 18 false positives; the refined audit confirms only Codeberg
residue on a retired forge.)

⚠️ **CORRECTION to a number I repeated all session: docudesk's "246 hidden" is NOT reproducible.**
There is no `phpmd.baseline.xml` on its `development` today; the measurement is **0 → 24**.

**Justification split fleet-wide: 5100 `@SuppressWarnings` — 2690 with a reason, 2410 bare.**

⚠️ Scope of the +8581: **PHPMD only.** psalm/phpstan baseline entry counts (235, 1476) are *file
contents*, not measured true counts. PHPCS reported-vs-true was never measured — **shillinq's 749
and launchpad's 181 `phpcs:ignore` remain unquantified.**

## 🔑 The suppression heuristic that ACTUALLY works

Not the rule name (see the correction above). **A parameter whose NAME PROMISES BEHAVIOUR but is
never read.** It reproduced doriath's `$fallbackCn` (a fallback arg accepted and never used ⇒ the
fallback path does not exist) and surfaced 3 fleet-wide candidates — **1 real defect, 2 documented
as intentional.**

⚠️ Counter-example worth keeping: a dead `catch (NotAuthorizedException)` in openregister's
Merge/Transition controllers **looked exactly like the orphan-auth IDOR shape** — but `MergeService`
passes `_rbac: true` on **every** call, so it is misleading error semantics (403s surfacing as
404s), **not** a security hole. **Read the call sites before calling anything an auth defect.**

## ⚠️🔥🔥 phpmd RIGHT-PADS the `file:line` column — a naive line-diff of two runs is WRONG

The padding width depends on the **longest path in that run**, so a run with more findings pads
*wider* and **every line differs textually**. Diffing "before" against "after" line-by-line then
reports all N as new. On portaliq a 23 → 58 comparison produced a by-rule breakdown that was
entirely wrong while the **total** (35 hidden) was right — caught and corrected publicly on the PR.

🔑 **Compare on normalised `path:line:rule` triples, not raw lines.** Same family as the other
formatting traps: don't count `Deprecated: PDepend\...` lines as findings, and don't capture an
exit code through a pipe (`| tail` reports *tail's* status).

## 🔑 A class sitting EXACTLY at a threshold tips when you extract from it — twice now

portaliq: `ContributionController` and `PortalObjectReader` both hit `TooManyMethods` **26 > 25**
after extraction — both had been at exactly 25. scholiq: `LtiAgsScorePollJob` hit class complexity
**52 > 50** after an else-removal, having sat at exactly 50.
✅ **Fix the overflow structurally (extract again), never by reverting the original fix.**
🔑 **Re-measure after every rule you clear**, not only at the end.

## ✅ Decomposition beats threshold-fiddling even at extreme complexity

portaliq's `PortalManifestNormaliser` was **complexity 166 against a limit of 50** — unreachable by
method-level edits. Decomposed into 6 collaborators with **sanitise-order and the public API
unchanged** (the trust-filtering guarantee depends on that order), tests **377 / 1108 assertions
identical before and after**. No threshold was touched anywhere in the fleet's phpmd work.

## ❌ CORRECTED: openregister's "only WORKING exclude-pattern" is itself SWALLOWING findings

I recorded that a nested `<exclude-pattern>` is inert in 19 of 21 repos and that **openregister has
the only working direct-child one** — framing that as the correct state. **Wrong.** A top-level
pattern is applied by **PDepend at file-collection time**, so the file drops out of **every rule**.
openregister's `*/Migration/*` therefore hides **11 genuine unsuppressed findings from CI today**
(spot-checked: a real `else` at line 153).

🔑🔥 **So "promote the nested pattern to top-level" is NOT the fix** — doing that fleet-wide would
swallow **48 more** real findings: launchpad 34, openconnector 10, doriath 3, opencatalogi 1.

✅ **The proven fix: put `UnusedFormalParameter` in its OWN ruleset with the top-level exclude, run
as a SECOND leg, worst exit code winning.** On doriath: **207 → 140**, 65 UFP retired, **zero** new
findings, and all 3 non-UFP Migration findings **still reported**.
**Fleet reach: 713 UFP retired · 59 preserved that a naive fix would have eaten · 301 existing
`@SuppressWarnings` become deletable.**

## 🔑 A baseline's ENTRY COUNT is not what deleting it costs — wrong in 5 of 6 repos

| repo | baseline entries | true findings on deletion |
|---|---|---|
| openconnector | 306 | **567** |
| launchpad | 235 | **513** |
| hrmq | 209 | **360** |
| openbuild | 174 | **195** |
| opencatalogi | 56 | **99** |
| nldesign | 9 | **5** (overstates) |

**Measure by deleting in a throwaway copy; never quote the entry count as the debt.**

## ❌ CORRECTED: phpmd is NOT disabled anywhere — it runs in CI in all 21 repos

`enable-phpmd` **defaults to `true`** in the shared workflow, so an absent flag means enabled.
⚠️ opencatalogi's `enable-phpmd: false` looked like a smoking gun — it sits in a **docs-only
workflow that disables everything**. 🔑 **The flag looked decisive; the FILE it sat in decided what
it meant.** Also: the `|| echo 'not installed, skipping'` swallow is **already gone from
`development` fleet-wide** — it survives only in stale local checkouts.

## ⚠️ "Green because the tool could not start" — hit TWICE more, both indistinguishable from clean

1. A finding-grep anchored on a **relative** path while phpmd emits **absolute** ones: a real
   **37-finding** run read as **0**.
2. phpmd **exited 1 on a malformed ruleset** and the parser printed `TOTAL=0`.

**Only the exit code separated these from a clean run.** Positive-control every zero, and check the
exit code directly — never through a pipe.

## ⚠️🔥🔥 A baseline ENTRY count is not a debt count — it is GRANULARITY, not staleness (2026-08-05)

I repeatedly read the gap between a PHPMD baseline's entry count and its finding count as
**stale entries**. Wrong. **A baseline entry is scoped to a `(rule, file)` pair — optionally a
method, NEVER a line.** One entry therefore suppresses every matching finding in that file.

Measured ratios differ per repo, carrying no information about staleness:

| repo | entries | findings suppressed | ratio |
|---|---|---|---|
| openbuild | 174 | 195 | 1.12× |
| hrmq | 209 | 360 | 1.72× |
| launchpad | 235 | 513 | 2.18× |

🔑🔥 **The real argument for deleting entries: a file-scoped entry is an OPEN LICENCE.** Every
*future* violation of that rule in that file is silently suppressed too — the baseline is not a
snapshot of known debt, it is a standing permission. That is far stronger than "some are stale",
and it means shrinking a baseline has ongoing value even where today's count does not move.

Same shape one level up in **softwarecatalog**: 7 of its 8 baseline entries have **no `method`
attribute**, so 8 entries switch `ElseExpression` off across **27,846 lines** — reported 0, true
**163** (855 with suppressions stripped). A 20× ratio.

## 🔑 PHPMD flags the BARE `else` only — never `else if`

So the safe refactor is **initialise-to-default and drop only the FINAL `else`**: it costs
**zero** extra paths. This is the shape that avoids the trap recorded above (removing an `else` is
not complexity-neutral) — the cost comes from splitting a branch, not from deleting the keyword.

⚠️ Class-level rules tip TOGETHER. One agent's three extractions from a single service tripped
`BooleanArgumentFlag`, `ExcessiveClassLength` **and** `TooManyMethods` at once, and removing elses
gave one method a NEW `NPathComplexity` finding while taking another from 9→11. **Where a fix
trades 1 finding for 3, leave it and say so** — a net regression shipped as a cleanup is worse
than the original.

## ⚠️🔥 `exit 143` is SIGTERM — a KILLED run, not a failure count

Host disk hit 100% with several agents running and killed a gates run mid-measurement. It returned
**143**, which a `wc -l`-style harness happily records as a result. 🔑 **Any 143, any truncated
log, any implausible count is a VOID measurement** — re-run it, never record it. Related: host
PHP 8.2 kills `vendor/bin/phpmd` in `platform_check.php` with **exit 255**, which reads exactly
like a clean run.

⚠️ Parallel agents also deleted a SHARED scratch directory out from under each other mid-run.
Give every agent a private scratch subdir, and require cleanup of `vendor/`/`node_modules/` per
repo rather than at the end.

## ✅ CORRECTION: `enable-phpmd` DEFAULTS TO TRUE in the shared `quality.yml`

I briefed an agent that a repo's phpmd gate might be dormant; it retracted that with evidence —
the `PHP Quality (phpmd)` job runs and is green. **Assume the gate is LIVE unless proven otherwise
for a specific repo**, which raises rather than lowers the stakes on any ruleset change.

## ⚠️🔥 The Migration exclude pattern must be `*/lib/Migration/*` — `*/Migration/*` SWALLOWS real findings

I briefed `*Migration*` / `*/Migration/*` fleet-wide. **Too broad.** openconnector has
`lib/Service/Migration/LegacyToRegisterMigrator.php` — an ORDINARY SERVICE carrying a genuine
`UnusedFormalParameter` — which the broad pattern hides.

🔑 **Before choosing the pattern, grep the repo for a `Migration` path segment OUTSIDE
`lib/Migration/`.** `lib/Service/Migration/`, `lib/Command/Migration/` etc. all need the narrow
form, and the coverage loss is invisible — the exact failure this exercise exists to fix.

⚠️ Scale of the inert nested pattern in that repo: **152** `UnusedFormalParameter` hits in
`lib/Migration` were still being reported through it.

## ⚠️🔥 `UnusedPrivateMethod` FALSE POSITIVE — PHPMD cannot see callable-array dispatch

`extendNode`/`extendConnection` were flagged unused but are called via
`array_map([$this, 'extendNode'], …)`. **Deleting them would have broken the software-catalogue
graph.** 🔑 Before removing any private method PHPMD calls unused, **grep its name as a STRING**,
not just as a call. Same class: `MissingImport` on a fully-qualified `new \OCA\Other\…` inside an
`isInstalled()` guard is deliberate, not debt — and per
[[lazy-di-cannot-make-extends-lazy]] the FQN is the *correct* form there.

## ❌ CORRECTION: openregister's top-level `*/Migration/*` hides **79** findings, not 11

I recorded "11 genuine findings swallowed". Measured properly on a throwaway copy with the correct
shape, the **live top-level** exclude hides **79 real non-UFP findings** — 39 `ExcessiveMethodLength`,
14 `NPath`, 12 `Cyclomatic`, 11 `StaticAccess`, 3 `ElseExpression`. **7× the estimate.**

The "11" is a different number: that is how many findings the **shipped** configuration would
surface once fixed correctly — i.e. fixing it turns a currently-green phpmd job **red**. Both
numbers are real and they are not the same quantity; do not conflate an estimate of hidden debt
with the cost of un-hiding it.

⚠️ openregister therefore needs its OWN PR (174 migration files, 236 UFP tags, a 517-entry
baseline) — and the 11 must be FIXED, not baselined.

## ⚠️ `*/Migration/*` is a SEGMENT match — 6 already-merged repos still carry it

`nextcloud-app-template`, `doriath`, `larpingapp`, `planix`, `launchpad`, `hrmq` shipped with the
broad form; only `openconnector` has `*/lib/Migration/*`. 🔑 **The template is the one every new
app inherits from**, so it is the priority. A systematic sweep of 15 repos found only one real
exposure (`shillinq`'s `lib/Service/Migration/`) with no finding in it — so narrowing changes no
number today, but the trap is real and silent.

## ❌ CORRECTION: the exit-143 was a `pkill`, not disk exhaustion

I told the fleet a gates run died at **exit 143** because the host hit 100% disk. Wrong cause: an
agent ran a broad **`pkill -f "measure.sh"`** which matched a *concurrent* agent's process. The
lesson survives intact — **143 is SIGTERM, a killed run, never a finding count** — but the trigger
was agent collision, not resources. 🔑 **Never `pkill -f` on a broad pattern with parallel agents;**
use `TaskStop` or a PID you own.

⚠️ Related self-inflicted void: a harness that `git stash`es the files a measurement is
concurrently reading produced two races and one genuinely void result (a leg's exit code missing,
an implausible 0 findings). **If a measurement's inputs can move under it, the result is not
evidence.**

## ✅ larpingapp gate-49: the RIGHT fix beat the cheap one, measured both ways

The naive fix (add `use OCP\AppFramework\Db\DoesNotExistException;`) was re-measured and confirmed a
**net regression**: CouplingBetweenObjects **12 → 13**, shipped findings **0 → 1**. An FQCN is no
escape either (`MissingImport` is on).

The real fix — consolidating `downloadPdf()` onto the existing `DocuDeskPdfRenderer` — took CBO
**12 → 11** with findings still **0**, and tests **153/541 → 173/577**. Of 63 gate verdicts locally,
**exactly one changed** (gate-49 FAIL→PASS).

🔑🔥 **The renderer's own docblock ALREADY named `CharactersController::downloadPdf` as a caller —
and `downloadPdf()` never used it**, re-implementing the whole pipeline inline. A sibling
(`EventsController::downloadRunsheet`) was already using it correctly. **A docblock claiming a
collaboration is not evidence the collaboration exists** — same family as the guard whose docblock
claimed enforcement it never performed.

⚠️ gate-49 flagged **two** methods, not the one I briefed.

## 🔴🔥🔥 The baseline stores the rule CLASS; the report writes the rule NAME

`phpmd.baseline.xml` records `Design\LongMethod`; the report emits `ExcessiveMethodLength`. **Five
families differ**, so naive name-matching declared **147 baseline entries "entirely stale / free
deletions."** With the class→name mapping the accounting closes exactly: **767 findings, 767
suppressed.**

🔑 **Never conclude a baseline entry is dead by matching the report's rule label against it.** Map
the class first, then compare — a "free deletion" that isn't costs you real suppression coverage.

## ⚠️🔥 A rig error where the tell was UNIFORMITY, again

An agent briefly had "evidence" that openregister's phpmd gate computed nothing across 1404 files.
Cause: **PHPMD auto-discovers `phpmd.baseline.xml` next to the RULESET**, so a ruleset copied to
`/tmp` for an A/B silently runs unbaselined while the in-repo arm runs baselined. Deterministic, 3×,
identical md5: ruleset in `/repo` → **0** findings; byte-identical copy in `/tmp` → **10**.

🔑🔥 The tell: **leave-one-out over 42 rules AND over 14 XML comments both "restored" findings** —
two independent variables producing the same effect. **Uniformity across independent inputs means
the instrument, not the subject.** Any A/B that toggles `--baseline-file` may be comparing two
identical arms.

⚠️ Incidental but nasty: under the broad `*/Migration/*` pattern, an **unparseable file produced no
error at all** — a path exclusion masks parse errors as well as findings.

## phpmd — a `mixed` type hint counts as a CLASS reference (2026-08-16)

- 🔴🔥🔥 **A 6-line private helper reddened phpmd.** `asArray(mixed $value): array`
  pushed `SamenwerkverzoekService`'s **CouplingBetweenObjects 12 → 13**, the
  hydra-gates threshold. `mixed` is parsed as a class reference, so a helper
  that references *no* class still costs +1 coupling.
  🔑 The fix was to delete the helper: `saveObject()` returns an
  `ObjectEntityInterface extends JsonSerializable`, so the defensive
  `is_array()` branch was **never reachable** and `->jsonSerialize()` inline
  adds no type reference at all.
- 🔑 **The discriminator that proved it was mine**: phpmd was GREEN on the
  branch's **merge-base**, and the merge-base was the exact commit the last
  completed `development` run measured. Base-green + branch-red = mine. Check
  the base run's `head_sha` against `git merge-base`, never just "it fails on
  the PR".
- ⚠️🔥 **The copied `vendor/` lacks `conduction/hydra-gates`**, so phpmd against
  that ruleset is **unmeasurable locally** — it prints
  `Cannot find specified rule-set`, which is an ERROR, not a clean run. Same
  trap as phpcs. CI is the only instrument for these rules.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (5)

- [[pdepend-counts-mixed-as-a-coupled-class]]: phpmd CouplingBetweenObjects (via pdepend) counts a `mixed` type hint as a class dependency, so typing a controller helper `mixed` can push a class from 12 to 13 and redden phpmd; narrow the value to a scalar first
- [[phpmd-baseline-autodiscovered-self-comparing-test]]: PHPMD auto-discovers `phpmd.baseline.xml` in the working dir even without --baseline-file — so testing 'does the baseline do anything?' by removing the FLAG leaves it active in BOTH arms. A self-comparing test that measured 0 when the real answer was 153.
- [[phpmd-coupling-counts-classes-named-only-in-docblocks]]: PHPMD CouplingBetweenObjects counted `@throws InvalidArgumentException` docblock tags plus their `use` line; a keepiq lane got SiemSinkService under 13 by rewriting those tags as prose.
- [[phpmd-takes-comma-separated-paths]]: phpmd's arguments are positional (<source> <format> <ruleset>) and several sources must be ONE comma-separated argument; space-separated paths silently measure something else and can exit 0 over a real finding
- [[redeclaring-a-phpmd-rule-replaces-its-properties]]: Re-declaring a PHPMD rule in a local ruleset to add one exception replaces all of its properties with the rule's defaults (hermiq 23 findings became 156), and unless the referenced shared ruleset excludes that rule both copies run

<!-- MEMBERS:END -->
