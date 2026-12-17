---
name: or-flow-node-traps-that-report-completed
description: "OR flow-engine traps that each produce a step logging completed / itemsIn 1 / itemsOut 1 while doing nothing: object-write without `output` REPLACES the item json, flow-state slots leak with no reaper, and a verdict node that adds a label without removing the queue label re-picks one issue forever."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-13T07:45:00.081Z
  hub: evergreen-refs
  visibility: public
---

2026-08-13, fixing hydra's sequencer (hydra#542, openregister#2467/#2468).

🔑🔥🔥 **Every trap below produced a step that logged `completed`, `itemsIn 1`,
`itemsOut 1` — and did nothing.** `itemsIn/itemsOut` is the discriminator
between work and a heartbeat, and here it says "work" for all of them. The only
thing that separated them was reading the step's OUTPUT JSON KEYS.

## 🔴🔥🔥🔥 `openregister.object-write` WITHOUT `output` REPLACES the item json

Not merges — **replaces**, with `{deleted, register, schema, uuid}` (or the
written record). Everything the item carried is gone from that point on.

I added an `unlock` delete node between the verdict and `release` and omitted
`output`. Two steps later `release` had neither `slot` nor `repo`, so it freed
nothing and returned `released: false` — while logging `completed / in 1 / out 1`.
The pool filled to capacity 3, every slot held by one repo, and the next tick
routed to `stop-full`: **a queue that looked busy and was empty.**

    unlock   OUT keys: ['deleted','register','schema','uuid']   ← slot, repo destroyed
    release  IN slot=None repo=None  →  released: False

✅ `lock-issue` in the same flow already carried `"output": "lock"` — the working
example was four nodes away. **Every write node on a path whose LATER nodes need
the item must name an `output`.**

🔑 The diagnostic that found it: print `sorted(output.items[0].json.keys())` per
step and watch where the key set COLLAPSES.

## 🔴🔥 `openregister.flow-state` slots LEAK, and locks have a reaper while slots do not

A run that stops between `claim` and `release` holds its slot forever. A lock
conflict does exactly this (`onError: stop` skips every later node). One slot
was held by a dead run for **7.5 hours**. Once capacity is reached every tick
routes to `stop-full` and reports `completed`.

⚠️ **A leaked slot and a genuinely busy pool are indistinguishable from outside.**
Read `oc_openregister_flow_state.state` and compare `since` against now.
Filed openregister#2468 asking for a LEASE/TTL on the claim (`since` is already
recorded) rather than a slot reaper — a TTL cannot itself be forgotten.

## 🔴🔥🔥 A verdict label is not a queue label

`advance`/`advance-failed` ADD `build:pass`/`build:fail`. Neither REMOVED
`build:queued`, and `find-work` searches on exactly that with `per_page: 1`. So
the head of the queue could never be consumed: run 56911 handled planix#248 to
completion, and 56912/56913 — the two ticks after — both died at `lock-issue`
with `already exists`. **Not idle, not broken: re-picking one finished issue.**
Both facts are wanted afterwards — the verdict says what happened, the ABSENCE
of the queue label says it is no longer waiting.

⚠️ Same defect now latent in a SECOND place: #541's `spec-gate` ends at
`refuse-unspecced` without dequeuing (hydra#543).

## 🔴🔥🔥 A soft-deleted tombstone holds its identifier FOREVER

The magic table's `_uuid` unique index has **no** `WHERE _deleted IS NULL`
predicate — its sibling `..._live_owner_idx` does, which is what makes the
omission visible:

    openregister_table_2428_5020_uuid_uq         UNIQUE (_uuid)                      ← no predicate
    openregister_table_2428_5020_live_owner_idx  (_owner) WHERE (_deleted IS NULL)   ← has one

Meanwhile the create path checks with `includeDeleted: false`, finds nothing,
and proceeds — so the caller is told `already exists` about an object **every
read reports as absent**. Fine for records; fatal for a CLAIM, whose id is a pure
function of the thing claimed (that IS the mutual exclusion) and so cannot be
varied per attempt. A claim that cannot destroy its own row is takeable ONCE.

✅ Fixed openregister#2467: `permanent` flag threaded
`ObjectWriteNode → ObjectService::deleteObject → DeleteObject::deleteObject →
delete()`, whose permanent path already existed. Boolean-only, refused on any
non-delete op, **default unchanged**.
✅ Operator escape hatch that needs no code: **`DELETE /api/deleted/{uuid}`**
permanently destroys a soft-deleted row. There is NO permanent-delete route for
live objects.

## ⚠️ Two more success-shaped wrong answers, same session

- **`/api/flow-runs?flow=<uuid>` is SILENTLY IGNORED**; only `flowId=` filters.
  The unfiltered response looks like a filtered one — I read lock-reaper
  heartbeats as sequencer runs.
- **Duplicate schema slug** → `agentflow` is BOTH 5012 and 5020; the `hermiq`
  register holds only 5020, resolution picked 5012, and
  `/api/objects/hermiq/agentflow` returned **200 total=0** while rows existed.
  A wrong pair 404s, an empty pair 200/0, a WRONG-SCHEMA-SAME-NAME pair also
  200/0 — nothing in the response separates the three. openregister#2470.

## 🔑 What the gates actually said about hydra's "failed builds"

Not broken — **mis-scoped**. `run-stage` asks for `--scope-to-diff` on a
DEFAULT-BRANCH checkout, so the base is HEAD, there is no push payload, and the
runner falls back to a **FULL-TREE AUDIT** (`SCOPE-FILE-COUNT: 95`, diff vs the
empty tree `4b825dc6…`). Three different planix issues → identical **exit 9**,
identical nine gates, because all three audited the same 95 files. The verdict is
a property of the REPO, not of the issue. Also `gate package: UNKNOWN`
(`HYDRA_GATES_PKG_SHA` unset) → verdicts unattributable across a window in which
`.github@main` took 5 pushes in 2 hours. hydra#544.

⚠️ And the stage runs the gate runner ONLY — it clones, lints and labels. It
never implements the issue, so no branch/commit exists for a diff to exist
against. "hydra handled an issue" today = "hydra audited the repo and stamped
the issue".

Related: [[hydra-has-no-database-repo-is-the-record]],
[[or-flow-parity-programme]].
