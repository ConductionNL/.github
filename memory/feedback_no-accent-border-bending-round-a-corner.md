---
name: no-accent-border-bending-round-a-corner
description: "Ruben's ban (5 Dec 2026): no coloured side or accent border that bends round a rounded corner and tapers; it is the recognisable Fable/AI design tell. Applies to every screen, board, design system and movie."
metadata:
  node_type: memory
  type: feedback
  hub: hub_ui-layer-traps
  originSessionId: 2596028d-e569-4410-9053-b80d05c0d374
  modified: 2026-12-05T13:27:52.138Z
  visibility: public
---

Ruben, 5 Dec 2026, on the KvK movie's "Wat nu? Besluiten" card: a coloured left border on a card with rounded corners curls round the corner and thins out. He banned it across all screens and movies: "it is super recognisable Fable".

The rule: a coloured edge (border-left/right/top accent, inset box-shadow stripe) on a rounded element is only allowed if the border is at least as thick as the corner radius, so the stripe stays straight instead of bending and tapering. Otherwise drop the accent, or make the element square. On the same day he also ruled square cards, panels and tabs in every demo style.

**Why:** it marks a screen as AI-generated at a glance, which undercuts every demo and movie.

Enforced by the briefs only (the KvK BUILD-BRIEF and APP-LANE.md on openregister sig-pipeline/state). Ruben chose no hydra gate for now (5 Dec), so do not propose one again unless he asks.

**How to apply:** put it in every design brief (Fable lanes especially) and every build brief that touches cards. When reviewing boards or screenshots, look for a curved, tapering accent stripe. In CSS, flag any element with a coloured single-side border whose width is smaller than its border-radius. Related: [[the-drawn-boards-are-the-ui-canon]] · [[opus-for-design-agents]]

**Also focus states (Ruben, 13 Dec 2026):** a focused input on the Conduction login (Nextcloud 34 + thematiq conduction-new) showed a thickened edge fading into the rounded corners. Focus must keep equal border widths and draw an even ring (outline + offset); check :focus-visible of fields, selects and buttons in every theme, not only resting states. Lane env-conduction-focus-ring.
