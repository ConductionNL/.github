---
name: nextcloud-34-has-no-color-warning-light-so-the-fallback-always-wins
description: "Nextcloud 34 defines no --color-warning-light, so `var(--color-warning-light, #fdf1d6)` always renders the fallback and a theme cannot change it; use an app or theme token that exists (--nl-color-orange-light via --cn-board-notice-bg)."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 23 Oct 2026: the board's "Advies gevraagd" notice and the record-list warning notice (`.cn-record-list__notice--warning`) read live #fdf1d6 / rgba(255,196,0,0.12) against the board #FFF4DE.
- Cause: nc-vue `look-board-detail.css` used `var(--color-warning-light, <literal>)`; NC 34 has no such variable. thematiq cannot supply it either: its inventory test forbids assigning a Nextcloud-style variable that Nextcloud does not have.
- Fix (nc-vue `fix/board-notice-warning-tint`): read `--nl-color-orange-light`, exposed as the token `--cn-board-notice-bg` (nc-vue's no-colour-literal test forbids a literal fallback in the rule). Text colour comes from `--color-warning-text`, set by thematiq (#1377).
**Why:** a themeable-looking `var(--x, fallback)` is a hard-coded colour when x does not exist.
**How to apply:** before relying on a `--color-*` variable, check Nextcloud (and thematiq) really defines it on the target version; otherwise theme through a token that exists.

Related: [[thematiq-link-and-widget-rules-beat-component-styles]]
