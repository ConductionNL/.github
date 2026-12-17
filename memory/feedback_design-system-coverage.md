---
name: design-system-coverage
description: Components used by the live website MUST have a static-kit specimen page; unused preset components are fine
originSessionId: f00a4b4e-0e68-4a77-94a0-8a3021df098c
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
Every preset component that the live site (`sites/www/`) renders must have a corresponding `preview/components/*.html` specimen in the kit. Going the other way is fine: a component shipped in the preset that the site doesn't yet use is not a coverage problem — it's reserved for future work.

**Why:** the kit's preview HTML is the designer-readable spec. If the site ships a UI surface (e.g. a `ManagedCommonGround` panel) without a specimen, designers reviewing the kit can't see, share, or critique it. The opposite case (preset component without a site usage) costs nothing — designers can still find it via the kit specimen, and the site is free to adopt it later.

**How to apply:** during alignment audits or when adding a new preset component, check whether the live site uses it. If yes, the matching `preview/components/*.html` is a release blocker; add it before the site relies on the component. If no, no specimen needed yet — but consider adding one if the component is going to be shared to other sites soon.

This refines the more general advice in `MISSING_COMPONENTS.md`: that file lists everything; this rule prioritises which gaps are actually urgent.
