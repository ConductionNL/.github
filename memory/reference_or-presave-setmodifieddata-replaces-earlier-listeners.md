---
name: or-presave-setmodifieddata-replaces-earlier-listeners
description: "OpenRegister ObjectCreating/UpdatingEvent::setModifiedData() REPLACES what an earlier pre-save listener set; two listeners on one schema silently drop each other's stamps unless each merges getModifiedData()."
metadata:
  node_type: memory
  type: reference
  modified: 2026-11-02T11:30:00.000Z
  hub: or-gotchas
  visibility: public
---
# setModifiedData() replaces, it does not merge

OpenRegister dispatches the pre-save event to every listener, then reads `getModifiedData()` ONCE and merges it into the object (MagicMapper ~8573/8728). `setModifiedData(array)` assigns, so the LAST listener to call it wins.

Found 2 Nov 2026 in humaniq (lane HM9): on Expense, TravelAmountListener, ApprovalDecisionStampListener and ExpenseRouteListener all set data without merging. A submit lost the calculated mileage amount; an approve without a route lost `approvedBy`/`approvedAt` (so the approvals inbox's decided view missed it). Fixed in humaniq#773 with `array_merge($event->getModifiedData(), $stamps)`.

Rule: every pre-save listener calls `$event->setModifiedData(array_merge($event->getModifiedData(), $mine))`. A listener that must have the final word (an approver stamp) is also subscribed LAST in boot() (humaniq#771 put ExpenseManagerStampListener at the end of registerExpensePayrollListeners and pinned the order in TravelListenerWiringTest).

Test it with a chain test: run the real listeners on ONE event in boot order and assert every listener's fields survive. Single-listener unit tests cannot see this.

Related: [[or-gotchas]]
