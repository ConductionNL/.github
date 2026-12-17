---
name: product-page-standards-round2
description: "Ruben's second-round product-page standards (2026-08-18 live review) — pairing rule, partners at bottom, widget carousel, flow atomic, voice-not-typing."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 958dd0fb-f46e-4571-af37-7d650b0ea74a
  modified: 2026-08-18T19:00:54.692Z
  hub: working-style
  visibility: public
---

From Ruben's review of the live pipelinq page:

1. **PairRow rule:** business apps pair ONLY with OpenBuild, Hermiq and LaunchPad. Never pair with core/platform apps (OpenRegister, OpenCatalogi, Doriath, OpenConnector) — "those just provide the platform we build on."
2. **PartnersForApp sits at the BOTTOM of the page**, not after the feature list.
3. **WidgetShelf:** slow auto-running carousel (pause on hover, reduced-motion static); title "We ship the widgets you need"; must list ALL widgets an app has (dashboard + detail pages, from src/manifest.json); the lede/summary on every app explains users can design their own widgets with OpenBuild or build their own dashboard from all their data (LaunchPad).
4. **Flows get their own atomic (FlowMock)** styled like the real flow editor (node cards, coloured left bars, edges) with an animated green run-line through the flow — not a generic AppMock.
5. **Section titles run full width** — no forced two-line balance.
6. **Hero downloads badge must be readable** on cobalt.
7. **Voice scenes: you TALK to the assistant in the car, not type** — ask about leads, order it to prepare quotations.

**Why:** the page has to feel like the product (real flow visual, real widget catalogue) and route cross-sells to the three differentiators, not to plumbing.
**How to apply:** any new/edited product page follows these plus [[product-pages-non-dev-audience]]; the component work lives in the docusaurus-preset (FlowMock, WidgetShelf carousel).
