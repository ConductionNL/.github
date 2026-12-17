---
name: cnappnav-mdi-name-renders-nothing
description: An unregistered MDI menu icon renders NOTHING in CnAppNav (no fallback glyph) — 51 fleet entries were blank; legacy icon-* hid it because the CSS bridge covered those
metadata:
  node_type: memory
  type: reference
  originSessionId: 5dba8a13-7a9b-4da6-97a7-34d221206ff7
  modified: 2026-07-30T18:53:57.083Z
  hub: hub_ui-layer-traps
  visibility: public
---

`CnAppNav.mdiIconComponent()` resolved an MDI menu-icon name **only** through
`ICON_MAP` — the registry each app fills via `registerIcons()`. Unlike `CnIcon`
it did **not** fall through to `DASHBOARD_ICONS`, and `cssIconClass()` returns
`''` for any non-`icon-*` value. So an unregistered name yields **no `#icon`
slot AND no CSS class**: the entry renders with **no icon at all**, not a
fallback glyph.

🔑🔥 **A blank icon is indistinguishable from a deliberate no-icon design
choice**, which is exactly why it survived unnoticed. Live-verified 2026-07-30:
**29 of hrmq's 72 nav entries** rendered blank. Fleet static audit: 51 entries
(hrmq 36, shillinq 13, decidesk 1, openconnector 1).

🔑 **Legacy `icon-*` masked it fleet-wide.** 11 apps called `registerIcons()`
with **no arguments** (registering nothing) and were fine — because
`CSS_ICON_TO_MDI` in CnAppNav bridges `icon-*` names independently of the
registry. They only break the moment someone adds the first MDI-style name.
So "the menu looks fine" says nothing about whether the registry works.

Related traps found in the same sweep:

- **Invented MDI names.** 57 icon names across the fleet don't exist in
  `vue-material-design-icons` at all (`LedgerOutline`, `FileSignOutline`,
  `GavelOutline`, `BankTransferOutline`, `AccountLinkOutline`…). shillinq made
  them work by **aliasing them locally** (`LedgerOutline: NotebookOutline` in
  `src/icons.js`), so they render there and are silently blank anywhere copied.
  Always check a name exists: `ls node_modules/vue-material-design-icons/<Name>.vue`.
- **Unbridged `icon-*` is NOT safe.** A legacy name missing from
  `CSS_ICON_TO_MDI` falls through to the raw NC CSS class, and on NC34+ light
  themes several ship a baked white `background-image` → invisible glyph.

Fix shipped: [[adr-077-semantic-icon-vocabulary]] — 132-concept bijective
vocabulary in nc-vue that the renderers consult directly (no per-app
registration needed), plus a visible `HelpCircleOutline` fallback, plus hydra
gate 60. Per-app `src/icons.js` is generated from the app's own manifests so
the registry cannot drift behind the icons the manifests name.

⚠️ The vocabulary is a **pure export**, deliberately not an import-time
`registerIcons()` side effect — see [[ncvue-published-dist-vue-runtime-bug]]
and the dist `sideEffects` tree-shake trap, which fails silently.
