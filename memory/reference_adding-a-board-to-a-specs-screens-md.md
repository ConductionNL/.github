---
name: adding-a-board-to-a-specs-screens-md
description: "A board counts for a spec once the spec's screens.md (or an open change's screens.md) names it as `- Board https://identity.conduction.nl/screens/board?id=<app>/<Board> (note)` on development, and the capability row's screen.board lists it; the design-system PR alone does not close the gap."
metadata:
  type: reference
  node_type: memory
  hub: hub_programmes
  visibility: public
---

How a drawn board closes a capability-coverage gap (lane boards-a, 12 Nov 2026, 24 entries over 10 apps):

1. **Draw** in `ConductionNL/design-system` on `main`, `screens-src/zuiddrecht/`. Prefer a state, tab, panel or dialog on the nearest board; a new board only for a new screen. Register a new board in `screens-src/zuiddrecht/apps/<app>.json` (rows, boards, notes `cap_<Board>` whose `Capabilities:` line names the row ids); older boards' notes live in `canvas1.json` / `canvas2.json` (grep `cap_<Board>` to find which; match the file's JSON indent, they differ per file).
2. **Link** in the app repo, `--base development`: add `- <Board> https://identity.conduction.nl/screens/board?id=<app>/<Board> (what it draws, row id)` to `openspec/specs/<spec>/screens.md` AND to `openspec/changes/<change>/screens.md` for every spec or change the row's `built.requirement` names; set the row's `screen.board` (drop a `reason` once a board exists). `capabilities.py` reads both, so a board that is only in the design-system PR still scores the row `partial`.
3. **Catalogues**: `i18n.py extract --app <app>` per touched app, translate the new strings (names, dates, amounts stay Dutch), `i18n.py check`, `i18n.py index`; regenerated stale catalogues of the app's other boards are accepted (#1156 precedent). `build.py --only` now keeps the capabilities fields in `screens.json`, so trap 3 of [[design-system-board-sources-five-traps]] no longer needs the restore step.

**Why:** the memory scout found no memory for step 2, and the closing-round audits score a row on the app repo's data, not on the gallery.
**How to apply:** one design-system PR per 3 to 5 apps plus one small docs PR per app repo; stack the second design-system PR on the first so the catalogue index does not conflict.

Related: [[screens-on-identity-conduction-nl]] · [[the-drawn-boards-are-the-ui-canon]] · [[design-system-board-sources-five-traps]] · [[specs-and-boards-fleet-first-then-build]]
