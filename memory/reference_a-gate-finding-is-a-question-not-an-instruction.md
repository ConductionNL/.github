---
name: a-gate-finding-is-a-question-not-an-instruction
description: gate-57 named 7 "orphaned write capabilities"; wiring all 7 would have shipped a route that deletes tamper-evident audit records
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

# A gate finding is a question, not an instruction

**Happened 2026-08-29** in openregister. `gate-57 orphaned-write-capability`
listed seven service methods with no production caller. The obvious reading —
"wire them up" — was wrong for **four of the seven**, and dangerously wrong for
two.

Investigating each produced *three different answers*:

| Answer | Methods | Why |
|---|---|---|
| **False positive** | `flushSearchTrails`, `flushAll` | Already wired via `register_shutdown_function([$this, 'x'])`. The gate greps for `->method(` and cannot see an **array callable**. |
| **Must NOT be wired** | `deleteLog`, `deleteLogs` | The spec has a requirement titled *"Audit trail entries MUST NOT be deletable or modifiable"* — hash-chained, 10-year retention. The controller already returns HTTP 405. Wiring them would have shipped a route that silently breaks a tamper-evident log 56% of government tenders require. |
| **Genuinely unreachable** | `approveTransferList`, `updateFileMetadata`, `importCsvValueList` | Real capabilities with no way in. `create()` dispatched only `approved` transfer lists and *nothing could approve one* — the whole e-Depot flow was unusable. |

## The rule

**Before acting on a gate finding, read what the code DOES and what the spec
SAYS about it.** A gate reports a mechanical property ("no caller"); it cannot
tell you whether the remedy is a route, a deletion, or nothing at all.

Three cheap checks that decided every case here:

1. **`@spec` tag** — does it point at a live `specs/` requirement, or at an
   archived `changes/` dir? (The forbidden pair pointed at a retrofit change.)
2. **Grep the spec for a prohibition** — `MUST NOT`, and read the routed
   controller. A 405 stub is the codebase telling you the answer.
3. **Cross-app grep** — a method called by another repo via duck typing looks
   orphaned locally. (None were here, which is what made deletion safe.)

## The tell that the wiring was *meant* to exist

`TransferController` already **imported** `TransferListService` without
injecting it. An unused import is a started-and-abandoned wiring, and a good
signal that "unreachable" is a bug rather than a design.

See also [[fixing-one-instance-of-a-defect-class]] and
[[a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction]].
