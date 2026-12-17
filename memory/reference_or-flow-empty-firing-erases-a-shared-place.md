---
name: or-flow-empty-firing-erases-a-shared-place
description: "Two OpenRegister flow traps that each report `completed` while losing the item: a branch firing EMPTY overwrites another branch's output place, and `onError` inside `config` is read by nobody for openregister/hermiq nodes."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-14T18:03:19.042Z
  hub: evergreen-refs
  visibility: public
---

2026-08-14. hydra #563, openregister #2488.

## 🔴🔥🔥 A BRANCH THAT FIRES EMPTY ERASES ANOTHER BRANCH'S ITEMS

`FlowItemPlacement::advanceItems()` does `$placeItems[$to] = itemsForOutput(...)`
for every output of a firing node. An **assignment**, not an append — and it
runs on firings that produced NOTHING. Every node fires every pass, most as
`in 0 out 0` heartbeats. So a node sharing an output place with a branch
scheduled later in the same pass has its items replaced with `[]`.

    built-gate     in 1 out 1   item tagged output: "build-blocked"
    verdict-gate   in 0 out 0   heartbeat, ANOTHER branch
    build-blocked  in 0 out 0   nothing arrived

🔑 **The routing was CORRECT** — the run log's own `output` envelope showed
`output: "build-blocked"`. The loss is purely in PLACEMENT. Run says
`completed`, the router says `in 1 out 1`, the starved consumer says
`completed`. **The only trace anywhere is an `in 0` on a node you weren't
watching.**

⚠️ **Convergence is NOT the problem; ORDER is.** `dequeue` takes FOUR incoming
edges and works, because the engine visits it directly after each predecessor.
The real rule: **no two branches of one pass may write one place with the
consumer scheduled between them** — not a property visible on a canvas.

✅ **FIXED IN THE ENGINE — or#2489, merged 2026-08-14.** `advanceItems()` now
returns early when `$items === []`, clearing only its inputs. Proven three
ways: the unit test fails on exactly the target assertion when the guard is
neutralised (the other three still pass); and live, by deliberately restoring
the shared node — `built-gate in 1`, `verdict-gate in 0`, **`build-blocked in
1`** → dequeue/unlock/release all 1.

⚠️ **KEEP THE PER-BRANCH NODES ANYWAY.** A flow definition is portable and an
engine version is not — the same JSON is seeded onto instances whose
OpenRegister predates the fix, where a shared place still loses the item
silently. One writer per place costs four lines and is right on every engine
(hy#565).

🔴 **IT BIT THE SAME SESSION TWICE.** After fixing `build-blocked` I "fixed"
`spec-gate`'s default by pointing it at the existing `flag-unspecced` — the
obvious fix — and `spec-exists-gate`'s heartbeat ate that item too. **The fix
had only moved where it was invisible.**

## 🔴🔥🔥 `onError` IN `config` IS NOT A WEAKER POLICY — IT IS NO POLICY

`FlowEngine::outcomeForFailedStep()` reads `$step['onError']` and
`FlowTokenRouter::stepFor()` returns the **NODE**. So the engine reads
`node.onError` and NEVER `node.config.onError`.

⚠️ **openconnector's `SourceCallNode` reads `config.onError` ITSELF** (~line
357) and handles the error internally, so the engine never sees a throw —
which is why a source-call works with it there, and why the wrong placement
**looks correct by example**. hermiq/openregister nodes THROW: only the
engine's policy decides.

## 🔑 THE GUARD THAT NAMES BOTH TRAPS WAS DEAD — MEASURE COVERAGE, NOT VERDICT

`hydra/scripts/test-flow-definitions.sh` already had a route-target check AND
a dialect check that catches the `onError` placement **by name**. Both read
`.edges[] | select(.type != "")` — the **pre-inversion** shape. Since routes
became NODES: **18 route nodes across 8 flows, checked 0 times.**

🔑 **Third death for that one check** — first a jq `index(.)` rebinding the
dot, then a `grep -q` SIGPIPE race, now a data-shape migration. All three look
identical from `[OK] every flow definition is structurally sound`.

⚠️ Ported to nodes it found four STALE table entries, each verified against
source: `object-write` reads `permanent`, `flow-state` reads `leaseSeconds`,
`workload-step` reads `llmCredentialId`, and `openregister.end` was absent
entirely.

