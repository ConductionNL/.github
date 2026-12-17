---
name: a-subagent-cannot-write-a-report-file
description: "The harness refuses a subagent's Write of a report or findings file ('Subagents should return findings as text'); a research lane briefed to save report.md hands it back as text, so the coordinator must save it or the evidence exists only in the transcript"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

Happened twice in the portal-design programme: the component-inventory lane (2026-10-02, `~/memcap-work/portal-design/inventory/report.md`) and the themes research lane (2026-10-04, `themes/report.md`). Both created the directory, were refused the Write with "Subagents should return findings as text", correctly did not work around it through Bash, and returned the full report in the hand-back. The coordinator transcribed the themes report itself.

Other lanes wrote STATE.md ledgers and code files without trouble; the refusal targets report or summary files.

**How to apply:** in a research brief, do not ask the lane to save its report to a file; ask for the report in the hand-back and save it yourself if it must outlive the session. Never treat an empty report directory as "the lane found nothing".

Related: [[the-session-scratchpad-is-shared-by-every-subagent]] [[a-rate-limit-kills-subagents-mid-task]]
