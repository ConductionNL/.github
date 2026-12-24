---
name: the-editor-wrote-a-dialect-the-engine-could-not-read
description: nc-vue's flow editor stored edges as {source,target}; the engine reads only {from,to}. Drawn, saved, and invisible to the runtime.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

`useFlowStore.connect()` wrote `{source, target}`. OpenRegister's flow engine
reads **only** `{from, to}`. The canvas rendered the edge anyway, because
`canvasEdges` normalises `edge.source ?? edge.from`.

So: the author drew a connection, saw it, saved it (200 OK) — and the engine
saw **no edge at all**. Running such a flow was refused with
`409 … node "x" has no outgoing edge and does not end the flow`.
**The editor could not produce a runnable multi-node flow, while looking like
it had.**

Measured live, same two nodes, only the spelling changed:

    edges: [{source,target}] -> node-dead-end warning
    edges: [{from,to}]       -> clean

🔑 **A TOLERANT READER MASKS A WRONG WRITER.** Every layer a human or a unit
test would check agreed: store had the edge, canvas drew it, save returned
200. Only the ENGINE disagreed, and nothing surfaced that. When a reader
accepts two dialects, the writer's choice stops being observable — so test
what the CONSUMER receives, not what the producer believes.

`removeNode()` had the mirror bug: it filtered `source`/`target` only, so
deleting a node left every `from`/`to` edge — i.e. every edge on a
server-loaded flow — dangling at a node that no longer existed.

⚠️ **The e2e that would have caught it had NEVER RUN**: the connect assertion
sat behind a `NEW_EDITOR` feature-detect reading the INSTALLED library for a
2.4+ marker, false on every shipped 2.3.x. The first run that reached it
failed — correctly — and I spent several rounds "fixing the test" before
accepting the test was right. See
[[a-first-open-modal-covers-the-canvas-in-every-ci-run]] for the
other thing that failure was hiding.

Also from the same live check: **auto-layout parked nodes UNDER the floating
toolbar**, where the toolbar swallows the pointer — a node there cannot be
clicked, double-clicked, or dragged out from under itself. Only opening the
real editor in a browser finds that; no unit test has geometry.
