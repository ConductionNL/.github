---
name: conduction-dialog-close-is-a-rounded-square-and-the-shell-is-full-bleed
description: "Conduction dialog chrome and shell rules from Ruben's 13 Dec 2026 review, amended 14 Dec: the close button is a 36 px pointy-top HEX with a hex-following two-band focus ring drawn as clip-path evenodd pseudo-elements (Ruben overruled the 13 Dec rounded square), the backdrop is cobalt-900 as a layer at opacity 0.6 (never rgba), the shell is full-bleed (body-container margin and radius 0, no thematiq layout option yet), and the app-navigation primary button is as wide as the rows with 16 px above."
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  date: 2026-12-14
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-14T17:04:59.333Z
  visibility: public
---

# Conduction dialog close is a hex (was a rounded square), and the shell is full-bleed

Board PR: design-system `design/conduction-dialog-close-and-full-width` (board `conduction/Dialog`, Components blocks 14 and 15, `screens-src/conduction/README.md` sections "The shell is full width" and "Dialogen"); hex revision in `design/conduction-hex-close` (14 Dec 2026).

- **Close button (Ruben overruled the rounded square on 14 Dec 2026): a hex.** Pointy-top hex 36 x 41.6 (compact 28 x 32.3) as the icon box inside a 44 x 44 transparent button that is only the hit area; 20 px cross, 2 px round-capped stroke, cobalt-700; hover cobalt-50, active cobalt-100, disabled cobalt-300. Focus is a hex-following ring, never an outline or radius: `::before` a cobalt-900 hex ring 40 x 46.2 and `::after` a KNVB orange hex ring 44 x 50.8, both 2 px bands via `clip-path: polygon(evenodd, outer hex, inner hex inset 2 px)` behind the icon box (`z-index: -1`, `isolation: isolate` on the button). The cobalt-900 band carries the 3:1 on every ground (3.51:1 on the dimmed backdrop); the orange is the brand's focus colour (3.01:1 on white). Contract for thematiq (both `.modal-container__close` and `.cn-dialog-header__close`, NcButton's `.button-vue__icon` is the hex) is in `screens-src/conduction/README.md`, "The hex close button: contract for thematiq". The 13 Dec reasoning "clip-path cuts the outline, so no hex" was answered by drawing the ring as clipped pseudo-elements instead of an outline.
- **Superseded 13 Dec rule, kept for the record:** 36 px square, radius 6, focus the kit ring on the same corners, hexes reserved for identity.
- **Backdrop:** one solid cobalt-900 layer with `opacity: 0.6`. In NcModal: `.modal-mask { background: transparent }` plus a `::before` layer, because opacity on `.modal-mask` itself would fade the dialog inside it. Over cobalt-50 the dimmed ground is `#656f7f` (white card 5.08 : 1).
- **Full-bleed shell:** thematiq has no named layout option for it (`LayoutOptionsService` on main: `workplace_layout` default/light, `brand_stripe`). The flush shell is per set: baarn's `body:not(#body-login) { --body-container-margin: 0px; --body-container-radius: 0px }` and La Suite's `css/systems/lasuite/element-overrides.css`. conduction-new needs the same block.
- **App-navigation primary button:** margin `16px 12px 24px` (12 px = the row inset), 44 px, radius 6. Ruben saw it edge to edge and touching the bar on the live pipelinq page.
- **Render trap:** a 60% dim layer is invisible in the image preview the Read tool shows (it levels the image). Check a pixel with PIL (`#6c7482` under the backdrop on white) before "fixing" a backdrop that is already there.
- **Board trap:** a phone media query on a board loses to the inline `style` the boards are drawn with; use `!important` in the `@media (max-width: 720px)` block (Shell, Dialog), and set `.sc-board { width: 100% !important }` in the browser before measuring 390.

Related: [[core-button-css-outranks-scoped-rules]], [[no-accent-border-bending-round-a-corner]], [[design-system-board-sources-five-traps]].
