---
name: app-chrome-buildiq-name-ai-chat-and-board-clashes
description: "Ruben 20 Oct 2026: the buildiq header button's accessible name is 'buildiq' (live follows the boards, not 'Bewerken met Buildiq'); the floating hermiq 'Open AI chat' button stays and the BOARDS add it; when Pt and Dq boards disagree, the dossiq boards win"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-21T00:09:18.120Z
  visibility: public
---

Three app-chrome rulings from the dossiq/portaliq board measurement (screens r20, 20 Oct 2026):

1. **Buildiq button name = "buildiq".** 936 boards use `aria-label="buildiq"`; live said "Bewerken met Buildiq". I recommended changing the boards (WCAG 2.4.6, a more descriptive name); Ruben chose live takes "buildiq".
2. **"Open AI chat" floating button stays.** It's a feature users have. The boards draw it too; it must not be hidden or moved into a menu. (A lane had built `fix/app-chrome-board-look` that hid it under the board look; abandoned.)
3. **Board clashes: dossiq boards win.** Where Pt* and Dq* boards disagree (row menu border 1px vs none, pager 34 vs 36px), the library follows Dq and the other boards are updated.

**Why:** the boards are the UI canon ([[the-drawn-boards-are-the-ui-canon]]), but a live feature the boards lack is added to the boards, not removed from the product.

**How to apply:** compdiff chrome items for these three are "in progress elsewhere", not lane work. When two app families' boards conflict, default to the dossiq boards and update the rest.

**29 Oct to 1 Nov 2026, applied to pipelinq too:** the "dossiq boards win" rule was used for every Pq/Dq clash (PqWachtrij lenses moved above the card as DqTeamwachtrij draws them, design-system #788; Pq dialog subtitles and table rows on the Dq spacing). Before any shared nc-vue look change ships (right-aligned columns, the buildiq button in embedded lists, dashboard row chevrons, dialog field spacing), the lane checks every matching dossiq board first, by CSS injection on :8080, and proves zero movement. Where a library change would move a matching dossiq board (e.g. select size, 8 to 20 px on four Dq dialogs), the fix goes into the other app's own CSS or its board instead.
