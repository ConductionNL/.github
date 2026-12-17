---
name: the-merge-gate-had-four-permissive-defects
description: "The parity tool that authorised 58+ fleet merges was wrong in four independent ways, every one of them permissive — and the fix for 'a check that did not run looks like one that passed' was itself a check that could not run"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-17T04:48:59.941Z
  hub: hub_gates-detection-logic
  visibility: public
---

Measured 2026-08-17. `parity2.sh` was the merge gate for a fleet-wide debt programme
across 18 repos. In one night, **three different parties each found a different
defect in it, and all four erred in the same direction: merge it.**

## The four

| # | found by | the defect | what it cost |
|---|---|---|---|
| D1 | crew D | failure set taken over **ALL rows on a sha** — a rerun base keeps its stale `failure` beside the later `success`, inflating the BASE set, and BASE failures are **subtracted** from INTRODUCED | hid `Hydra Gates` on hermiq#336 — **5 gates incl. `gate-5 route-auth`, on a PR adding 9 routes** |
| D2 | crew B | a PR **whose suite never ran** has no failing names ⇒ `INTRODUCED: none` | openregister#2524: **7 check-runs against the base's 47**, `quality` SKIPPED, graded clean |
| D3 | me | my *fix* for D2 queried `?head_sha=development` | see below |
| D4 | crew C | the base sha carries the push run **AND** any PR run sharing it (`Release: merge development into beta`) — union lets a **red beta run** stand in as "already red on base" | pipelinq: push run fully green, beta run red ⇒ false `INTRODUCED: none` |

**The unifying shape: A THING THAT WAS NOT MEASURED IS SUBTRACTED AS THOUGH IT PASSED.**
Set difference is the dangerous operator — `PR_fails - BASE_fails` treats *absent*,
*skipped*, *cancelled* and *fixed* as the same value.

## 🔴 D3 — the fix for "a check that did not run" was a check that could not run

I wrote the D2 guard against `actions/runs?head_sha=development`. **That parameter
takes a SHA. Given a branch name the API returns `total_count: 0`** — no error, no
warning. So the base list was empty, the loop had nothing to iterate, and the guard
**passed its subject by never examining it.** It printed a clean verdict on the exact
PR it had been built to catch — *twice* — while I "fixed" it by guessing at the cause
instead of printing the data.

