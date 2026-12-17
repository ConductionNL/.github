---
name: method-exists-is-false-for-nc-entity-magic-setters
description: "method_exists() is FALSE for NC Entity @method/__call setters, so a method_exists-guarded copy loop silently sets NOTHING — launchpad version restore never restored anything (2026-08-04)."
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-04T05:50:48.163Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**`method_exists($entity, 'setFoo')` is FALSE for every Nextcloud `Entity` setter provided by `__call` and documented only as `@method`.** A copy loop guarded by it assigns **nothing** and fails silently.

launchpad `DashboardVersionService::applySnapshotPayload()` did exactly that. 31 of `WidgetPlacement`'s 33 setters are magic; only 2 are real. So restore wiped the placements and inserted a row with **only** `dashboardId` set — every other column took its DB default. It surfaced as:

```
SQLSTATE[23502] null value in column "widget_id"
Failing row: (13, 1, null, 0, 0, 4, 4, 0, 1, null, ...)
```

🔑🔥 **The failing row WAS the diagnosis.** `grid 4x4 / is_compulsory 0 / is_visible 1 / show_title 1` are the *column defaults*; `widget_id` is the only NOT NULL column with no default, so it is simply the first thing the DB could object to. When an insert fails, compare the row against the schema defaults — an all-defaults row means the hydration never ran.

Fix: `property_exists($entity, $field)` then call the magic setter. Also in that loop: JSON-blob TEXT columns need their **array** setters (`setStyleConfigArray`), or `setStyleConfig(array)` stores the literal `"Array"`; and a snapshot's own `dashboardId` must be IGNORED or a snapshot from one dashboard relocates placements onto another. (lp#41)

⚠️🔥 **Restore had NEVER worked, and the commit that added it claims the opposite** — "the C3 fix that makes restoreVersion an actual state restore rather than a no-op". It was still a no-op; it crashed before it could prove otherwise. Prose in a commit message is not evidence.

🔑🔥 **Why no test caught it — TWO independent insulating layers.** Both matter, because fixing one still leaves the loop unreached:
1. all 3 existing restore tests stubbed `findByDashboardId()` → `[]`, so the loop body never executed;
2. the shared `makeDashboard()` fixture sets **no id**, and the method returns early on `id === 0`.

🔑 The replacement tests assert the **values arriving at the mapper** — the only way to distinguish "restored" from "inserted a blank row". Deliberately choose fixture values that DIFFER from every column default: asserting `gridWidth === 4` would have passed against the bug. See [[dead-gates]] and [[api-green-is-not-ui-green]].

⚠️ Fixing it pushed the method past three phpmd thresholds at once (cyclomatic 16, NPath 1328, 102 lines). Extract a helper rather than suppress — the method genuinely was doing too much.
