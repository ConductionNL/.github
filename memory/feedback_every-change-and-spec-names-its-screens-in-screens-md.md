---
name: every-change-and-spec-names-its-screens-in-screens-md
description: "Ruben, 10 Oct 2026 (decisions 150-152, 157): every open change and every main spec carries a screens.md naming its boards or a real no-screen reason, enforced by a spec-screens gate, and build deviations update the board in a paired PR"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Ruben asked whether all specs refer to the screens on identity.conduction.nl/screens, then: "could we gate open specs for forced screen references? and should we update skills and adr to always also update screens?"
- 150: every open change AND main spec in all 20 fleet apps has `screens.md`, lines `- <Board> https://identity.conduction.nl/screens/board?id=<app>/<Board>` (`?id=` form, not `#`).
- 151: Hydra gate `spec-screens` in ConductionNL/.github checks the dirs a PR touches and fails from day one; "not designed yet" is not a valid no-screen reason.
- 152: when a build must differ from a board, the same lane opens a paired design-system PR updating the board.
- 157: 1,367 dirs without a board were classified (existing board, "No screen" or "Design backlog"), leaving 136 boards to draw (`~/memcap-work/build-all/<app>/design-backlog.md`). Generator `~/memcap-work/build-all/bin/spec-screens.py`; re-running it overwrites hand edits.
- Skills: opsx-new/ff/continue write screens.md, opsx-apply reads the boards, opsx-verify checks UI against them, opsx-archive carries screens.md into the main spec.

**Why:** the board is the UI canon and specs drifted from boards without a mechanical check.
**How to apply:** every spec-writing brief produces screens.md; merge such a gate only after every app's screens.md PR has landed.

Related: [[adding-a-board-to-a-specs-screens-md]], [[the-drawn-boards-are-the-ui-canon]], [[specs-and-boards-fleet-first-then-build]]
