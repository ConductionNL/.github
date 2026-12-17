---
name: or-object-file-tags-are-visible-system-tags-that-flood-admin-activity
description: "OpenRegister creates a visible, user-assignable Nextcloud system tag (`object:<uuid>`) for every object that has files, and Nextcloud announces every new tag to all admins, so admin activity feeds and the Files tag picker fill with noise; since openregister #4687 (19 Oct 2026) new ones are hidden, existing ones stay visible."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 19 Oct 2026 by dossiq lane I while checking why pieter's "Recente activiteit" (DqMijnWerk) was full of noise: 26 of his last 200 activity entries were "created system tag" lines.
- **Cause:** OpenRegister links files to their object through a Nextcloud system tag named `object:<uuid>`. It created these tags visible and assignable, so they also showed in the Files tag picker and users' tag lists. Nextcloud announces each tag creation to every admin.
- **Fix:** openregister #4687 (merged 19 Oct 2026) creates new `object:` tags hidden and non-assignable. Tags people make themselves are unchanged.
- **Not fixed:** existing tags stay visible. No repair step was written, because changing thousands of tags makes Nextcloud announce each change to all admins again. Filtering "created system tag" lines out of the activity widget was nextcloud-vue library item 76.
- Nextcloud's systemtags TagListener publishes the "created system tag" activity to every admin whatever the tag's visibility, so #4687 does not stop the feed. The widget-side filter is nc-vue CnNcWidgetWidget `excludeApps` / `excludeTypes` (library item 76).
**How to apply:** when an admin's activity feed or the tag picker on an OR instance is cluttered with `object:` tags, this is the cause; do not hide old tags in bulk without first deciding how to avoid the activity flood.

Related: [[the-instrument-answers-about-something-adjacent]]