## ⚠️ MERGED IS NOT DEPLOYED

`claim-slot` sets `leaseSeconds: 5400`, or#2486 is MERGED — and there are
**zero occurrences of `leaseSeconds` in the running `FlowStateNode`**, because
the shared checkout sits on an older `feat/` branch. A stranded slot is held
**indefinitely**, not ninety minutes. I had written the 90-minute recovery
into a flow comment as fact.

## 🔴🔥🔥🔥 THE GUARD VALIDATES THE REPO — THE REPO IS NOT WHAT RUNS

2026-08-14. Swept every LIVE flow on the instance against `hydra/flows/*.json`:
**NINE of twelve had drifted**, and **FIVE carried route outputs naming EXITS
instead of PLACES** — `safe`, `go`, `clean`, `dispatching`, `retryable`. Those
are PRE-INVERSION definitions; the instance had never been re-seeded.

    live  tip-gate: safe / moved-away        repo: make-tree / stop-moved
    live  gate:     go / no-go               repo: go-stop / no-go-stop
    live  verdict:  verdict-ok / -missing    repo: release / release-refused

🔑 `advanceItems()` matches the item's output TAG against the destination PLACE
name. A tag naming an exit matches nothing, so **every one of those flows
dropped its item at the first route, silently, reporting `completed`.**

⚠️ **`hydra-commit-by-api` had therefore NEVER committed anything** — which is
why every `hydra.json` in the fleet was written by the shell pipeline the flows
replaced, and why the gap went unnoticed for months. Same for
`hydra-dispatch`, `hydra-retry-escalate`, `hydra-applier`.

🔑 **`test-flow-definitions.sh` was green throughout, correctly** — it reads the
FILES. A green definition suite says nothing about the instance. **Re-seed after
every change; diff live-vs-repo whenever a flow behaves as if its items
vanish.**

## 🔑🔥 `openregister.sub-flow` CONSUMES ITS ITEM AND EMITS NOTHING

`in 1 out 0`, always — it returns what the CHILD produced, and a child ending on
an end node produces nothing. So a sub-flow node **cannot sit mid-chain**: I
wired `record-stage` between `open-pr` and `dequeue` and the unwind died —
`dequeue`/`unlock`/`release` never fired, issue kept `build:queued` beside
`build:pass`, lock and slot stranded. Put it AFTER the state it describes is
already unwound.

## Operational

- ⚠️ **GitHub search lags a fresh label** — `find-work` saw `0 queued`
  seconds after the label was added; it appeared on retry.
- 🔑 Runs sit `queued` until `OCA\OpenRegister\Cron\FlowRunWorker` ticks;
  drive it with `occ background-job:execute <id> --force-execute`.
- 🔑 A cheap positive control for any workload node: point `ref` at a branch
  that does not exist — it throws in ~60s, no model tokens.
- ⚠️🔥 **A grep class can have a blind spot exactly where the answer is.**
  Extracting failing gates with `\[gate-[0-9]+\] [a-z-]+: FAIL` silently
  dropped **`e2e-coverage`** — `[a-z-]+` cannot match the digit in `e2e`. The
  job said `5 gates failed`; my list had 4. 🔑 **Reconcile your extraction
  against the tool's OWN total before comparing sets.**
- 🔑 **Moving app checkouts forward can demand a migration.** Fast-forwarding
  the fleet bumped `doriath` 0.2.27→0.2.28, `needsDbUpgrade` flipped true and
  every API went **503**. Read the migration first (this one was purely
  additive — one new table), then `occ upgrade`. It also prints
  `Disabled incompatible app: <x>` — check afterwards which apps are actually
  disabled rather than trusting the line.

Related: [[or-flow-node-traps-that-report-completed]],
[[hydra-builds-the-completed-flow]],
[[verification-instruments-that-truncate]].

**A related loss, fixed 2026-10-01 (openregister#4234):** when several steps fed one node without a `join` (24 parallel GitHub search shards into one tail), `advanceItems()` REPLACED the output place's items on each firing, so the node received only the last shard's items (1 instead of 3 in the live probe). It now appends. Still open per the PR: an exit the token did not take is still cleared, which can erase another branch's items on a shared place.
