---
name: an-expression-of-a-pattern-matches-the-pattern
description: "Five times in one session a matcher hit its own description instead of the thing — test artefacts quoting source, prose documenting an opt-out marker, a pgrep matching itself — plus the CI-instrument traps found alongside"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-17T04:26:31.505Z
  hub: hub_ci-probe-design
  visibility: public
---

Measured 2026-08-16/17 across a ~45-slot fleet programme. **Of everything that
went wrong, more was MEASUREMENT than code — and every failure was in the
permissive direction.**

## 🔴🔥🔥🔥 AN EXPRESSION OF A PATTERN MATCHES THE PATTERN — five instances, one session

| instrument | matched instead of the thing | cost |
|---|---|---|
| `isVisible()` grep for skip gates | **`tests/e2e/test-results/` artefacts, which QUOTE the failing test's source** | published **39**, truth **24** |
| gate opt-out regex | **a sentence saying the marker was removed** — in a merge message *and* a PR body | would have shipped a live exclusion **in the commit announcing its withdrawal** |
| Nextcloud's annotation reader | **justification prose containing `@NoAdminRequired`** | would have read as a privilege grant |
| `isVisible()` grep, **after the fix** | **doc comments explaining the defect** | *"a naive grep now reports the repos that have been FIXED"* |
| `pgrep -f '<string>'` | **its own command line** | reported a killed process as STILL RUNNING |

🔑 **The fix creates the false positive** in #4 — documenting why you changed
something makes the change look undone.

🔑 **The defence that worked all five times**: run the **real tool's own matcher**
with a **positive AND a negative control**, and verify by the **narrowest
identifier** (`ps -p <pid>` cannot match itself; `pgrep -f` can). *Reading it back
and finding it "looks fine" failed every time.*

## 🔑 CHECK FOR THE EXPECTED VALUE, NOT AGAINST THE ABSENT ONE

My rate-limit probe printed **"LIMIT CLEARED — state={"** — it tested
`[ -n "$OUT" ] && [ "$OUT" != "null" ]`, and **a GitHub 403 body is 539 bytes of
JSON**, so "non-empty" accepted it. A sibling's 200-byte threshold nearly did the
same.

```sh
case "$OUT" in open|closed) ok ;; *) unreadable ;; esac   # the only form that holds
```

### 🔴 THE MECHANISM, MEASURED: `gh api` PRINTS ITS ERROR BODY TO **STDOUT**

```
$ OUT=$(gh api repos/…/contents/no-such-file 2>/dev/null); echo $?
1                                    # exit code IS correct
$ echo ${#OUT}
127                                  # …but 127 bytes of {"message":"Not Found",…} landed in $OUT
$ echo "${OUT:-FALLBACK}"            # FALLBACK NEVER FIRES
{"message":"Not Found",…}
```

⚠️ **`2>/dev/null` does not help — the body is on stdout, not stderr.**
⚠️ **`--jq '.size'` does not help either — the error body is emitted RAW, bypassing the filter.**
So every `:-default`, every `[ -n "$OUT" ]`, and every `[ "$OUT" != "null" ]` guard is
**decorative**. The only form that holds checks **the exit code AND the value's shape**:

```sh
if OUT=$(gh api "$P" --jq '.size' 2>/dev/null) && [ -n "$OUT" ] && [ -z "${OUT//[0-9]/}" ]; then …
```

**Five occurrences in this programme's own tooling in one night**, by three different parties —
including one an hour after the rule was written down. It is not a knowledge problem.

### 🔑🔥 THE COMPARISON HAS TWO SIDES — AN ABSENT **EXPECTED** VALUE CORRUPTS IT TOO

Every trap above is an absent **actual** value. The mirror exists: an md5 check compared a live
file against **a shell variable that was empty** (the file was not on the checked-out branch) and
printed **`MISMATCH` over an artefact that was correct**.

🔑 **Assert the EXPECTED value explicitly, not just the actual one** — `[ ${#EXPECTED} -eq 32 ]`
before trusting any comparison against it.
⚠️ That instance printed a false **negative**; inverted, the same bug prints a false **pass** and
nobody looks. **Guard both operands.**

### ⚠️ A NAME-LEVEL PARITY COMPARISON CANNOT SEE A CHANGED CAUSE

Same job name, same red colour, opposite epistemic state:
```
base:  GATES THAT DID NOT RUN: 24                              (unmeasured)
head:  [gate-24] integration-parity: FAIL — 1 parity violation  (measured)
```
A tool diffing check-run *names* reports `STILL-RED-ON-BASE` — correct for the merge decision,
**wrong for understanding**. 🔑 **Where a gate's message changes, record the MESSAGE, not the
colour.** An absence becoming a named finding is a strict improvement that no automated
name-comparison will ever report as one.

