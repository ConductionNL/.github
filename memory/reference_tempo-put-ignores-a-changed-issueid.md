---
name: tempo-put-ignores-a-changed-issueid
description: Tempo's PUT /4/worklogs/{id} silently keeps the old issue when issueId changes; moving a worklog is DELETE then POST, and a POST-first move hits the 24 h day limit
metadata:
  type: reference
  hub: hub_business
  visibility: public
---

🔴 **`PUT /4/worklogs/{id}` with a new `issueId` returns success, bumps
`updatedAt`, and leaves the worklog on its OLD issue.** Seen 2026-12-14 moving
147 worklogs onto other issues: the script
printed "moved 147", the read-back showed 0. Duration changes via PUT do work
(the 8 h/day change the same day read back correctly), so a PUT that "worked"
before proves nothing about the issue field.

🔑 **A move is DELETE then POST.** POST-first is the safe order in theory (an
interrupted run leaves a duplicate, not a loss), but Tempo refuses a day over
24 h ("30h 45m is meer dan dagelijkse limiet van 24h"), and a full day plus its
own copy crosses that. So: write the full POST body to a progress file, DELETE,
POST, record the new id. A rerun re-posts any body without a new id.
A private move script is the worked example.

🔑 Always read the target back by issue after a move; the exit status and the
"moved N" count are not evidence. Related: a private note,
a private note.
