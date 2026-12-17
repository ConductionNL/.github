---
name: a-css-class-rename-in-a-shared-lib-breaks-consumers-silently
description: nextcloud-vue 2.15.0 renamed the canvas node class, breaking three apps' E2E and silently killing an error-styling rule — nextcloud-vue#752
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

🔴🔥**A CSS CLASS IS A PUBLIC CONTRACT. RENAMING ONE IN A SHARED LIB BREAKS
EVERY CONSUMER THAT SELECTS IT — AND NOTHING WARNS.** nextcloud-vue 2.15.0
rewrote the canvas onto Vue Flow, moving the node from `CnGraphCanvas.vue`'s
**`.cn-graph-canvas__node`** to a new `CnFlowNode.vue`'s **`.cn-flow-node`**.

- openregister#2815, integriq#1548, pipelinq#1411 all select the OLD class to
  assert the canvas rendered. All three went red on the same lockfile refresh —
  which made it look like a **dependency** problem, not a rename.
- ⚠️**the old class still appears in the shipped CSS and source maps**, so from
  outside it looked untouched. Consumers pin `^2.8.0`, which permits the move.

🔑**AND IT KILLED A STYLE RULE NO TEST WATCHED.** `CnFlowDetail` still marks
unrecognised steps `.cn-flow-detail__node--unknown`, but the rule painting them
keys off `.cn-graph-canvas__node:has(...)`. Since 2.15.0 nothing carries that
class, so **the red border for unknown steps silently stopped appearing.**
Found only while checking whether re-adding the class would apply stale styling.

Fixed by keeping the old class as an unstyled alias (nextcloud-vue#752), which
restores both. 🔑**when a rewrite renames a selector, grep the OWN stylesheet for
the old name before deleting it — a `:has()`/descendant rule keyed on it goes
dead without erroring.**

## Blast radius: exactly one orphan, and only the conjunction was broken

Audited every `cn-graph-canvas__*` selector surviving in 2.15.0's source:

| selector | styled | emitted | |
|---|---|---|---|
| `cn-graph-canvas__control` | 3 | 4 | fine |
| `cn-graph-canvas__controls` | 1 | 1 | fine |
| **`cn-graph-canvas__node`** | **1** | **0** | **orphaned** |

🔑**NO INSTRUMENT IN THE STACK WATCHES CONJUNCTIONS.** The marker class
`.cn-flow-detail__node--unknown` is still applied, so the markup looks right.
The rule `.cn-graph-canvas__node:has(.cn-flow-detail__node--unknown)` is still
present, so the stylesheet looks right. Only the pair is broken — and a linter
checks each side alone. The unknown-step warning simply stopped rendering.

🔑**FOUND BY ACCIDENT, GUARDING AGAINST A DIFFERENT RISK.** I only looked
because I was checking whether re-adding the class would apply *stale* styling.
There was no procedure that would have caught it, and **the fix makes it
invisible again** — once the alias restores the selector, nothing records that
the warning was dark for several releases.

⚠️**A DEAD SELECTOR LEFT IN THE SHIPPED CSS MAKES THE CONTRACT LOOK INTACT FROM
OUTSIDE.** `cn-graph-canvas__node` is still in 2.15.0's `dist/*.css` and source
maps. That is why the "duplicate `@vue-flow` instance" hypothesis survived so
long: grepping the package for the class finds it, so the rename does not look
like a rename. **Grep for what EMITS a class, not for the class.**

## The full tally — four contract changes, found one at a time

Each fix moved the failure one step deeper into the spec, revealing the next:

| # | contract | before | after | caught by |
|---|---|---|---|---|
| 1 | node class | `.cn-graph-canvas__node` | `.cn-flow-node` | 3 apps' E2E |
| 2 | edge class | `.cn-flow-detail__edge` | `.vue-flow__edge` | 2 apps' E2E |
| 3 | node accessible name | node **id** | derived label | 1 app's E2E |
| 4 | **keyboard-connect edge reaches the saved model** | yes | **NO** | only after 1-3 fixed |
| — | unknown-step error border | painted | silently dead | **nothing** |

🔴🔥**#4 IS A REAL REGRESSION, NOT A MOVED NAME: THE CANVAS DRAWS AN EDGE THE
SAVED MODEL DOES NOT HAVE.** `toHaveCount(1)` on `.vue-flow__edge` passes, then
the server refuses the run — *"node has no outgoing edge and does not end the
flow"*. A user connects two steps by keyboard, sees the edge, saves, and gets a
flow the server will not run, with an error naming a node rather than the
missing connection. 🔑**the canvas and the model disagree, and the canvas is the
one the user believes.**

🔑**#3's derived label is LOCALE-DEPENDENT**: an unnamed node with no config
announces `t('not configured')`, so any assertion on it is green in CI's locale
and red on a Dutch instance. The fix belongs in the FIXTURE (seed a `name` —
`nodeLabel()` returns `node.name` first), not in the assertion. And "not
configured" describes STATE, not identity: a canvas of unnamed nodes announces
"not configured" repeatedly with nothing to tell them apart (WCAG 4.1.2).

🔑**HAD THOSE SPECS SELECTED SLIGHTLY DIFFERENTLY, OR NOT EXISTED, the rewrite
would have shipped a canvas that draws edges the server rejects — and nothing
would have said so.**

## Item 4 diagnosed: the write path does not exist

`CnFlowNode.onConnectKey()` calls **Vue Flow's own `addEdges()`** (via
`useVueFlow`), which writes into Vue Flow's internal graph — that is why the edge
draws and why a `.vue-flow__edge` count of 1 is honest. And the component tells
nobody: **`emits:` is absent and `$emit` appears zero times** in `CnFlowNode`.

