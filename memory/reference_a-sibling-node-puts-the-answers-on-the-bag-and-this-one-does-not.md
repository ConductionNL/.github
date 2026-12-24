---
name: a-sibling-node-puts-the-answers-on-the-bag-and-this-one-does-not
description: "A flow task form's answers are validated and stored, then discarded, because only the portal node copies them onto the outcome bag."
metadata:
  node_type: memory
  type: reference
  originSessionId: 365c3c40-3880-4386-af4f-3e012b91d330
  modified: 2026-09-06T07:41:00.085Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`openregister.user-task` can declare a form (`formKind: fields`,
`formSchema`, `formFields`, `formAction`). The performer fills it in, the
values are validated against the subject schema, and they are written to
`task.responses`. **No later step can ever read them.**

`FlowTaskBridge::outcomeBagFor()` builds the bag with `taskUuid`, `state`,
`decided`, `outcome`, `rejected`, `comment`, `result`, `completedBy`,
`completedAt`, `performerType`, `assignee`, `onBehalfOf`, `mandate` — and no
`answers`. Meanwhile `PortalTaskNode.php:450` does exactly the missing thing:

```php
$bag['answers'] = ($task->getResponses() ?? []);
```

So the sibling node has always shipped the last hop and the main one never
did. `grep -rn "getResponses()" lib/` returns two hits total, and that
asymmetry IS the bug.

🔑 **Why nothing caught it.** The feature is tested at every step except the
one that matters: declaring the form, refusing a field the schema lacks,
rendering it, validating on completion, storing the values — each has a test.
None asserts that a **following step** can see the value. A test that the
data was *stored* is not a test that the data is *reachable*.

🔑 The general form: when two nodes do nearly the same job, diff their output
assembly rather than their inputs. `outcomeBagFor` vs `PortalTaskNode`'s local
bag is four lines apart and one key different.

Planned fix in [[flow-run-subjects-and-answers]] (openregister PR #3464), with
the explicit rule that `answers` is always present and sometimes empty, never
absent — otherwise every downstream expression needs two guards.

Related: [[the-node-i-tested-is-not-the-node-that-runs]].
