---
name: every-coverage-number-is-a-floor
description: "2026-08-11 — gate-16 PASSed over an empty scope, exclusion inheritance hid 3.8x the debt, and exclude_reason stores a sentinel; every coverage figure quoted before this was understated"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-11T18:35:11.137Z
  hub: hub_gates-scope-and-baselines
  visibility: public
---

Four defects found 2026-08-11 that each made a coverage number smaller than the
truth. Together they mean **no gate figure quoted before this date is a
measurement — each is a lower bound.**

## 1. 🔴 gate-16 printed `PASS` over a scope it never read (`.github#361`, FIXED in #364)

gate-16 is diff-scoped **by design** (ADR-020). On a `--full` run there is no diff,
the runner passed its base **unguarded**, the checker fell back to its
`origin/development` default — and on `development` that diffs the branch against
itself. `# count=0` → **PASS**.

**Worse than the gate-61 sibling (`#347`)**: gate-61's `NOT APPLICABLE` is excluded
from the verdict; **gate-16's `PASS` COUNTS toward "N of N applicable gates ran".**
It does not hide a number, it **falsifies a verdict**. Seen live on
openregister#2422: gates 19/25/26 printed `NOT APPLICABLE` and gate-16 printed
`PASS` **four lines apart over the same empty scope**.

Measured, base named, one tree each:
`pipelinq 0/185/**1466**` · `shillinq 0/**808**` · `docudesk 0/290/**471**` ·
`openbuild 0/259/**445**` · `procest 0/113/**445**` · `openregister 0/232/234` ·
`decidesk 0/5/**91**` — and three **earned zeros** proven with committed plants:
`larpingapp`, `portaliq`, `zaakafhandelapp`.

🔑 **The fix that shipped: ALWAYS run the checker; evaluate WIRING before SCOPE.**
A crash must never be reported as an empty scope, and an empty scope must never be
reported as a pass. ⚠️ My first draft skipped the invocation on full runs and made
a **crashed checker invisible** — caught by the package's own
`test_gate_crashed_checker_is_not_a_finding.sh`.
⚠️ **`unset` means DIFFERENT things to different gates in the same package** —
gate-19 scans the whole tree, gate-16 falls back to its default. *"I ran it with no
base" is not a scope.*

## 2. 🔴 Exclusion INHERITANCE makes every number a floor

A requirement-level `@e2e exclude` **silently exempts every sibling scenario**
(`.github#356`). Inheritance only moves scenarios **into** `excluded`, so the
reported count is the **floor**. Proven by disabling both inherited layers on
openbuild: **160 uncovered → 613**, `excluded` 509 → 54. **A 3.8× understatement.**

🔑 **Quote both the floor and the ceiling**, and give the layer split — the dominant
layer differs per app (openbuild 46.8% requirement-inherited; nldesign 61.5%
whole-spec; openregister **105 whole-spec markers covering 4,315 scenarios**, with
unqualified coverage of **0.18%**).

## 3. 🔴 `exclude_reason` stores a SENTINEL — distinct-reason counts were wrong

For requirement-level rows the field holds the literal
`<inherited from requirement>`, collapsing them all into one bucket. Decoding it
changed openbuild from *"42 distinct / 92.5% sharing"* to **172 distinct / 85.9%**.
And the 42 was never the distinct count — it was *reasons covering >1 scenario*;
distinct was 80.
🔑 **When two keys disagree, neither is a result until you know what each holds.**
⚠️ The plain key `reason` returns `None` on every row — a wrong lookup that
manufactures the most alarming possible answer ("N exclusions, 1 distinct reason").

## 4. ⚠️ Anchors, tags and prose

- **`.github#357`** — an anchor under `openspec/changes/` matches **neither** regex,
  so it is **invisible**, not dangling. 22 sat on real, running tests.
- **`.github#343`, exact mechanism** — a same-file A/B changing only the tag's
  *position*: in the file-header docblock → **credited silently**; one line above
  `test(` → **refused by name**. `owner()` binds a header tag *forward*;
  `_ref_is_live` walks **ancestors** for skips but **never descendants**.
- **`.github#358`** — gate-19 and gate-26 **parse prose**: a comment naming a
  component satisfies them. Two agents triggered it *while documenting it*.
- **`.github#362`** — gate-26's signal is **inverted** (it matches the component
  *file stem*), and it is **structurally blind to manifest-v2 pages**.
- ⚠️ **CORRECTED**: a never-false `test.skip` guard is **app debt, not a gate
  defect** — gate-19 already refuses unconditional skips; it credits *conditional*
  guards **by design** (`#239`, where the strict reading misfired 111:4).

## Related environment traps from the same sweep

- **`additional-apps` pins a MOVING REF** (`openregister@development`) — it advanced
  6 commits mid-window, so one failure reproduced on **three branches with disjoint
  diffs**. Check an unrelated branch before blaming your own diff.
