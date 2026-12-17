---
name: vng-brand-facts
description: "VNG house style measured from live vng.nl (12 Dec 2026): #004488 blue, #ef6c00 orange with ink text, half-pill buttons, Avenir (licensed) → Nunito Sans; thematiq's vng.css #003865 is wrong; full brand allowed (Ruben)"
metadata:
  node_type: memory
  type: reference
  hub: hub_business
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-12T08:23:14.394Z
  visibility: public
---

VNG design system lives in ConductionNL/design-system as set `screens-src/vng/`, `?ds=vng` (PR #1488, merged 12 Dec 2026). Ruben confirmed (12 Dec 2026) Conduction may use VNG's full brand, logo included, for VNG/customer environments and the client portal.

- Colours (live vng.nl CSS): blue `#004488` (links, buttons, footer), navy `#002a54`, hover `#3369a0`, cerulean `#0277bd`, logo cyan `#009fe4`, tint `#e1f5fe`. Orange `#ef6c00` = CTA + focus ring; text on it is ink `#1a1a1a` (white fails, 3.1:1). Greys `#1a1a1a/#495057/#dee2e6/#f8f9fa`; vng.nl's muted `#75757c` fails AA on `#f8f9fa`, use `#6a6a6a`.
- Geometry: buttons are half-pills (`border-radius: 0 360px 360px 0`, 3 px border, 700). Section titles uppercase 20 px with a 68×4 bar above. Search is a pill.
- Fonts: Avenir LT (Monotype, licensed to VNG, not shippable) → Nunito Sans; Montserrat 700 uppercase for the menu.
- Logo: `https://vng.nl/themes/custom/vng/logo.svg` (two rings + wordmark). vngrealisatie.nl redirects to vng.nl.
- 🔑 thematiq `nldesign/css/tokens/vng.css` (primary `#003865`, from tilburg-woo-ui) does not match vng.nl; realign it to `screens-src/vng/tokens/vng.css`. Don't use `look: nldesign` for VNG: it squares the half-pill buttons.

Related: [[screens-on-identity-conduction-nl]], [[rijkshuisstijl-is-colours-type-and-spacing-only]].
