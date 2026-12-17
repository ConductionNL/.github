---
name: portaliq-collections-render-one-flat-object-per-row
description: "A portaliq collection row is always one object with top-level fields only (no nested expansion, no _extend), so leaf apps ship flat readable copies; plus render:user, rowWhen, cell widgets and default-page rules"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Learned building learniq's parent portal, 2026-10-01/02.
- One object per row; nested lists are never expanded; `fields` projects only top-level keys; portaliq sends no `_extend`. Leaf apps ship flat readable copies (learniq report cards got `periodName`, `gradeLines`).
- List-valued cells used to join with a bare comma (ambiguous next to Dutch decimal commas); since portaliq #1061 one value per line.
- If a contribution declares its own `pages`, portaliq's default pages are switched off. Default pages show only the first create form per schema (hid a second form, learniq #1614).
- `"render": "user"` on a column swaps a Nextcloud uid for the display name server side (#1077); with a `fields` whitelist the field must be in it.
- `rowWhen: {field, in}` also applies to `type: update` row actions (#1090/#1622).
- A registry `cell-renderer` entry is not applied by the index table; use a column `widget` passed through `CnAppRoot` `cellWidgets` (#1056).
- Set `showEditAction: false` and `showCopyAction: false` to stop the built-in row actions bypassing authoring routes.