- **`opcache.revalidate_freq=60`** makes a PHP plant invisible for a minute — a
  planted run passed 5/5 over broken code.
- **Playwright `request.newContext()` inherits `use.storageState`** — an
  "anonymous" context silently runs as **admin**.
- 🔑 **"stuck" is an ABSENCE CLAIM** and needs a positive control. A job read as
  stuck was (a) *cancelled by the agent's own push* and (b) running a normal 25m34s
  against GitHub's own `Date` header.

See also [[environment-failures-disguised-as-application-failures]] and
[[an-exemptions-reason-is-a-testable-claim]].
🏁 A repo-shaped **gate acceptance suite** now exists (`.github#359`) — planted/clean
fixtures, a push/full/diff scope matrix, and exit-code invariants. It caught a
regression in the gate-16 fix authored by this same programme.

## 🏁 2026-08-12 — ALL 64 GATES PROVEN. 45 work; 19 do not. And SIXTEEN pass over nothing.

Three independent sweeps, own clone each at `57bcb2b`, committed planted/clean/near-miss
fixtures, driven through the **real wrapper** (never the checkers), prediction written
before every arm. **0 UNPROVEN.** Table: https://claude.ai/code/artifact/443b9458-6de1-4796-8b9b-eaab9ad452e6

| verdict | n | gates |
|---|---|---|
| WORKS | **45** | — |
| works ⚠ (separate defect) | 9 | 2, 40, 49, 50, 54, 57, 60, 61, 62 |
| NOISY | 5 | 19, 21, 25, 26, 36 |
| SCOPE-BROKEN | 3 | **17, 44, 52** |
| BLIND | 2 | **7, 35** |

🔴🔥🔥🔥 **SIXTEEN gates print `PASS` over a scope they never opened** — 17, 18, 21, 22,
34–44, 52 — measured on a docs-only diff over a planted tree **with every defect still on
disk**. `NOT APPLICABLE` is excluded from the verdict; **a `PASS` is COUNTED as an
applicable gate that ran.** So `COVERAGE: N of 64` is overstated by up to **16**, and
overstated *precisely when the diff is narrow* — the ordinary push case. `.github#374`.
✅ Fix exists in-tree: `test_gate_empty_scope_never_passes.sh` enforces it for **7** gates
(12, 13, 19, 25, 33, 62, 63). Gates 26/31/32 model the right behaviour: `na` **with a reason**.

