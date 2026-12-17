---
name: integrations-not-leaves
description: "On consumer-facing copy, call them \"integrations\" (not \"leaves\"); frame across sidebar/widget/service layers using concrete app-to-app examples."
metadata:
  node_type: memory
  type: feedback
  originSessionId: cb111034-4990-44e0-b11e-767a6b580a21
  hub: working-style
  visibility: public
---

For commercial/consumer-facing copy, call them **"integrations"**, never "leaves". "Leaves" is the internal/technical term for the per-object sidebar surfaces; on conduction.nl, the app-store listing, decks, and any buyer-facing surface, frame them as integrations. In product docs and ADRs, "leaf" remains valid (it names a specific implementation slot in the pluggable-registry).

**Why:** Conduction's MKB and government buyers care about outcomes, not implementation slots. "Leaf" reads as Conduction-internal jargon and tells the reader nothing. The story we're selling is "apps that truly work together", and that story breaks down the second we name the pieces by the way the code talks about them.

**How to apply:**

- The integration goes three ways, all three deserve airtime:
  1. **Sidebar tabs** that show linked records on the object detail page.
  2. **Dashboard widgets** on every user's home screen.
  3. **A shared service/data layer** that lets one app call another's services (and read/write the same registers) without anyone copying data between apps.
- Lead with concrete, recognisable use cases, not category names. Good defaults:
  - A CRM that reads NC Contacts and writes NC Calendar (no second address book, no double entry).
  - Opening a ticket or lead straight from a Talk message.
  - Adding a mail to a project so colleagues see it without forwarding.
  - Site-visit photos that geo-tag themselves onto the case.
- The frame is: **integrations turn an office suite into a workspace.** That sentence (or a near-paraphrase) belongs near the top of every integrations section.
- Internal category names (`core`, `communication`, `knowledge`, `workflow`, `external`) are fine as IDs and anchors. The visible titles should describe the *outcome* the integration unlocks.

Related: [[brand-rules-strict]], [[mkb-personal-tone]].
