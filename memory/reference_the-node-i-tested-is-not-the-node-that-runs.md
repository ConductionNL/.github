---
name: the-node-i-tested-is-not-the-node-that-runs
description: "Two \"ask a person\" flow nodes exist; the Playwright-proven one appears in zero live flows, and the one that runs left 27 of 30 tasks answerable by nobody."
metadata:
  node_type: memory
  type: reference
  originSessionId: 365c3c40-3880-4386-af4f-3e012b91d330
  modified: 2026-09-06T07:40:46.045Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

Ruben asked, of a flow I had claimed was proven by Playwright: *"since none of
the assignees in the test flow seem to be users, how did you test setting a
task for a user and waiting for the user to respond?"* The honest answer was
that I had tested a different node.

**There are TWO ask-a-person nodes.** `openregister.user-task` (the engine's,
763 lines, five e2e legs in `tests/e2e/api-direct/flow-user-task.spec.ts`
including a second provisioned account) and `dossiq.askPerson`
(`procest/lib/Flow/DossiqAskPersonNode.php`). Counted across the 24 flows on
:8080: **30 `dossiq.askPerson`, 52 `dossiq.setStatus`, 10
`dossiq.requestDecision` — and ZERO `openregister.user-task`.** The tested
node appears in no live flow at all.

**27 of those 30 could be answered by nobody.**
`FlowRunAssignee::mayAnswer()` (openregister
`lib/Service/Flow/FlowRunAssignee.php`) returns true only when
`uid === assignee` or `groupManager->isInGroup(uid, assignee)`. The assignees
were Dutch role names — `Beleidsadviseur`, `juridische-dienst`,
`Afdelingshoofd`, `Griffier`, `burgemeester` — of which only
`bezwaarcommissie` was a real group. `validateConfig()` refuses an EMPTY
assignee and cannot refuse a non-resolving one, because a bare string carries
no type. The run suspends, the heartbeat re-reads forever, nothing reports it.

🔑 **Count node TYPES across live flows before believing an e2e proves a
journey.** `GET /api/flows?limit=100` then tally `nodes[].type`. A spec that
authors its own throwaway flow proves the node it authors, not the node the
product ships.

🔑 The same role appeared under two spellings in one instance
(`Afdelingshoofd`/`afdelingshoofd`, `Gemeentesecretaris`/`gemeentesecretaris`).
That is the signature of a free-text field where a picker belongs.

⚠️ Repair used on :8080 (2026-09-06): created 19 Nextcloud groups matching the
assignee strings VERBATIM, both spellings, admin + demo-collega in each. Done
that way because 23 of 24 flows are `published` and a published graph is
immutable, so editing the nodes was not available.

Fixed properly by [[flow-typed-principals]] (openregister PR #3464 plans it):
a performer becomes `{type, id}` with app-contributed resolvers.

Related: [[a-cross-app-leafs-js-half-was-never-loaded]] — same shape, a second
implementation nobody was measuring.