🔴 **gate-7 is blind TWICE, both in the EXEMPTION path**: `check_no_admin_idor.py:388`
(`STATUS_UNAUTHORIZED` inside `_GUARD_BODY_RE`) and **`:1143`** — an unconditional
`#[PublicPage]` skip covering **368 annotations across 18 apps that NO sweep has examined**
(procest 79, openregister 66, pipelinq 53, opencatalogi 44). ⚠️ **That exemption carries NO
stated reason, so there is nothing to audit.** Fix authored: `.github#373`, blast radius
**327 candidates**.
🔑🔥 **AUDIT WHAT A GATE EXCLUDES BEFORE TRUSTING WHAT IT REPORTS** — the exemption was the
load-bearing defect **four times** (gate-7 ×2, gate-60's `CONCEPT_LABELS`, gate-57's
`WRITE_VERB_PREFIXES`, gate-50's app-id shapes).

⚠️ **gate-17 is SCOPE-BROKEN on a RELATIVE app path** — `run-hydra-gates.sh:238` never
absolutises `APP_DIR`; relative → `count=0` → **PASS**, absolute → **FAIL — 1**. CI is safe
(`bin/hydra-gates:155`); **the documented human invocation is not**. 🔑 **the acceptance
suite is STRUCTURALLY unable to see this — its driver always builds absolute paths.**
⚠️ **Three gates INVENT FINDINGS when their checker crashes** (22, 25, **28** — *"not one
carried an `@license` declaration"* when both files do). Worse than a false pass: it sends
someone to fix a defect that does not exist.
⚠️ **gate-40's written justification is refuted by the run that reads it** — both claims false.

✅ **STALE, now corrected:** gate-20 **fires** (its silence is evidence again) · gate-24 is
**not blocked** (14 of 18 apps ship no wrapper — a *distribution* problem) · gate-26 is **no
longer manifest-v2 blind** (#309) · the `openspec/changes/` invisibility is **gate-19's
`@e2e` regex, not gate-46** · #364 and #371 re-verified merged and effective.
🏁 Acceptance coverage **13 → 30 of 64**, 55 passed / 0 failed, ratchet intact.

## 🏁 2026-08-12 (later) — ALL 65 GATES EXERCISED AND FIRING. Nineteen were broken; six PRs merged.

Six fix PRs merged (`#373` `#376` `#377` `#378` `#379` `#380`, + `#384` unblock). `main`:
**80 suites / 78 passed / 2 quarantined / 0 failed**, count predicted before every run.

🏁 **THE EIGHTEEN PROVEN TO THE DIGIT** — a fixture actually containing the subject matter,
every defect on disk, docs-only HEAD: **`COVERAGE: 24 of 24` → `6 of 6`. 24 − 6 = exactly 18.**
🔑 It took **TWO fixtures, neither sufficient alone** — a synthetic docs-only diff and a real
one-file openregister diff. **Each fixture's blind spot was the other's evidence.**

🔴🔥 **gate-15 IS THE NINETEENTH** (`.github#396`), and it is a **different mechanism**: the
checker runs whole-tree (`# count=1`), then **`_in_scope` filters its FINDINGS** and `wc -l`
reads 0. Findings log **208 bytes at full scope, 0 bytes at diff scope**. **It computed the
defect and threw it away, then printed the same word as a clean tree.** Post-filter, so
`#378`'s fall-through fix does not reach it. ✅ **Only 2 post-filter sites exist in 9,387
lines**; gates **53 and 61 post-filter AND report the discarded count — they are the fix
template.** ⚠️ The obvious guard ("pre-filter count non-zero") **also fires at partial scope**.

🔑🔥🔥 **TWO AGENTS "DISAGREED" ABOUT gate-15 AND NEITHER WAS WRONG.** openregister declares
36 pages and **ZERO `type:"dashboard"` pages**, so gate-15 can **never** fire there — its
one-file diff was **a null result presented as a confirmation**. ⚠️ And it *looks* armed: 207
`.vue` files, one genuinely rendering `CnDashboardPage`. **Every visible ingredient present
except the one that arms the check.**

### The sharpest artefact of the programme

| tree | scope | findings log | verdict | truth |
|---|---|---|---|---|
| de-planted | full | **0 bytes** | PASS | genuinely clean |
| planted | diff | **0 bytes** | PASS | **live defect discarded** |

🔑 **Byte-identical artefacts, opposite truths.** ✅ **The findings log's BYTE COUNT is a
sharper instrument than the verdict** — a gate that computes and discards is invisible in the
verdict line and obvious in `wc -c`.

### Filed, open

`#394` **gate-23 has no `_helper_finished` guard** — a crashed linter reports `FAIL — 1` over
a CLEAN fixture, and the driver forces it into the mode that reaches it. **Re-read any
existing `[gate-23] FAIL — 1`.** · `#396` gate-15 · `#398` **gate-57's guard keys on the
CHECKOUT DIRECTORY NAME** so CI's `path: app` means it **has never engaged, for any repo**
(0 findings named `openregister`, **8** renamed) + **gate-7 fires on any correctly-scoped
method that sanitises via a `$this->` helper — adding a guard is the WRONG repair** · `#400`
**gate-16 accepts `@spec exclude.` — a full stop — as a reason**, and `#345` makes it score as
**positive coverage**, so every distinct-reason figure has an unmeasured floor · `#401`
**gate-48's advisory displaces its own verdict for BOTH parsers**.

### 🔑 THE REGISTRY LESSON — proof and protection are different things

**All 65 are proven; only 41 are protected.** The proof lives in **findings files**, the
protection in the **corpus** — and *"a corpus sweep of 58 roots could not have found gate-15
either."* ⚠️ **`UNCOVERED.md` said `no-fixture-yet` for gates 46 and 50 while both already had
planted arms IN the package.** Two registries disagreed with the code, **both understating**,
neither cross-checked — which sent two agents to redo finished work.

### ✅ The acceptance-bundle invariant, earned the hard way

**A subject must be UNSATISFIABLE by every other finding the bundle can produce.** Stronger
than "one mechanism per named file". `authn-vs-authz` asserted `method=preamble` while a
sibling logged `method=preambleForbiddenCode` — **which contains it** — so it stayed green
over a reverted fix, **vacuous for its own defect**. ⚠️ **A trailing-space anchor fails
SILENTLY**: `read` strips trailing IFS whitespace from the last field. ⚠️ **A new bundle must
be `git add`ed before it is measured** — gate-7 enumerates via `git ls-files`, so an untracked
bundle's clean arm goes green **because nothing was inspected**.
✅ **gate-65's probe design is the model**: fresh directory per probe, exactly one defect, greps
a **RULE name never a FILE name** → structurally fail-closed, proven **14 of 14**.

### ⚠️ Fleet consequence of the whole-tree default

**+411 findings (6205 → 6616) with ZERO application-code change**, and **every app picks it up
on its next run** — all 18 callers are `quality.yml@main` with **no `hydra-gates-ref` pin**.
**A one-file PR now inherits the app's entire backlog.** Triage: zaakafhandelapp 86 (and
cheapest) · pipelinq 53 · procest 32 · shillinq/hermiq 20 · **nldesign needs no agent (+0)**.
⚠️ **No post-13:14Z run is comparable to a pre-13:14Z base run.**
