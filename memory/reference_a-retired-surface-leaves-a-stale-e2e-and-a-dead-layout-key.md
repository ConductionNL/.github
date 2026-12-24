---
name: a-retired-surface-leaves-a-stale-e2e-and-a-dead-layout-key
description: Retiring a menu entry leaves both a stale e2e assertion and a menu-layout key that points at nothing and can never report
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

Four apps in one evening, same shape: a surface moved on purpose, and TWO
followers were left behind.

1. **The e2e**, which now asserts the old shape and fails on every push.
2. **`src/menu-layout.json`**, whose `relocations` / `settingsSection` /
   `removals` are keyed by MENU-ENTRY ID. An id with no matching entry is a
   SILENT NO-OP — it reports nothing, ever.

Measured 2026-09-05: pipelinq kept `"Projects": "KccWerkplek"` after #1757 handed
projects to planninq; zaakafhandelapp kept `"AuditTrail"` in `settingsSection`
after #627 made it a Reports card (ADR-112: a report is a card OR an entry,
never both).

**Why:** the e2e is the only thing that reports, and it reports as a mystery
failure days later, on an app nobody is looking at. The layout key never reports
at all.

**How to apply:** when retiring a menu entry, grep `tests/e2e` for the route AND
the label AND the entry id, and grep `menu-layout.json` for the id. Invert the
e2e rather than deleting it — an entry restored by accident is as much a
regression as one removed by accident, and pipelinq has now done both (#1672
retired, #1728 restored, #1757 removed again). And check whether a sibling spec
already asserts the NEW truth before writing a second one.

⚠️ A deleted test can be worse than a stale one: pipelinq's "the projects page
stays reachable by direct link" asserted `[data-testid="cn-page"]` on a route
the catch-all redirects to the dashboard, so it PASSED on a page that no longer
existed and would have passed on any URL at all.

Related: [[retiring-a-menu-entry-breaks-the-e2e-that-asserts-it]],
[[renaming-a-schema-slug-has-nine-hiding-places]],
[[a-fragment-keyed-on-the-title-overlays-nothing]].
