---
name: a-permission-filter-that-fails-open-on-an-empty-list
description: "CnAppNav shows every item when the permissions prop is empty, and dossiq passed [] for non-admins, so an ordinary account saw every admin-only menu entry."
metadata:
  node_type: memory
  type: reference
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`CnAppNav` filters menu items declaring a `permission` against the
`permissions` prop:

    if (!item.permission) return true
    if (!this.permissions || this.permissions.length === 0) return true
    return this.permissions.includes(item.permission)

🔴 **AN EMPTY ARRAY MEANS "THE APP DID NOT SAY", SO THE GATE FAILS OPEN.**
dossiq's `App.vue` answered `[]` for anyone outside the admin group, because its
only other source was `window.OC.currentUser.permissions` and **`OC.currentUser`
is the uid STRING** — that read has always been `undefined`. Integrations and the
tenant management pages were in the menu for every handler (dossiq #2010).

⚠️ **IT LOOKED GATED TO WHOEVER CHECKED**, because an admin gets `['admin']`,
which is non-empty and filters correctly. The gate only fails for the accounts
nobody tests as. 🔑 the fix is a list that is NEVER empty: `['user']`, plus
`'admin'` for the admin group.

🔑 **When a filter treats "unknown" as "allow", the test has to assert
NON-EMPTINESS as well as membership**, or it passes on the broken code.
`tests/vitest/appNavPermissions.spec.js` does both and was mutation-checked.

Related: [[a-gate-finding-is-a-question-not-an-instruction]],
[[a-guard-test-must-be-mutation-checked]].
