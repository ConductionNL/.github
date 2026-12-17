---
name: a-bare-1fr-grid-track-refuses-to-shrink
description: "A mobile media query that collapses a grid to `1fr` silently fails to shrink, because an fr track carries an automatic min-content floor"
metadata:
  node_type: memory
  type: reference
  originSessionId: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752
  modified: 2026-09-19T02:49:08.863Z
  hub: hub_ui-layer-traps
  visibility: public
---

`grid-template-columns: 1fr` means `minmax(auto, 1fr)`. The `auto` minimum is
**min-content**, so the track never shrinks below the widest unbreakable thing
inside it: a long link label, a `white-space: nowrap` badge, a long word. The
declaration looks like "one column, full width" and behaves like "one column, at
least as wide as my content, whatever the viewport says".

Measured on conduction.nl, 2026-09-19, at 390px:

- The footer's five columns demanded **773px**. `canal-footer.css` was 436 lines
  with **zero** media queries, so this was the whole reason the footer broke.
- `DetailHero` had a correct `@media (max-width: 900px) { grid-template-columns: 1fr }`
  and still resolved the track to **454px**, the width of its nowrap badge row,
  pushing the GitHub link off every app page.
- `HowSteps` `.row` likewise, **470px**.
- **36 declarations across the preset** had it. Every one was a mobile collapse
  rule that could not do its job.

🔑 **The fix is `minmax(0, 1fr)` everywhere a grid is meant to fit its
container.** `git grep -n "grid-template-columns: 1fr;"` finds them.

🔑 **A media query that is present and correct is not evidence the layout
collapses.** Read the RESOLVED track (`getComputedStyle(el).gridTemplateColumns`
returns used pixel values), not the stylesheet. A rule saying `1fr` that computes
to `454px` is the whole bug in one reading.

Same trap in reverse for inline styles: `style={{gridTemplateColumns: '240px 1fr'}}`
cannot be answered by any media query at all. 26 pages on conduction.nl did this.
Either move the columns into a class, or override just the track with an author
`!important`, which does beat an inline declaration.

Related: [[overflow-clip-turns-layout-overflow-into-unreachable-content]].
