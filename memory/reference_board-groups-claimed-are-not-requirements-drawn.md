---
name: board-groups-claimed-are-not-requirements-drawn
description: "All 80 dossiq board groups merged read as done, but an independent read found 89% drawn, 61+ requirements undrawn and 9 of 40 sampled audit items missed (3 Nov 2026); measure requirements against board text before saying done"
metadata:
  node_type: memory
  type: reference
  hub: hub_patterns-research-and-reasoning
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-03T22:36:42.438Z
  visibility: public
---

On 3 Nov 2026 I told Ruben all dossiq boards were drawn because all 80 groups of the gap list had merged PRs. A separate lane then read requirement THEN lines against board source: 89.1% of real screen requirements drawn, a floor of 61 undrawn, 9 of 40 sampled audit items missed, and the capability row 5.7 broken by the round itself.

**Why:** the claims file and merged PRs measure lanes finishing, not requirements on a board. The audit heuristic also errs both ways: 5 of 18 items it scored as drawn were wrong, and its `boardtext.py` strips `<svg>`, so chart labels read as missing.

**How to apply:** report "groups drawn" as that, never as "the app is drawn". An app is done only after an independent lane samples the original undrawn list and reads the THEN lines. A sample drawn one per board from rows that match quoted strings (learniq, 40 of 40) is weaker than a sample of the audit's own list (dossiq, 31 of 40): say which one it is. Related: [[the-instrument-answers-about-something-adjacent]].

3-4 Nov control samples: 7% (learniq) and 17% (portaliq) of rows the audit scored DRAWN were undrawn, so the drawn list needs reading too.

- Full reads, 4-5 Nov 2026: each deeper read found more. On learniq the miss count went from 16 (sampled rows) to 39 (all THEN/AND lines), then 8, 12 and 22 (whole boards); the miss rate fell from about 10% to about 4% per round.
- Rows classed backend-only were partly visible (learniq 14.8%, pipelinq about 20% in a sample), so sample them too.
- The largest cause of failure was a requirement drawn on a board its spec folder does not name. A board PR must add the screens.md line for every board it draws on.
