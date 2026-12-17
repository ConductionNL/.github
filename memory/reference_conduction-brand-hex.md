---
name: conduction-brand-hex
description: Canonical Conduction Cobalt = `#21468B` (--c-blue-cobalt, Dutch flag blue). `#4376FC` is the LEGACY color, retired 2026-05-13.
originSessionId: fc5c3de6-f965-4d82-8801-9f4d589342d7
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
The canonical brand cobalt across the design system and the fleet is
`#21468B` — the Dutch flag blue, exported from `tokens.css` as
`--c-blue-cobalt`. The brand-tier helper tokens chain through:

- `--c-blue-cobalt: #21468B` — primary brand blue
- `--conduction-color-brand-primary: var(--c-blue-cobalt)`
- `--conduction-color-text-default: var(--c-blue-cobalt)`
- `--conduction-color-link-default: var(--c-blue-cobalt)`

The earlier `#4376FC` (cited as "Conduction Cobalt (primary)" in the
old `conduction-design-tokens` JSON) is **legacy** — kept around as
a swatch in `preview/colors.html` only, captioned

> Our legacy blue (#4376FC) read as "cloud / SaaS", light, frisky,
> lacking weight. A product company that works with governments needs
> to project trust. Cobalt is the official blue of the Dutch flag...

App icons: `img/app-store.svg` should fill the pointy-top hex with
`#21468B`. The whole fleet was aligned 2026-05-13 (`chore(brand):
swap legacy #4376FC → #21468B cobalt` across 18 app repos). Any new
app scaffolded after that date uses `#21468B` by default; the
nextcloud-app-template was bumped in the same sweep.

Brand rule reminder: pointy-top point-up hex shapes only (no
rotation, no flat-top); solid colours only (no gradients/rgba on
shapes); backgrounds are hex polygons (never radial-gradient circles).

Related: [[app-icon-white-fill]] for the `app.svg` /
`app-dark.svg` / `app-store.svg` triple convention.
