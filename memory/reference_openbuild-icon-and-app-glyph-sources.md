---
name: openbuild-icon-and-app-glyph-sources
description: "OpenBuild icon is mdi layers-triple (was a cube/box); where each Conduction app's icon/glyph is defined across repos"
metadata:
  node_type: memory
  type: reference
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: evergreen-refs
  visibility: public
---

OpenBuild's icon is **mdi `layers-triple`** (it builds apps from a layer system: base / admin / user manifest deltas). It used to be a cube/box; changed everywhere 2026-06-28.

## OpenBuild icon lives in (all swapped box → layers-triple)
- **NC app icon**: `openbuild/img/app.svg` (white 24×24), `app-dark.svg` (black), `app-store.svg` (512 hex `#21468B` + white glyph). The `.hydra/img/app-store.svg` is a different `device_hub` glyph (hydra template, left alone). → openbuild Codeberg **PR #91** (`feat/app-icon-layers`, base development). NOT yet deployed to the running NC (cp img + version bump needed if you want the live app-menu icon to update).
- **design-system canonical glyph** (used by the @conduction/docusaurus-preset AppGlyph/DetailHero/AppCrossLinks on docusaurus sites): `design-system/docusaurus-preset/src/data/app-glyphs.json` → `openbuild.inner`. Committed to **main**.
- **identity.conduction.nl/apps**: served from design-system `preview/` (static; GitHub/Codeberg Pages). The /apps page is `preview/apps.html` (a glyph showcase) — each app is an `<symbol id="g-{slug}">` rendered in `.app-treatments` cells; the left describing column is `.meta` (label/h3/p). Changed `g-openbuild` symbol → layers-triple + added an `Icon: layers-triple` line to its `.meta`. Committed to **main**. (`preview/pages/apps-catalog.html` is a DIFFERENT, older card page that does NOT list openbuild — not the live /apps.)

## Map: where Conduction app icons are defined
- **www.conduction.nl** apps catalog (conduction-website, separate repo): `src/data/apps-catalog.js` uses `<AppGlyph app="..."/>` = a **2-letter monogram** (openbuild="OB"), NOT the SVG glyph. Different AppGlyph than the preset's.
- **design-system** (the SVG glyphs): `app-glyphs.json` (for docusaurus preset) AND inline `<symbol>`s in `preview/apps.html` (for the static identity site). These are two separate sources kept in rough sync by hand.
- Most app glyphs in `preview/apps.html` are **custom paths** (no exact mdi match): opencatalogi, openregister, openconnector, docudesk, launchpad, larpingapp, procest, pipelinq, softwarecatalog, nldesign, shillinq, scholiq, doriath, + externals. A handful ARE plain mdi: decidesk=gavel, planix=view-column, deskdesk=desk, zaakafhandelapp=bag-suitcase-outline, financeq=finance, hrmq=account-tie, purchaseq=cart, app-versions=tag-multiple, openanonymiser=incognito, openbuild=layers-triple.

## design-system repo rules (from its CLAUDE.md)
Codeberg `Conduction/design-system`, branch **main** (commit+push to main after each task; GitHub/Codeberg Pages → identity.conduction.nl + design-system.conduction.nl). Edit/Write only (no sed/awk/scripts on HTML/CSS). Tokens not hardcoded values; pointy-top hexes; one orange accent/component; sentence-case headings; no em-dashes. Visual-verify at localhost:3100. [[design-system-cd-first]] [[app-icon-white-fill]] [[conduction-brand-hex]]
