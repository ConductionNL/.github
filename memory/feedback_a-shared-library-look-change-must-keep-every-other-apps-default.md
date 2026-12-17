---
name: a-shared-library-look-change-must-keep-every-other-apps-default
description: "A nextcloud-vue change made to match one app's board must leave every other app's current look unchanged by default; the new look is an opt-in setting the target app switches on, and the PR runs every spec that uses the changed component."
metadata:
  type: feedback
  node_type: memory
  hub: hub_blast-radius
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Screens round 12, 17 Oct 2026, dossiq-only focus while pipelinq was paused:
- #1748 (titled card frame around app widgets in side columns and tab stacks): L25 counted 20 places in pipelinq and portaliq whose widgets already draw their own card; shipping it on by default would have doubled every one. Made opt-in per widget.
- #1742 (compact admin version card): removed the app-name row and button line for every app, while pipelinq's board PqBeheer draws both; CI then failed a pipelinq-shaped browser test twice. Each difference became a setting that keeps the old card by default; dossiq turns it on.
- #1734 removed a card header line from every dashboard card; a stat-tile test caught it, narrowed to the chart cards the boards draw without one.
**Why:** each app's boards are its own canon, and a library default change lands silently in apps nobody is measuring that night.
**How to apply:** for any board-look library PR, ask "does this change what another app renders with no config change?"; if yes, make it a setting defaulting to today's look. Run every spec that uses the changed component, not only the edited specs; never edit the guarding test to pass.

Related: [[the-drawn-boards-are-the-ui-canon]] [[a-css-class-rename-in-a-shared-lib-breaks-consumers-silently]]
