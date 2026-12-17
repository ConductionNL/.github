---
name: text-on-orange-is-white-and-text-is-never-common-ground-yellow
description: "Ruben's brand rulings (between 2026-09-21 and 09-24): text on an orange (KNVB) fill is white, and text is never Common Ground yellow, not even a darkened derivative like #916600."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752.md
  visibility: public
---

Ruben: "Text on orange should be white, text should never be commonground yellow." Asked whether that also bans the derived citation colour I had added the day before (`--c-commonground-600` #916600), he answered: "Never yellow at all."

Consequences implemented in design-system #93:
- White on KNVB stays (3.01:1 on the orange CTA) and is guarded, so nobody "fixes" it to dark ink.
- `.cg-yellow` paints no text; the derived token is retired; the yellow lives only as a FILL with cobalt-900 ink (9.26 / 6.91 / 17.85:1 on the kit's pairings). The Common Ground+ wordmark's "Ground" became surrounding ink, with the yellow moved to the hex beside it.
- A guard test matches the yellow by HUE, not hex: the Common Ground family has zero blue and a green/red ratio of 0.703, which darkening preserves; gold-500 (blue 31, ratio 0.766) stays clear. It is mutation-checked.
- Two components I had defended on contrast (CtaBanner 4.71:1, DownloadPanel 8.14:1 with yellow text on cobalt) were removed: good contrast is not an exemption from a brand rule.

**Why:** brand rules decide colour role first; contrast only decides among allowed pairings.
**How to apply:** never use any Common Ground yellow shade for text, links or labels; use it as a fill with cobalt-900 ink. On orange fills use white text.

Related: [[design-decisions-come-from-the-brand-kit-not-from-ruben]] [[a-utility-class-fix-is-a-no-op-where-components-redeclare-it]]
