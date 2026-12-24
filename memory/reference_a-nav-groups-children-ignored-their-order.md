---
name: a-nav-groups-children-ignored-their-order
description: "CnAppNav sorted only top-level menu items; a group's children rendered in reverse manifest order while their declared `order` was silently ignored. Fixed 2026-09-04."
metadata:
  node_type: memory
  type: reference
  originSessionId: ff7cb96d-f669-4720-a480-84e702fe28a0
  modified: 2026-09-04T08:34:53.828Z
  hub: hub_platform
  visibility: public
---

**`order` on a nav CHILD was accepted, documented and ignored.** Fixed 2026-09-04 in
nextcloud-vue #990; apps pick it up on the next nc-vue release.

`CnAppNav`'s docblock says *"Items are sorted by `order`; items without an order render
last"* and supports one level of `children[]`. `visibleChildren()` filtered and returned
— **no sort**. Only `visibleItems()` (top level) sorted.

🔑 **It bites hardest on RELOCATED leaves.** `applyMenuRelocations()` walks the menu
BACKWARDS and appends each move, so a group's relocated children land in **reverse
manifest order** — an order nobody wrote down and no app can influence except by
reordering `manifest.json`, which is the coupling `menu-layout.json` exists to remove.

Found on pipelinq: Customer Support rendered **Projecten, My Work, Queue, Tasks, All
tickets** against declared orders of **55, 20, 10, 60, 50**. Every fleet app that
relocates leaves into a group has this; most never noticed which order they got.

## Two traps this sat behind

⚠️ **The local `nextcloud-vue/` checkout is NOT what the apps run.** It reads 2.0.5 while
pipelinq runs `^2.31.1` from npm. I confirmed the defect against the **installed dist**
(`node_modules/@conduction/nextcloud-vue/dist/nextcloud-vue.cjs.js`), not the source
tree — see [[a-borrowed-node-modules-fabricates-a-defect]] for the inverse mistake.

⚠️ **`package.json` on development/beta/main ALL say 2.0.5** while npm `latest` is 2.36.2:
the real version is stamped at release time. So a version mismatch between the checkout
and npm is NOT evidence you are on the wrong lineage, and `development` is still the
right branch to fix.

## What shipped

The comparator moved to module scope and is used at BOTH levels, so one rule governs the
whole menu. Sorting is on the filtered COPY — route resolution and walkthrough targets
read the same manifest array. Three tests, 2 of which are red without the fix (the third
guards the fix against mutating the caller's array, so it passes either way).
