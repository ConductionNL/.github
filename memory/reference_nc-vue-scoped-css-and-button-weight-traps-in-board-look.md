---
name: nc-vue-scoped-css-and-button-weight-traps-in-board-look
description: "Three nc-vue CSS traps seen in the board-look work: a scoped rule written in a different component than the element's never applies, NcButton's own position:relative beats a scoped position:absolute at equal weight, and border-radius 50% on an icon-only NcButton pads it huge."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- `.cn-detail-page__catalog-action` is rendered by CnDetailWidgetHeaderItems but its scoped style sat in CnDetailWidgetHost; a scoped rule from another component never reaches it, so the button fell back to Nextcloud's bare 15px / 50px button in every look. Move the rule into the component that renders the element.
- The user-settings dialog close button set `position: absolute` in a scoped style, but NcButton's `position: relative` won at equal specificity; the button stood in the flex row at 34x575. Make the placement rule one class heavier.
- Setting `border-radius: 50%` on an icon-only NcButton breaks it: NcButton pads itself with `--button-radius`, so 50% gave a 450px wide button. Use a px radius (22px for a 44px button).
**How to apply:** when a board-look rule "does nothing", check which component renders the element and the cascade weight before raising specificity; inject the rule in the live page first and measure.

Related: [[thematiq-link-and-widget-rules-beat-component-styles]]
