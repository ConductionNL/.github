---
name: playwright-screenshots-freeze-infinite-css-animations-at-frame-zero
description: "A Playwright screenshot of an infinite CSS animation shows its first frame, so an animated header looked broken; seek it deterministically with the Web Animations API (getAnimations, currentTime) instead of pause-plus-negative-delay."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: 27101462-b364-425a-a41f-9e1dcf8f185e.md
  visibility: public
---

2026-09-17, the La Frankendesk header animation (`ThemeSeamMock` in the docusaurus preset). Screenshots
of the running page showed the stock frame in every shot, which read as "the animation does not run".
Playwright screenshots freeze infinite animations at their first frame by default, so a screenshot
cannot show a mid-loop beat.

What worked: sample the running state in the page, then pin a beat with the Web Animations API:
`document.getAnimations().forEach(a => { a.pause(); a.currentTime = 2800; })`, then screenshot.
The `animation-play-state: paused` plus negative `animation-delay` trick did NOT re-seek reliably in
Chrome and produced drift numbers that were an artefact of the probe.

Also learned on the same component:
- Measure boxes before guessing: the wipe ran 24px past the frame because the frame (480px, aspect ratio against a fixed height) sat in a 504px layer.
- A shared selector in a CSS module can lose on cascade ORDER because extraction merges it earlier in the bundle; raise specificity so order stops mattering.
- After a rebuild the browser served cached HTML pointing at the old stylesheet; reload with a cache-buster before judging ([[the-docusaurus-dev-server-serves-a-cached-static-file]]).

Related: [[the-instrument-answers-about-something-adjacent]]
