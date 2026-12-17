---
name: a-caldav-write-skips-the-scheduling-plugin-so-no-invitation-is-sent
description: "Writing an event straight through Nextcloud's calendar backend creates it only in the organiser's calendar; the CalDAV scheduling plugin (iTIP) does not run, so attendees get nothing"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

About 10 Sep 2026, dossiq's hearing service logged "Calendar invitations queued" and performed no write at all. When the write was made real, writing directly through the calendar backend skipped the CalDAV scheduling plugin: the event landed in the organiser's calendar and reached no attendee, the same silent failure as the log line it replaced.

- The fix must go through a path that triggers scheduling (iTIP).
- Verify in an attendee's calendar or inbox, never the organiser's.

Related: [[nextcloud-public-calendar-api-creates-but-cannot-update-a-vtodo]]
