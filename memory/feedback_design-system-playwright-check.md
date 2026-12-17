---
name: design-system-playwright-check
description: User standing rule — local dev-server screenshot is mandatory before commit+push for any visual change to design-system pages
originSessionId: e01f4ed2-ba0d-47ff-9aeb-ce1a81debc12
metadata:
  type: feedback
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---
Every visual edit to a design-system page (any change to `sites/www/src/pages/**/*.mdx` or to a component used by them) must be Playwright-verified on the local dev server (port 3100) before commit-and-push. Take a screenshot of the affected page; check rendering AND console errors.

**Why:** I once committed a partner-detail layout where the sidecard wrapped a tinted Section into a grid cell, which clipped the tinted bg to the left column and visually broke `/partners/procolix`. The page loaded with no console errors so a JSX-only sanity check missed it. The user's instruction was "ALWAYS check with playwright". They explicitly call it out as a non-negotiable.

**How to apply:**
- After editing any partner detail, app detail, solution detail, or shared component, browse to the live page on `localhost:3100` via `mcp__browser-1__browser_navigate`, screenshot full-page, and inspect.
- Run `mcp__browser-1__browser_console_messages level=error` — pre-existing warnings are OK, but new errors aren't.
- For layout changes (grids, sticky positioning, full-bleed bgs), measure with `browser_evaluate` to confirm widths/positions are what I expect — visual screenshots can fool me on cropping vs truncation.
- Before pushing to `main`, screenshot any page I changed AND any page that imports a component I changed. Multi-page surface = multi-page check.
- This is on top of the existing "design-system: commit + push to main every task" rule, not a replacement — verify first, then push.
