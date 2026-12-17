---
name: an-icon-component-that-falls-back-silently
description: "CnIcon answers an unknown name with a help-circle and no warning — so a wrong icon name renders as a question mark, and the tell is that SEVERAL entries draw the SAME glyph"
metadata:
  node_type: memory
  type: reference
  originSessionId: a9bec95b-5691-4646-9d44-f61b6f99690a
  modified: 2026-08-28T07:58:01.038Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`CnIcon` resolves a name through `_registry` → `SEMANTIC_ICON_COMPONENTS` →
`DASHBOARD_ICONS` → **`HelpCircleOutline`**. The final step is a silent fallback:
an unknown name renders a question mark, logs nothing, and throws nothing.

Every `icon:` string is therefore an **unchecked lookup** — in a manifest, in a
`CnContextMenu` / `CnRowActions` action list, anywhere.

## Observed 2026-08-27 (nextcloud-vue, flow editor)

`CnFlowDetail`'s node menu asked for `Pencil`, `ContentCopy`, `Delete`. The
ADR-077 vocabulary publishes **`PencilOutline`** and **`DeleteOutline`**; only
`ContentCopy` is spelled the way the table spells it. So Edit and Delete drew
question marks and Copy drew correctly.

🔑 **THE ASYMMETRY IS WHAT DISGUISES IT.** One correct icon beside two question
marks reads as a rendering quirk in those two entries. Three question marks would
have read as "the icon layer is broken" and been fixed immediately.

## The diagnostic: count DISTINCT paths, not icons

N fallen-back icons are N copies of **one** SVG path. So for a menu of N entries:

```js
const paths = [...document.querySelectorAll('[role="menuitem"] svg path')]
  .map((n) => n.getAttribute('d'))
expect(new Set(paths).size).toBe(N)   // fallbacks collapse the set
```

Add a length floor (`d.length > 10`) so "no icon at all" cannot pass as N
distinct nothings.

⚠️ **A UNIT TEST THAT RESOLVES THE NAME IS NOT ENOUGH — THE DEFECT IS VISUAL.**
A spec asserting `CnIcon` maps `PencilOutline` → a component proves the table has
an entry; it cannot see what paints. Both were shipped: the unit guard names the
canonical strings, the e2e asserts distinct rendered paths. See
[[a-check-that-reads-the-source-cannot-see-the-artifact]].

Control-proven by reverting the two names and watching exactly those two tests go
red.

## Fix

Use the canonical names from `src/components/CnIcon/semanticIcons.js` —
`SEMANTIC_ICONS.edit` = `PencilOutline`, `.delete` = `DeleteOutline`,
`.copy` = `ContentCopy`. Read the table; do not guess the MDI name, because
guessing right and guessing wrong look identical on screen.

Related: [[a-css-class-rename-in-a-shared-lib-breaks-consumers-silently]]
