---
name: brand-rules-strict
description: Hard rules for any visual artefact in the Conduction design system. Pointy-top point-up always, solid colours only, hex shapes for backgrounds, real company data on stationery.
originSessionId: 02c2ce6f-5d8d-4e07-b73d-b7565df38682
metadata:
  type: feedback
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
Three rules the user has called out in design-system work, in order of how loudly they were enforced:

1. **Pointy-top hexes only, point at the top, never rotated.** The clip-path token `--hex-pointy-top` already places the apex at the top. Do not apply `transform: rotate(...)` to a hex shape. If you want a "stamp" feel, the hex stays upright. Flat-top hexes are forbidden anywhere. (User confirmed mid-2026-05-05: pointy-top is the rule, after a brief misspoken "flat side up" that was retracted.)

2. **Solid colours only. No gradients, no rgba transparency on shapes.** No `linear-gradient(...)` for grounds, no `radial-gradient(circle ...)` to fake honeycomb, no `fill-opacity` on hex polygons, no `rgba(...)` for shape fills/borders. Every fill/stroke is a fully opaque token from tokens.css. For "darker" or "lighter" variants on cobalt grounds, use solid cobalt-700/800/900 or cobalt-100/200 from the ramp. Text colour with rgba on dark grounds is acceptable in CSS where unavoidable, but prefer solid tokens.

3. **Backgrounds are hex polygons, never circles.** When you want a textured backdrop on cobalt (cover, slide divider, banner, hero), use solid hex polygons drawn from `brand/assets/backgrounds/honeycomb-scatter.svg` (transparent SVG with cobalt-700/cobalt-800 solid hexes) or a custom hex-only SVG. Never `radial-gradient(circle ...)`. The whole brand motif is hexes; circles read as a different design language.

4. **Use the transparent-background avatar variants.** `brand/assets/avatar-conduction.svg` (cobalt-on-transparent) and `avatar-conduction-white.svg` (white-on-transparent) are the default logos for stationery and embedded use. The `-on-white.svg` and `-on-blue.svg` files exist as opaque-square variants for places that explicitly need a tile (favicon, social avatar, profile-pic crops); do not drop them onto a colour surface where the rect background will conflict with the surrounding tone. If the surrounding ground is light, use the cobalt avatar; if dark, use the white avatar; if you need an opaque square with the brand mark, the on-white / on-blue files do that job.

**Why:** the user shipped four corrections in the same conversation pointing at:
- a rotated `validity-stamp` hex on the quotation (rule 1 violation)
- circle-radial-gradient backdrops on report cover, banners, and slides (rule 3)
- a `linear-gradient` flap on the envelope (rule 2)
- `fill-opacity` and rgba shape fills on the honeycomb-backdrop overlay (rules 2+3)

These are dead giveaways that the artefact wasn't designed by someone fluent in the kit. The motif and the palette discipline are non-negotiable.

**How to apply:**
- Any new SVG: review every `polygon`, `path`, and `rect` for `fill-opacity`, `rgba`, transparency. Replace with solid token colours.
- Any new CSS for an artefact: search-and-eliminate `linear-gradient`, `radial-gradient`, `rgba(` for backgrounds, `transform: rotate` on hex shapes.
- For dark grounds: use solid cobalt-700/cobalt-800 hexes (the existing `honeycomb-scatter.svg`). For light grounds: use stroke-only outline hexes and optional solid orange-fill accents (the existing `honeycomb-watermark.svg`).
- Hex motif is point-up. Always.
