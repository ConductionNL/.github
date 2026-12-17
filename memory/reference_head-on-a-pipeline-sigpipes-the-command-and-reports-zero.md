---
name: head-on-a-pipeline-sigpipes-the-command-and-reports-zero
description: "Piping a long-running check into grep|head kills it early via SIGPIPE and reports head's exit 0, so a truncated run reads as a clean pass."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

`composer check:strict 2>&1 | grep -E "..." | head -30` reported **exit 0** on
2026-09-01. The run had never got past `lint`.

`head -30` closes the pipe after 30 lines, SIGPIPEs grep and then composer, and
bash reports the **last** command's status. So the exit code belonged to `head`,
which always succeeds. The saved log ended mid-lint with `[exited with code 0]`
underneath it, which reads exactly like a completed clean run.

The pattern is worse than it looks because the grep *helped it lie*: the filter
included `error`, which matched **"No syntax errors detected"** on every linted
file, so the 30-line budget was spent before any real stage began.

🔑 **Never pipe a command whose exit code is the verdict.** Redirect to a file,
capture `$?` immediately, then grep the file:
```
cmd > "$LOG" 2>&1; echo "REAL_EXIT=$?"
grep -E "..." "$LOG"
```
🔑 The same shape hides in `cmd | tail -N`, `| head`, and `| grep -q`.
`set -o pipefail` fixes the status but NOT the truncation.
🔑 A verdict line ("ALL CHECKS PASSED") absent from the output is the tell —
an exit code is not a verdict. Check for the line, not the number.

⚠️ Related but different: composer's own 300s `process-timeout` also cuts
`check:strict` short → [[composer-check-strict-exits-0-when-its-300s-timeout-cuts-it-short]].
That one exits non-zero; this one exits 0.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

Related case (c16bbb9a, nextcloud-vue #1316, about 2026-10-06): a lane ran `npm run check:docs 2>&1 | tail -3`, saw only the "Utilities: 173/173" summary (the failure line printed earlier), did not check the exit code, and reported a pass while required CI failed. Read the exit code; never trust a tail.
