---
name: overflow-clip-turns-layout-overflow-into-unreachable-content
description: "html/body overflow-x clip stops sideways drag and thereby hides every layout overflow as silently unreachable content, with no scrollbar and no symptom"
metadata:
  node_type: memory
  type: reference
  originSessionId: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752
  modified: 2026-09-19T02:49:18.081Z
  hub: hub_ui-layer-traps
  visibility: public
---

conduction.nl sets `html, body { overflow-x: clip }` deliberately, to stop
decorative panels that bleed past their container from dragging the page
sideways. It does that job correctly.

It also means **any** layout overflow stops producing a scrollbar. Content past
the viewport is not scrolled-to-later, it is gone. Measured 2026-09-19: **every
one of the 163 pages** had 23 links outside the viewport at 390px, including all
of Support and About in the navbar and three of five footer columns. Nobody had
noticed, because there was no symptom to notice: no scrollbar, no drag, just
missing links.

🔑 **`document.documentElement.scrollWidth` is useless as an overflow detector on
such a site.** It read exactly 390 on a 390px viewport while 153 elements sat
beyond the edge. Enumerate element rects instead.

🔑 **Assert on REACHABILITY, not overflow**, and ask what is doing the clipping
before calling it a fault. Walk up from the element to the first ancestor whose
`overflow-x` is not `visible`:

- `auto` / `scroll` → inside its own scroll region (code block, wide table, a
  diagram deliberately made scrollable). Reachable, fine.
- `hidden` / `clip` on some component → that component is masking on purpose.
  This is how a logo marquee and an app-card track work. Fine.
- nothing until `body` → only the page-wide clip holds it. **Nothing will ever
  reveal it.** That is the failure.

That rule caught every real defect and excluded every marquee and code block.

🔑 **Keep the clip, add the test.** Removing the guard brings the sideways drag
back; it was never the bug. The bug was that it could hide things silently. A
test that looks specifically for controls clipped by the page removes the silence
without removing the guard.

🔑 **Run the same detector against the unfixed production site as a CONTROL.** A
detector that always returns an empty list looks exactly like a fixed site. Ours
still reported 24 lost controls on live while reporting 0 on the fix.

Related: [[a-bare-1fr-grid-track-refuses-to-shrink]].
