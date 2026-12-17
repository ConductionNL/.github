---
name: an-ncselect-dropdown-inside-a-modal-is-drawn-under-it
description: NcSelect appends its menu to body at z-index 9999 while NcModal assigns itself a runtime z-index from 10005 up, so every select dropdown inside a modal is unclickable
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

`NcSelect` defaults `appendToBody` to **true**, so vue-select moves the open menu
to `<body>`. Its z-index reads `var(--vs-dropdown-z-index)`, declared **on
`body`** as `9999`.

⚠️ **TWO SEPARATE FIXES ARE NEEDED AND THE FIRST ONE ALREADY SHIPPED.**
ConductionNL/nextcloud-vue#864's workaround (`body { --vs-dropdown-z-index:
9999 }`, in nc-vue AND in launchpad's `css/launchpad.css`) fixes the SCOPE —
nc-vue 9.10 moved the declaration onto the select root, where an appended menu
inherits nothing. It does NOT fix the VALUE. Do not read one as replacing the
other; #864 says "delete both once upstream fixes the scoping", and the value
fix must survive that.

`NcModal` does **not** use a fixed z-index. It assigns one at RUNTIME, counting
up as modals open — measured **10005** for the first and **10010** for the
second on one page. All of them beat 9999, so the modal is drawn over the menu.

🔑 **The failure never names the select.** `elementFromPoint()` at the option's
centre returns whatever modal content sits over it, so Playwright reports
`<p class="dashboard-config__hint"> ... intercepts pointer events` and the
interceptor it names is INNOCENT. Eleven launchpad tests across two specs failed
this way and survived three rounds of fixes aimed at the wrong element.

**How to apply:** set the variable ON THE MENU:
`.vs__dropdown-menu { --vs-dropdown-z-index: 10100; }`

⚠️ **Two obvious fixes both lose, measured:**
- A plain `.vs__dropdown-menu { z-index }` is overridden by nc-vue's own
  same-specificity rule in `_plugin-vue_export-helper-*.chunk.css`, which loads
  LATER. The rule shipped in the bundle and the computed value stayed 9999.
- Redeclaring on `:root` loses to nc-vue's declaration on `body`, which is more
  specific for everything inside it.

Declaring it on the element beats an inherited value whatever the source order,
so no `!important` is needed.

⚠️ NOT the same as raising the FIELD (`position: relative; z-index: 2`), which
only helps a menu rendered INSIDE the modal.

Related: [[a-fixed-element-inside-app-content-loses-to-the-app-navigation]],
[[cnapproot-mounts-a-support-dialog-that-masks-every-click]].
