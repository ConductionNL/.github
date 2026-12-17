---
name: a-component-that-applies-instead-of-reporting
description: "CnGraphCanvas reports changes to the host; one keyboard path called addEdges() instead, so the edge drew on screen and was never saved"
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-24T21:33:27.274Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`CnGraphCanvas` has a stated contract: node/edge changes are **reported to the host,
never applied here** — the host owns the model and fills `:edges` back down as a prop.

One path broke it. Completing a **keyboard** connection called Vue Flow's `addEdges()`
directly, which writes into Vue Flow's *internal* graph and emits `edges-change`. But
`CnFlowDetail` binds only:

    onConnect: $event => store.connect($event)

No `edges-change` listener. So the keyboard-made edge **drew on the canvas and was never
written to the flow**. The editor looked correct, the save serialised a flow with no
edge, and the server refused the run:

    node "start-…" has no outgoing edge and does not end the flow

🔴 **The error named a NODE, not the missing connection** — which is why it read as "the
flow is invalid" rather than "the editor lied", and took a while to place.

🔑 **A one-way adapter is invisible until something writes through it.** The read path
(host → canvas) was mapped and exercised constantly. The write path for this one input
method was never written, and nothing noticed.

**Why no test caught it:** every keyboard test drove ONE node, and a connection spans two
— one arms, the other completes. The unit test that *looks* like it covers this
(`CnFlowKeyboardConnect.spec.js`) calls `store.connect()` directly and says so in its own
comment: **jsdom has no layout, so Vue Flow renders zero nodes** and any
`findAll('.cn-flow-node')` would assert over an empty list. openregister's e2e cited that
test as proof the keyboard path worked — it never tested it.

Fix: emit `connect` (Vue Flow's `{source, target, sourceHandle, targetHandle}` shape) so
keyboard and pointer travel one path; drop `addEdges` from the destructure so the
shortcut isn't reachable again. Test must mount **both nodes under one parent** — the
pending connection lives on the shared `$root`, so two separate `mount()` calls don't
share it and the test passes while proving nothing.

⚠️ **Two sessions fixed this independently within an hour** (also happened the same day
with filinq's docs build). When a bug is this visible, check `development` before writing
the fix — the conflict is what told me.
