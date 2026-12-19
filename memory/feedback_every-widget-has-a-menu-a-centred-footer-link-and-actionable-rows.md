---
name: every-widget-has-a-menu-a-centred-footer-link-and-actionable-rows
description: "Ruben 18 Dec 2026: EVERY widget has the ⋯ menu top right (default items bug report, documentation, ... plus widget-specific actions like create task), its 'Alle taken / All ...' link centred in the footer, and actionable rows (a task row has a checkbox to complete it from the widget)"
metadata:
  type: feedback
  hub: working-style
  visibility: public
---

Ruben, 18 Dec 2026, on Launchpad's "Mijn taken" widget on cloud: "For ALL widgets i would always expect the top right corner to be the ⋯ menu and the 'All tasks / Alle taken' etc. link to be centered in the footer. I would expect the ⋯ menu to contain the default menu items (bug report, documentation etc) but also widget specific actions (like create task). I would expect every widget to be actionable (eg task to have a checkbox so that they can be completed from the widget)."

**Rule (widget chrome, all widgets, all apps):**
- Header: title left, the **⋯ menu top right**. The menu holds the default items (report a bug, documentation, and the other standard items) plus the widget's own actions (create task, new ticket, ...).
- Footer: the "see all" link ("Alle taken", "Alle tickets", "Agenda") **centred in the footer**, not in the header's right corner.
- **Rows are actionable** where the object allows it: a task has a checkbox that completes it in place; other objects get their primary action (open, accept, reply).
- **One hover and one focus state for every widget type**, KPI/stat cards included (Ruben, same day: "Mouse over of the kpi cards should be the same as on the other widgets").
- The "—" in "Mijn taken" was the empty due-date column (no due date), not an action. Columns that are empty for most rows are noise.

**How to apply:** this is shared chrome (nextcloud-vue widget wrapper / Launchpad widget renderer), so it is designed once (boards, per [[the-drawn-boards-are-the-ui-canon]]), specified once, and built in the shared component, never per widget. Related: [[pages-are-manifest-config-over-abstract-widgets]].
