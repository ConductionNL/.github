---
name: compdiff-false-differences-come-from-the-tool-and-from-the-world-moving-under-the-run
description: "Many COMPDIFF board-vs-live differences in Oct 2026 were the measuring tool or the measured world, not the product: unreadable colour formats, hidden headings taken as titles, skipped board names, a stale boards copy, a test case without data, and data or code changing mid-run."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

COMPDIFF (design-system scripts/screens/compdiff, shared clone ~/memcap-work/screens/round6/COMPDIFF/ds-compdiff) artefacts found 19-22 Oct 2026:
- Colours written as color()/oklch were read as white: about 56 table-header buttons "differed" while matching. After the fix, pill and button text colours that had been silently skipped were compared too, so some counts went UP (pill text 65 to 84).
- A hidden screen-reader h2 was taken as the dialog title; empty icon slots counted as icons; repeated elements were mispaired.
- Every board whose name did not start with "Dq" was skipped (portaliq summaries short).
- The tool's boards copy was 22 commits behind design-system main (86 of 87 decidiq boards differed), so r19 measured against old boards.
- The case pages were measured on a case without a status, so the case number was compared against the board's status pill; dialogs were measured with required fields empty, so confirm buttons read as greyed out (fixed with ordered --steps); the setup wizard could never get past step 1 because it saved empty values.
- Page tabs that navigate stay links (WCAG), and the tool counted them as missing tabs (design-system #319).
- r20 was invalidated halfway because the example-set install moved dossiq's code and data under the run.
- Also (21-22 Oct): aria-hidden NcSelect chevrons (`vs__open-indicator-button`) counted as unlabelled 20x20 buttons; folder rows measured on the `li` instead of the visible button; `runall` wrote `{"error":1}` for boards when the health gate saw build-stamp=MISMATCH after a fast-forward (re-measure without the gate); `--clicks` ran before `--fills`, so interleaved sequences need `--steps` (commit 26c50c1a). 0 of N boards matching with a long unlabelled-button list is usually the tool.
**How to apply:** before a lane chases a class of differences, check the tool on one element known to match; pin the boards commit and the measured record; hold example-set installs and :8080 rebuilds until a run finishes (install as its own step before measuring).

Related: [[a-measuring-stub-can-be-the-bug-you-chase]] [[screens-match-count-reads-only-the-newest-row]] [[the-instrument-answers-about-something-adjacent]] [[screens-board-look-round6]] [[compdiff-runs-feed-the-screens-stats-page]] [[a-zero-size-button-in-the-a11y-tree-eats-the-whole-test-budget]]