### 🔴 `diff` OF TWO EMPTY FILES EXITS 0 — a green ✅ over a check that never ran

A comparator's **extractor errored and produced two empty files**; `diff` compared them, exited
**0**, and the tool printed **`✅ IDENTICAL`**. 🔑 **`diff` returning 0 is not evidence, it is the
DEFAULT.** Refuse a verdict unless **both sides yield a non-zero count**.

### 🔑🔥 A GUARD IS NOT EXEMPT FROM THE FAILURE IT GUARDS AGAINST

A push-verification guard written *specifically* to defeat the `gh api` trap shipped with the same
bug class in a new costume — it compared `rev-parse HEAD` instead of the **named branch's ref**,
so verifying one branch while checked out on another reported a false `DIVERGED`. Caught only by
**reading its output instead of assuming it**. Twice the same night a *fix* recreated the defect
it fixed. **After writing a guard, run its controls as if someone else wrote it.**

### ✅ THE SHAPE OF A VERIFICATION THAT HOLDS — four checks that fail INDEPENDENTLY

To prove a 401-error cleanup contained no blind `phpcbf`:
1. **phpcbf had nothing it COULD fix** — phpcs exit 1 means `totalFixable === 0`.
2. **`git diff -w --stat` identical to `git diff --stat`** — whitespace is phpcbf's dominant
   output, and there was none.
3. **Zero suppression lines added/removed** — the exact vector of the earlier msgid incident.
4. **All 67 `->t('…')` literals byte-identical as multisets — the comparator FIRST PROVEN ABLE TO
   DETECT A DIFFERENCE** against an older base.

🔑 Four checks failing *independently*, each with its own control, beat one thorough check — and
(4) counts for nothing unless it was **shown to say NO first**.

Same session, same shape, four times in my own tooling: a gate-diff printing `0`
for a job that had not run; an `echo` claiming "re-triggered" after an HTTP 422;
`.github@main` called green off `pending=7`; and the above.

## ⚠️ CI-instrument traps, all measured

- **A check-run whose name contains an unexpanded `${{ }}` is NOT a job** — a
  placeholder from a run that died before matrix expansion. `cancelled`, maps to
  nothing, inflates any grep count. Produced "all 6 PHPUnit cells red" when all
  six were `success`.
- **`?per_page=100` truncates** — one repo carries **125** check-runs. Compare
  `total_count` to rows received and **refuse**; use `--paginate`.
- **GitHub's SECONDARY rate limit is burst-rate and invisible in
  `gh api rate_limit`** — 403s while it reported **4 853/5 000** remaining.
  Poll ≥120 s apart, never two loops at once.
- **`/runs/<id>/jobs` serves only the LATEST attempt** — a rerun destroys the
  earlier verdict. **Pin the job id.**
- **`jobs=0` has two causes**: an unparseable workflow (run named after the *file
  path*, `failure`) vs a concurrency cancellation. And **a missing input parses
  fine** — a deleted config key gave `jobs=41`, all green, E2E `skipped`:
  **quieter than the outage it replaced.**
- **`grep -vP '^\x1b\[36;1m'` does NOT strip echoed step source** — Actions puts
  the ISO timestamp *before* the escape. Use `^\S+ \x1b\[36;1m`. **A CI log
  contains the script as well as its output**; one carried a *fictional* coverage
  pair showing a 0.05 % drop.
- **A `select(...)` printing nothing is indistinguishable from an unreadable
  read.** Count bytes, `total_count`, rows and completed **separately**, and
  **assert the row you are judging exists BY NAME**.

## 🔑 THE TWO RUN MODES CAN DISAGREE, AND THE ONE SAYING "FINE" MAY BE THE ONE THAT CANNOT TELL

A test double declaring `: mixed` made an incompatible override a **legal
covariant declaration** locally — clean 2 233-test tally — while CI, loading the
real class, refused and **died without printing a summary**. **Fix the stub before
you can fail-first.**

Related: **a local suite 2.5× redder than CI is a DIFFERENT suite, not a worse
one** (551 errors local vs 214 in CI — the bootstrap mapped the contract at
`tests/Stubs/`, CI clones the real app). **Reproduce CI's exact tally before
quoting any local "N broken".**

## 🔑 "0 FOUND" LOOKS THE SAME WHETHER IT NEVER RAN OR RAN TO COMPLETION

A spec censused background jobs **after** running the worker — and a `QueuedJob`
is **deleted once it executes**. `0 RunExportJob` meant "never enqueued" *and*
"completed successfully", the two states it existed to distinguish.

