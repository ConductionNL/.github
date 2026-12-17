---
name: a-colour-lint-test-reads-an-issue-number-in-a-css-comment-as-hex
description: "nextcloud-vue's unit test that forbids hard-coded colours in the board-look CSS flags a comment like 'design-system#147' because '#147' parses as a hex colour; write 'pull request 147' in CSS comments"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  harvested_from: 996cca68-a7f2-4025-a6d0-7b37ec4d98fc.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

2026-10-10, nextcloud-vue#1417 (tabs joining their card in `src/css/look-board-detail.css`): after merging development, "Frontend Tests (unit)" went red. The test that forbids hard-coded colours in the board-look CSS matched `#147` inside a comment that referenced "design-system#147" and read it as a 3-digit hex colour. Rewording the comment to "design-system pull request 147" turned it green (54 CSS tests and stylelint).

**How to apply:** in nextcloud-vue CSS files, never write `repo#NNN` (three, four, six or eight hex-valid digits) in comments; spell out "pull request NNN". When that colour test fails on a change that added no colour, check comments first before suspecting the CSS.

**Generalised 2 Nov 2026: nextcloud-vue unit tests read CSS files as text.** PT-T4's fix for the destructive row-action colour rewrote a shared rule in a board-look CSS file; a context-menu test that asserts that rule went red on the 24u5 promotion CI (1 of 20,503), because neither the lane nor the integrator ran it (fixed forward in #2047 by restoring the shared rule and colouring the inner button separately). 3 Nov: a colour value written inside a CSS comment again tripped the no-hard-coded-colours test. **Lane rule:** a lane that edits a nextcloud-vue CSS file runs every test that reads that file (`grep -rl <file> tests/`), not only the suites of the components it touched.
