---
name: two-runs-writing-one-result-file-mix-their-verdicts
description: "Restarting a check that writes per-step exit codes to a fixed rc file, while the previous run was still in its later steps, produced one file holding both runs' lines; it read as a verdict for a tree neither run tested."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  harvested_from: 04fa8868-461a-4079-b45e-0ed8f9674db5.md
  visibility: public
---

keepiq-issues, 2026-10-02: `check.sh <lane>` writes one line per step (`strict 0`, `vitest 0`, `gates 1`, `npm-...`) to `<clone>/.lane/rc.txt`. I started a new run on #896 after the lane's fixes while the OLD run was still in its gates and npm steps. The new run truncated the file; the old run kept appending. Result: a file with a `head` line and gates/npm lines but no `strict` or `vitest` line, describing a tree I had changed underneath the old run.

Related traps in the same programme:
- A lane wrapped its check in `timeout 3000`; waiting for one of the three fleet build slots (`with-slot.sh`) can eat that budget and kill the check mid-step, leaving a half-written file that reads red.
- Checks started as Bash background tasks die on a Claude Code process restart; `setsid nohup` ones survive and keep writing.
- The head line must be written by the run itself; a `head` read before the new run reset the file belongs to the old run.

**How to apply:** one run per result file. Before restarting, find the old run's PID in that clone and stop it by PID, or write to a per-run file (`rc-<sha>-<epoch>.txt`). Trust a result only if it has every expected step line and its own head sha matches the commit you will merge.

Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]] [[parallel-npm-builds-oom-kill-wsl]]