The asymmetry is exact and one-sided:

```
READ:  host flow.edges (from/to) -> canvasEdges getter -> Vue Flow {id,source,target}
WRITE: keyboard connect -> addEdges() -> Vue Flow internal state.  FULL STOP.
```

The host's `edges` is never touched, so the save serialises a model with no edge
and the server is right to refuse it. ⚠️**whatever restores the write path must
map BACK** — the host speaks `from`/`to`, Vue Flow speaks `source`/`target`, and
`canvasEdges` only goes one way today.

🔑**A ONE-WAY ADAPTER IS INVISIBLE UNTIL SOMETHING WRITES.** The read mapping was
deliberate and commented; the write mapping was never written, and nothing in
the type system, the linter or the unit tests notices a missing direction.

## ✅ Item 4 FIXED — nextcloud-vue#760, merged to development

`CnFlowNode` now declares `emits: ['connect']` and emits Vue Flow's
`{source, sourceHandle, target, targetHandle}` instead of calling `addEdges()`;
`CnGraphCanvas` wires `@connect="onConnect"` on `<CnFlowNode>` so keyboard and
pointer converge on one handler and the host stays the single source of truth.
`addEdges` was dropped from the `useVueFlow()` destructure so the wrong path is
not in scope to reach for again.

🔑**THE CONTRACT WAS ALREADY DOCUMENTED — it was true of the intent and false of
the code.** `CnGraphCanvas.onConnect`'s docblock read *"@event connect A new
connection was made, by pointer OR by keyboard."* That made the fix repair
rather than a design decision, which is what justified touching a public
component unilaterally.

🔑**THIS CANNOT BE PROVEN BY A UNIT TEST — the defect is that a unit-level
`addEdges()` SUCCEEDS.** Mount, press `c` twice, assert an edge in Vue Flow's
graph: green before and after. The bug lives in the gap between Vue Flow's graph
and the host's model, and a unit test with no host cannot see a gap on the host
side. Only the app-level E2E could.

⚠️**`check:docs-fresh` runs `prebuild:docs` then `git diff --exit-code` over
`docs/components/_generated/`** — declaring an `emits` makes the committed
generated page stale and fails the build.

## ✅ CLOSED end-to-end 2026-08-25 — and a fifth break behind it

`nextcloud-vue@2.16.0` carries #760. Verified against the published tarball, then
rolled out: **openregister** (#2815 lock + spec fixes, **E2E SUCCESS 44/44**;
#2842 pins `^2.16.0` so the range, not just the lock, holds the floor) and
**pipelinq** (#1420, 44/44). 🔑**the lock alone is not the fix — `^2.8.0` would
let a fresh install resolve back to a broken version.**

⚠️**integriq is STILL on 2.15.0** — its bump (#1573) is blocked, and not by
anything canvas-related.

🔴🔥**A FIFTH BREAK, CROSS-APP AND INVISIBLE TO BOTH SIDES' CI.** openregister
made `runAs` mandatory on schedule triggers (94a0d1c5, 22:44:10) and added
`IUserManager` to `TriggerScheduleNode::__construct`. integriq constructs that
class **directly across the app boundary** and its `JobToFlowGenerator` emits
configs openregister now rejects:

> *A schedule trigger must carry a "runAs" … the flow's owner is not used as a
> fallback — authoring a flow is not consent to unattended execution as its
> author.*

🔑**NEITHER SIDE COULD HAVE CAUGHT IT.** openregister's own tests construct it
correctly (green, merged legitimately); integriq's last run was **22 minutes
earlier** (green, against the previous openregister). The break appeared on the
next integriq run, on an unrelated PR. **A direct `new` on another app's class,
and a config contract asserted across the boundary, are compile-time
dependencies with no compile-time check** — the apps are built and tested
separately.

Constructor fixed (integriq#1573). The `runAs` half is a DECISION, not a repair —
filed as **integriq#1574**: emit a runAs (and whose? a background job has no
session, which is exactly what openregister refuses to guess), or accept that a
generated flow is a reviewable draft and the test's premise is what is now wrong.
