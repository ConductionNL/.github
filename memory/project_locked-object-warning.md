---
name: locked-object-warning
description: Detail page template should show warning when object is locked — investigate OpenRegister lock mechanism and add UI
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

When viewing a locked object on a detail page, display a warning banner at the top.

**Why:** Users need to know an object is locked before trying to edit it — prevents confusion and lost work.

**How to apply:**
- Investigate OpenRegister's `locked` property on ObjectEntity (seen as `"locked": null` in API responses)
- Find how locking works (who sets it, what the value contains when locked)
- Add a warning banner component to the detail page template (CnDetailPage or app-level)
- Show lock owner and reason if available
