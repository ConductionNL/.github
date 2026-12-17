---
name: nextcloud-public-calendar-api-creates-but-cannot-update-a-vtodo
description: "From an app, Nextcloud's public calendar API can create a calendar object but cannot update or delete one or create the app's own list; updating needs the non-public CalDavBackend behind class_exists"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Checked against nextcloud/server v34.0.3 by hermiq lane 10 (PR #1035, 30 Sep 2026):
- `createFromString` goes through Sabre `createFile`, which only creates; writing the same UID again is a Conflict, so completing a task is impossible through it.
- hermiq completes tasks via `OCA\DAV\CalDAV\CalDavBackend::updateCalendarObject`, loaded only `if class_exists`; without it the `completeTask` tool is left out.
- `ICalendarIsShared::isShared()` tells a shared list from an owned one.
- planninq lane 20 (1 Oct 2026) confirmed for CalDAV export: no update/delete of a VTODO, no creating the app's own list; export stayed one-way.

**How to apply:** design CalDAV write-back as create-only, or guard any `CalDavBackend` use and degrade cleanly.

Related: [[a-caldav-write-skips-the-scheduling-plugin-so-no-invitation-is-sent]]
