---
name: ruben-screens-ui-rulings-29-oct-to-1-nov-2026
description: "Ruben's product rulings for the dossiq and pipelinq board-matching round of 29 Oct to 1 Nov 2026 (time format, closed cases, avatars, stalled threshold, focus rings, pipeline default, demo marker, windows per batch)."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Answers given through AskUserQuestion during screens round6 (R20), logged in R20/DECISIONS-FOR-RUBEN.md:
- Closed cases stay hidden in board and list views by default (nc-vue `heldDefaultFilters`, dossiq Cases page and board). Other defaults still give way to a link's own filters.
- Avatars keep Nextcloud's per-person colours.
- Times of day use a colon, "10:00" (nc-vue Dutch translation; 398 boards amended). Whether ranges keep "uur" was left open.
- Vastgelopen (stalled) lists show only cases idle more than 7 days.
- Focus rings stay for keyboard users; the measuring tool ignores them and focused fields are drawn with a 1px edge.
- DqDagAfsluiten keeps urgency order and shows hours beside each note; DqContact shows all 8 cases.
- Pipelines: a scoped default wins over pipelinq's shipped unscoped "Sales" default (code change).
- The demo marker is dropped from Zuiddrecht descriptions; :8080 windows run per app batch instead of waiting for all.
Coordinator calls Ruben may overturn: on an open task the board's "Afronden" moves it to in progress and completes it through the existing routes; a salutation is never derived from gender.
**Why:** these settle look-and-feel questions so lanes stop re-asking them.
**How to apply:** treat these as settled for every app on the shared library; ask again only if a board contradicts them.

Related: [[the-drawn-boards-are-the-ui-canon]] [[app-chrome-buildiq-name-ai-chat-and-board-clashes]]
