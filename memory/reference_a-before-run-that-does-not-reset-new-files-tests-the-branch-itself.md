---
name: a-before-run-that-does-not-reset-new-files-tests-the-branch-itself
description: "A 'fails on development, passes on the branch' check that resets only changed files silently runs the branch's own code for a branch that ADDS a file, and a docs check read by its last lines hid failures; reset the whole tree for the before-run and read nextcloud-vue's docs checks by exit code, both of them."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Two flaws in lane COMP's nextcloud-vue verify script, found 18-19 Oct 2026.
1. **New file, no "before":** for a branch that adds a new component file, the "before" run kept that file in place, so the "fails without the change" proof silently tested the branch's own code. Fixed: verify-branch.sh resets `src/` and `l10n/` for the before-run; a manual run against development then showed 5 of 9 tests failing, as it should.
2. **Tail hid the docs failure:** the docs check printed only its last three lines, which were always passing ones, so a failure higher up never showed and earlier "docs passed" results could not be trusted. All 30 branches were rechecked by exit code.
3. **Two different docs checks:** nextcloud-vue batches dropped branches (CnChoiceCards readonly prop, CnChartWidget option, side cards item 51) because a new prop was not documented. "Docs are up to date" passing does not mean "every option is documented"; run both (`check:jsdoc` and `check:docs-mdx` / docs-fresh) before handing a branch to the batch.
4. On the sidePanelWidgets branch (5 new files) the spec suite could not load at all, so 0 tests ran, which only looks like a fail. Count "suite failed to load" separately from "assertion failed", and do the before-run by checking out the base tree (or a worktree), not by reverting a file list.
**How to apply:** a before/after proof must reset every path the branch touches, including additions; read verdicts from exit codes, never from a tail.

Related: [[the-instrument-answers-about-something-adjacent]] [[a-fails-without-the-change-check-can-wipe-uncommitted-work]] [[a-measuring-stub-can-be-the-bug-you-chase]]
