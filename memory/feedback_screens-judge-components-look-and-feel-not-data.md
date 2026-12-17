---
name: screens-judge-components-look-and-feel-not-data
description: "Ruben 19 Oct 2026: screens work measures COMPONENTS (per-card styling: padding, borders, typography, sizes), not whole-page pixel %, and at this stage judges look and feel only: data gaps are not reported and a branch is never dropped because empty data cards raise the page %"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  visibility: public
---

Ruben, 19 Oct 2026, in the dossiq screens round 15:
> "part of the problem is that you are looking generally at the pages instead of actually measuring the components"
> "in this stage i dont care about the data i care about the looks and feels"

**Why:**
- A whole-page mismatch % mixes layout, data and spacing.
- A real component defect drowns in data noise. Example: an extra border under the widget header, and missing card padding on DqMijnWerk.
- Empty demo data inflates the % on branches that actually add the board's components.

**How to apply:**
- Compare board and live per component: bounding box, padding, border, radius, header typography and border, content offset. Flag systematic deltas; those are library fixes.
- Treat the page % as secondary.
- In reports and hand-backs, stop listing data gaps.
- Drop a branch only when a component's look or a page's structure gets worse.

Related: [[build-all-then-measure-and-review-once]], [[the-instrument-answers-about-something-adjacent]], [[the-drawn-boards-are-the-ui-canon]].