## 🔑 A SKIP WHOSE STATED REASON IS UNTRUE IS AN INVISIBLE PASS

And **a stable skip count is compatible with every reason underneath it
changing** — two gates in series, de-racing the first hands control to the second.
**Compare recorded skip REASONS, not tallies.** Reasons live in the
`playwright-report` artifact: base64 blob in `index.html` → ZIP of JSON →
`{"type":"skip","description":…}`. ⚠️ Each annotation sits at **three** JSON
paths, so a recursive walk **triple-counts**.

⚠️ Two skips were invisible to *both* instruments because they **errored in
`setUp()` before reaching their own skip statement** — neither a count diff nor a
reason diff could see them.

## 🔴 A CHECK-RUN'S NAME NAMES THE JOB, NOT THE STEP THAT FAILED — found twice, same night

A red **`PHPUnit (PHP 8.3, …)`** cell was **not a test failure**. The job printed
**`OK (1687 tests)`** and then **exited 1** — because the *coverage ratchet runs as a step inside
the PHPUnit job*. Two independent crews hit this on two repos in one night (hermiq#341,
docudesk#626, where it also dragged `Quality Report` red as the aggregate).

🔑 **Taking the cell name at face value aims the fix at the wrong target entirely** — you go
hunting a broken test that passed. **Read the failing STEP, never the job name.** And note the
same shape upward: a red aggregate (`Quality Report`) is a roll-up whose cause lives elsewhere.

## 🔑 PROVE A MERGE CONTRIBUTED NOTHING BY COUNT, NOT BY COLOUR

After a merge, the sha showed a red `Hydra Gates`. The clean proof it was not this merge's doing:
**gate-16 read 484 before and 484 after.** A count that did not move is evidence a colour cannot
give you — colours on a shared sha have more than one owner (see the beta-release PR trap above).

## 🔴 A DIFF-SCOPED GATE CANNOT SEE AN UNTRACKED FILE — "65/65 PASS" OVER A SMALLER SCOPE

Local run: **65/65 applicable gates, RC=0.** CI then failed `gate-16` with **5 findings, all in
one file** — a new component that was still **untracked**. A diff-scoped gate enumerates
`git diff`, and **`git diff` does not list untracked files.** Every gate really did run; the
*scope* was short by exactly the file the change added.

⚠️ **The COVERAGE line does not betray this** — it reports gates run, not files considered. Same
family as *"`[OK] No errors` is ALSO what a ZERO-FILE run prints"*, but sneakier: here the count
is non-zero and correct, just taken over the wrong set.
🔑 **`git add -N` (or check `git status` for untracked) BEFORE trusting any diff-scoped local
gate run.** The most dangerous file to omit is the one you just created — it is the only file
guaranteed to be unreviewed.

## ⚠️ A HELPER WITH AN OPTIONAL LOG PATH WROTE ITS LOG INTO A SOURCE FILE

`check_spec_anchors.py` takes the log path as `argv[1]`. Omit it and `argv[1]` becomes **the
first source file**, which the helper then overwrites with its own log. Caught only because
`git status` showed a modified file nobody had edited. **An argument that silently shifts
position is a destructive default.**

## ⚠️ Merge discipline

- **`--admin` does not override a conflict.** Verify a merge by re-reading
  `.merged`, never the exit code.
- **A squash creates a commit no CI run ever tested** — a PR's green run is
  evidence about the **merge ref**; read the branch's own push run after.
- **`workflow_dispatch` measures the BRANCH ALONE**; to clear staleness, merge
  `origin/development` **into** the branch.
- **A stale branch has the SAME CI signature as a regression** — only the file
  list separates them. A 48-file `lib/` PHP diff cannot introduce a string in a
  `src/*.vue`.
- **The moved base may be in ANOTHER REPOSITORY** — apps whose CI clones a
  sibling at run time go red with no commit of their own. Four seconds decided one.
- **`INTRODUCED: none` is the trustworthy half**; base drift only *adds* false
  entries. Never claim `FIXED` for a gate the PR did not target.
- **Nine duplicate-work collisions in one session.** Look for in-flight branches
  first. ⚠️ "Take theirs" assumes the two changes agree: one spec assertion
  *"SHALL NOT declare a cancellation method"* would have merged clean into a repo
  that had just declared one. **Prose is the half of a diff git cannot check.**

Related: [[gate-helper-writes-a-log-not-an-exit-code]] ·
[[cancelled-is-not-failed-and-red-bases]] ·
[[my-own-merge-guard-read-empty-as-pass]] ·
[[declaring-read-only-authorization-denies-writes]]
