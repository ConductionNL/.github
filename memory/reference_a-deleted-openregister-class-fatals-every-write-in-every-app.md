---
name: a-deleted-openregister-class-fatals-every-write-in-every-app
description: "OpenRegister #3302 deleted ApprovalChainMapper; buildiq constructor-injected it into a listener registered globally on ObjectCreatedEvent, so EVERY object write in EVERY app 403'd. CI was green for hours."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-09-02T11:01:20.282Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **A leaf app that CONSTRUCTOR-INJECTS an OpenRegister class turns an
upstream deletion into an instance-wide outage.** Not "that feature breaks" —
every write, in every app on the instance.

Measured 2026-09-02. OpenRegister #3302 (flow-approval-consolidation) deleted
`ApprovalChainMapper`. buildiq's `AutomationApprovalTriggerListener` took it as a
constructor parameter, and the listener is registered on `ObjectCreatedEvent`
with **no register or schema filter**. Nextcloud must construct the listener to
dispatch the event, DI cannot resolve the missing class, so the write fails:

```
403 {"error":"Could not resolve OCA\OpenRegister\Db\ApprovalChainMapper!
     Class ... does not exist"}
```

I hit it creating an **opencatalogi** object. The Newman log carried **165** of
them, with 500s on endpoints that have nothing to do with approvals.

🔑 **The fix is the pattern, not the class swap.** Reach for an OpenRegister
collaborator at CALL time, behind a guard — never as a constructor type:

```php
private function orService(string $fqcn): object {
    if (class_exists($fqcn) === false) {         // @codeCoverageIgnore — stubs make this true
        throw new RuntimeException('... not available on this instance.');
    }
    return $this->container->get($fqcn);
}
```

Then every call site already wrapped in try/catch degrades to a logged warning.
⚠️ A listener is built from the **SERVER** container, which never carries an
app's `registerServiceAlias()`, so a published INTERFACE cannot be
constructor-injected there at all — apps already know this and write it in their
own docblocks. The rule is the same, the reason is just more visible.

🔴🔥 **CI stayed GREEN for three hours after the deletion, and would have stayed
green indefinitely**, for two independent reasons:

1. buildiq's last run predated the OR merge. **A green badge is only as fresh as
   its run** — check `createdAt` against the upstream merge time.
2. `tests/stubs/openregister-stubs.php` still declared all four deleted classes.
   The suite was passing against **stubs of classes that no longer exist**. A
   stub set that outlives its upstream cannot fail. See
   [[addmethods-invents-the-method-so-the-test-cannot-fail]].

🔑 **Ask upstream for the retirement contract before migrating.** #3302 shipped
`tests/fixtures/approval-consolidation/retired-approval-surface.json` listing
every retired class, route and event, and saying a gate reads it — "an app
registering a listener for one of these classes is a BROKEN INTEGRATION finding".
It also ships `hitl-retirement-inventory.json` mapping each old field to its new
home. ⚠️ That inventory covered openconnector only; buildiq was an **untracked
casualty**. Being absent from the plan is not being unaffected.

🔑 **Migration shape for this particular retirement:**
`ApprovalChain` row → declaration in the schema's
`x-openregister-approval-chains`, compiled by
`ApprovalChainAnnotationInstaller::compile()`, opened by
`TaskSequenceService::provision()`. Dedupe moves from `(chainId, objectUuid)` to
`(templateId, objectUuid)` — equivalent, because the template id is a pure
function of schema + chain name. Frontend: `/api/approval-steps/{id}/approve`
→ `POST /api/flow-tasks/{uuid}/complete {outcome}`. ⚠️ A **rejecting outcome
refuses an empty comment**, and the task list answers a bare array OR a
`{results}` envelope — the old `Array.isArray(d) ? d : []` renders an empty list
rather than an error.

⚠️ **Gap found while migrating**: `TaskSequenceService::advance()` dispatches
`TaskSequenceCompletedEvent` on approve; `close()` (reject/terminate) dispatches
NOTHING, so a consumer cannot observe a rejection. openregister#3331.

Fixed in buildiq#653; the residue is tracked on buildiq#651.
