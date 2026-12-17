---
name: a-check-strict-verdict-needs-an-undisturbed-run-and-its-pass-fail-line
description: "A composer check:strict result only counts when the run was left alone (not backgrounded with a bare &, no branch switch or edit under it) and you read its final pass/fail line, not the PHPUnit line."
metadata:
  type: feedback
  node_type: memory
  hub: hub_ci-local-verdicts
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Four lane slips in 28 to 29 Oct 2026, all producing a false or void verdict:
- DQ-L1 reported check:strict green for `contact-sync-card` after reading only the test line; the log's phpmd line was red (coupling 14). It then read the pass/fail line of every strict log and the other heads were green.
- DQ-L4 switched branches in its clone while check:strict round 3 was running, which voided the run; it reran on a clean local merge.
- DQ-L6 started check:strict with `&` and it died at psalm when the lane's shell exited, so the earlier "run" proved nothing. Editing files under a running gate corrupts it too, so it waited ~20 min before editing.
- A bare `&` merge chain (pq-b5h) outlived its lane with no task id and had to be followed by its log tail.
**Why:** a lane's "green" without the final ALL CHECKS PASSED line, or from a disturbed run, is not a verdict.
**How to apply:** run it once, foreground or with run_in_background, leave the clone alone until it ends, and quote the pass/fail line. State in the PR body when a part was not rechecked (psalm hung at load ~48; CI's PHP Quality job covers it).

Related: [[head-on-a-pipeline-sigpipes-the-command-and-reports-zero]]
