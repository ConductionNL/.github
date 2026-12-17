---
name: compdiff-exempt-only-collapses-marked-panels
description: compdiff --exempt side-states only removes panels carrying data-compdiff-exempt; read exempted.board in the result JSON and split by unchanged boards before blaming side states for a drop
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

r47 (5 Nov) fell to 17 of 81 MATCH and I blamed side-state panels. The rerun with `--exempt "banner|side-states"` (r47m) still gave 19 of 82: only 47 of 82 boards had an exempted region, and 89 of 246 "missing on live" items sat on boards with no marker at all.

**Why:** an exemption flag reads as "side states are out", but it acts only on elements a board marks. `exempted.board: []` in `<Board>.json` means nothing was removed.

**How to apply:** before explaining a drop, (1) count `exempted.board` across the run, (2) compare on boards in both runs, (3) split by boards whose HTML did not change between the two `tool+boards` commits in RUN-INFO. Flips on unchanged boards are the ones that can't be the boards' doing. Related: [[the-instrument-answers-about-something-adjacent]].
