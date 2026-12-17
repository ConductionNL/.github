---
name: a-stale-compdiff-copy-drops-unknown-flags-without-a-word
description: "An old copy of the compdiff tool silently ignored flags it did not know (--steps), so rows measured the wrong tab and a phantom regression (DqZaaktype NO-MATCH 16) was reported; use the main clone and rely on the new unknown-flag guard."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

2026-11-02. `round6/COMPDIFF/compdiff/` was a 19 Oct copy: no `--steps`, wrong boards path, and a parser that dropped unknown flags without output. DQ-BIG's measure kit passed the DqZaaktype URL without the `--steps` that opens the "Fasen en taken" tab, so live stayed on "Overzicht" and 16 items "regressed" while the board PNGs were byte-identical. Re-running r44's exact rows (steps included) gave MATCH 0 failing.
- Fix: new clone at COMPDIFF/ds-main, the old folder's runnable files now forward to it; design-system #954 makes compdiff.mjs exit 2 on a flag not in flags.mjs (`--list-flags`) and runall.sh refuse such rows. COMPDIFF_BIN in env.sh pointed at a diverged ds-compdiff clone (2098 local commits vs 85 on origin).
- 30 Oct 2026: the shared COMPDIFF/ds-compdiff could not fast-forward ("ahead 2098, behind 33"); lanes ran from `--depth 1` clones of main with COMPDIFF_BIN pointed at them. A depth-1 clone cannot prove by git log that a fix is in it; use `gh api .../compare`. The shared checkout is pull-only; note the tool commit in RUN-INFO, and compare a run's verdicts row count with its board count (r36 had 52 of 74 rows).
**Why:** a measurement script that omits one column of a spec row measures a different page and the verdict looks like an app regression.
**How to apply:** build kit rows from the run's own specs.tsv (never retype flags), use the ds-main / ds-kit copy, and treat an unexplained NO-MATCH on a board that matched yesterday as a spec-row diff first.

Related: [[compdiff-runs-feed-the-screens-stats-page]] [[a-measuring-stub-can-be-the-bug-you-chase]] [[screens-board-look-round6]]