🔑 **A new check is guilty until a POSITIVE CONTROL shows it emitting NO on a case you
already know is bad.** I had the known-bad case in hand (#2524) and still shipped two
versions that passed it.

🔑 **Stop guessing after ONE wrong guess.** Both wrong guesses would have been settled
by one `jq` over the raw response, which is what finally settled it.

## ⚠️ Sub-traps, each individually sufficient to produce a false pass

- **A run can EXIST on the sha and have graded nothing** — that `Code Quality` run is
  real, event `push`, conclusion **`skipped`**, zero job rows. *Existence is not
  measurement.* Requiring "a run exists" was my second wrong guess.
- **The check-run name prefix is the CALLER JOB ID, not the workflow name.**
  `quality / PHPUnit …` belongs to workflow **`Code Quality`**; `sync`, `unstable`,
  `release` are job ids too. **Never map a check-run to a workflow by name** — go via
  `actions/runs?head_sha=<sha>`, which carries `workflow_id` and `check_suite_id`.
- **Whether a workflow can appear on a PR is a FACT ABOUT THE WORKFLOW — ask the API**
  (`workflows/<id>/runs?event=pull_request&per_page=1` → `total_count`), never a
  hardcoded name list. ⚠️ **do NOT `--paginate` that query** — it walks thousands of
  pages and times out at 180 s; the answer is in page one's `total_count`.
- Only `failure` counted as failing. **`timed_out`, `action_required`,
  `startup_failure` are failures; `cancelled`/`stale` are UNMEASURED, neither.**
- A settle-watcher conditioned on **"nothing pending" alone** reports settled while a
  job has *not been created yet* — grading a gate that never ran as clean. Require
  **zero pending AND the row exists BY NAME.** (Found independently by two agents.)

## 🔴 The mechanism behind D4: A STANDING RELEASE PR POISONS EVERY BASE MEASUREMENT

The fleet keeps a permanently-open **`Release: merge development into beta`** PR. **Its head IS
`development`.** So its check-runs attach to `development`'s own sha — while its diff-scoped
gates are computed against **beta**, a different and older base.

One sha, `da458da8`, carried **two opposite verdicts**: the `push` run **green**, the
`pull_request` run **red**. Any tool reading `commits/development/check-runs` unions them and
sees a base **redder than it is** — the permissive direction, because a redder base *subtracts*
more from `INTRODUCED` and hides a genuinely introduced failure. openregister carries the
identical fixture (`#1711 base=beta`).

🔑 **On the BASE side, keep only check-suites from `push`-event runs.** A suite with no push
event is another PR's run that merely shares the sha.

## 🔑 An empty PR-side failure set is immune to all four defects

Every defect either inflates `BASE_failures` or mis-selects base rows, and
`INTRODUCED = PR_failures \ BASE_failures`. So a PR with **genuinely zero rows in any FAIL
class** — read **from one run id**, not a per-sha union — is safe regardless. The cheapest sound
answer when the tool is under suspicion. Better still: **the post-merge push run on
`development` confirms it directly, and that outranks any reconstruction.**

## ⚠️ Timing: measure BEFORE merging, not after

`parity` resolves the base fresh each call. Run it just after your own merge and the base it
compares against **is your merge commit**, with jobs still pending — yielding `⛔ NO VERDICT` on
a PR that was merged correctly. That is the wrong question, not a bad merge.

## 🔴 `$?` AFTER A PIPE REPORTS THE LAST STAGE — and it recurred *while auditing this very tool*

`bash parity4.sh … | grep -v cmd_run` then `$?` reports **grep's** status. It printed `exit=0`
for three runs whose real codes were **3, 2, 2** — with a `⛔ NO VERDICT` line sitting directly
above the `exit=0`. **The exit code of a REFUSING tool is exactly what a pipe discards**, so this
failure is silent *and* always permissive. Use `${PIPESTATUS[0]}` or capture to a variable.

## 🔑🔥 THE CONSTRUCTIVE ANSWER: AN INSTRUMENT CAN CATCH ITS OWN BLINDNESS IF IT HAS **TWO INDEPENDENT READINGS OF THE SAME QUESTION**

Every defect above is *"a zero that cannot be distinguished from a blind spot reads as a pass"*.
One instrument in the same programme solved it unaided. Ported to a new repo,
`check-integration-parity.sh` did **not** report "0 findings — pass". It refused:

> ✗ every rule had ZERO subject matter, yet gate-24 selected this repo as one that
> registers leaves. That contradiction means this checker failed to read what the
> gate can see.

🔑 **The refusal fires on the CONTRADICTION between the GATE'S SELECTOR and the CHECKER'S OWN
RULE COVERAGE — not on "zero registrations".** A repo that legitimately has none never reaches
that branch (the gate's `_skip … na` path handles it). It had **two independent readings of the
same question and compared them**, which is exactly what a single instrument reporting zero
cannot do.

⚠️ **Any "simplification" that drops the selector cross-check turns it back into a plain zero.**
Preserve the refusal branch.

Root cause it exposed: the repo registered via the **direct** form
(`integrations.register(...)`) while the checker matched only the `registerIntegration(`
**wrapper** — and **the gate's own selector already read both forms**, carrying a comment saying
matching only the wrapper *"made this gate produce a FALSE ABSENCE CLAIM"*. **The checker was a
generation behind its own gate.** Three sibling repos carried the same stale copy.

🔑 **And the discipline that goes with it — CHECK, DO NOT ASSUME A SECOND INSTANCE.** A sibling
repo showed the *identical surface shape* (`0 server faces, 1 JS registration`) that had been an
orphan elsewhere, yet was legitimate: its registration **spreads** the descriptor, so the id is
not a literal key, R1/R2 correctly run **zero** assertions and a *different* rule validates it
(`R1:0 R2:0 R5:1 R6:7`). Same shape, different mechanism — **the earlier finding did not
generalise, and only reading the rule-level assertion counts showed that.**

## 🔴🔥 A WATCHER NARROWER THAN ITS GATE MANUFACTURES FALSE READINESS

Three monitors reported **`CI SETTLED`** while the parity gate kept **refusing** — and both were
right:

```
PR   total=78  pending=0     <- what the monitor watched
BASE total=40  pending=1     <- what it did not
```

The PR head was quiet; **the BASE was still moving.** The gate refuses on pending on *either*
side, because **a base whose suite has not finished cannot supply the failure set `INTRODUCED` is
computed against.**

🔑 **The watcher asked "is the PR quiet?"; the gate asks "are BOTH sides quiet?"** A watcher whose
predicate is **narrower** than its gate's will keep announcing readiness for work the gate then
refuses — and **`SETTLED` reads a great deal like permission to merge.** Trusting the notification
over the instrument would have merged against an unmeasured base three times.

⚠️ **A moving base is the NORMAL state when several agents work one fleet**, not an edge case —
any watcher written against a quiet repo is wrong there by construction.

🔑 The general form: **an instrument that answers a NARROWER question than the one you are about
to act on is not a weaker instrument — it is a MISLEADING one, because its confident YES is about
something else.** Make every watcher's settle predicate **match or exceed** the predicate of the
decision it feeds.

## What the rebuilt gate must do

Refuse a verdict — not render a permissive one — unless: neither side truncated
(`total_count == rows`); zero pending both sides; **every workflow the base really ran,
this PR really ran too**; base rows restricted to **push-event suites**; latest row per
name; `${{ }}` placeholder rows dropped as not-jobs.

## Defect 7 (2026-08-17) — A BASELINE WITH ZERO JOBS PASSED THE "NO BLANK VERDICT" CHECK

The guard counted baseline jobs whose `conclusion` was blank. **A run with NO
JOBS AT ALL has zero blank ones**, so it sailed through — and a workflow that
failed to load produces exactly that: `conclusion: failure`, `jobs: []`.

Its failing set then reads EMPTY, so every job the PR fails looks NEWLY
INTRODUCED. Measured on planix#326: reported `REGRESS: fails jobs development
passes: Hydra Gates, Quality Report` — jobs the baseline had never run, let
alone passed. The PR was a strict improvement (2 failing vs 5).

🔑 **COUNT THE JOBS, NOT THE BLANKS.** `.jobs | length` must be > 0 before a
baseline is a baseline. This is the same "count the jobs" rule as
[[a-workflow-that-never-started-is-not-a-failing-job]] — I had written
it in memory as "a merge guard must require jobs > 0" and still shipped a guard
that didn't.

⚠️ **THE FALSE VERDICT WAS THE CONSERVATIVE DIRECTION** (refuse a good merge),
which is why it survived: a gate that wrongly REFUSES looks like caution. Both
directions are bugs. Positive-control a fixed gate on a repo with a real
baseline, or "require jobs > 0" degenerates into "refuse everything".

⚠️ **`development` gets BOTH a push and a PR run of the same sha, and the push
one can be CANCELLED by concurrency** — leaving the branch with no push verdict
at all. Cancelled is not failed and not passed; re-running to OBTAIN a verdict
is legitimate, unlike re-running to replace one.


Related: [[an-expression-of-a-pattern-matches-the-pattern]] ·
[[parity-not-green-is-the-merge-gate]] ·
[[my-own-merge-guard-read-empty-as-pass]] ·
[[cancelled-is-not-failed-and-red-bases]] ·
[[gh-cli-reports-absence-as-success]]
