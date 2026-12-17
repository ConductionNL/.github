---
name: every-capability-needs-a-recorded-requirement-and-built-must-be-backed-by-code
description: "Ruben, 11-12 Nov 2026 (decisions 387, 389): every capability row needs an OpenSpec requirement whose scenarios say what the row says, and a row marked built that the code does not back loses that status"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- 11 Nov: "We should also have open specs for all capabilities" (387), backend rows as well as screens; main spec or open change; decided-no rows stay out.
- 12 Nov: "if something is build but the code doesn not support that we should remove the build status" (389). About 60-72 rows moved from built to specified with a "Not built:" line and a `built.plan` (most in opencatalogi 22, filinq 9, shillinq 8, humaniq 8). Example: shillinq `SoftCloseExecutor.php:469` calls a nonexistent `matchForPeriod`.
- 12 Nov: "dossiw should use open registers as bpmn engine" (393): BPMN imports into OpenRegister and runs as a native flow; no dossiq engine or modeller. 395: dossiq case notes stay in dossiq as OpenRegister notes; changes covering no capability are triaged per app and closed only with Ruben's approval.

**Why:** audits found built rows whose own evidence said the code does not work.
**How to apply:** a spec lane checks every built row against evidence and code (grep evidence for "no caller", "does not exist", "unreachable"); apply 389 yourself rather than queueing it as a question; real row/spec mismatches go to Ruben via AskUserQuestion.

Related: [[ask-decisions-through-askuserquestion]], [[fleet-capability-spec-closing-round-2026-11]]
