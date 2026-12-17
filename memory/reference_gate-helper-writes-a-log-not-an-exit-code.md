---
name: gate-helper-writes-a-log-not-an-exit-code
description: "hydra-gates helpers write findings to the log path in argv[1] and exit 0 — reading stdout or the exit code reports a clean run while findings sit in the file"
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-15T19:32:10.307Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

`check_relation_dialect.py` (gate-54, and the same shape in its siblings) takes
`argv[1]` as a LOG PATH and `argv[2:]` as the files to inspect. It writes every
finding to that file. The runner then counts lines:

```sh
_rd_fail=$(grep -cv '^WARN:' "${_rd_log}")
```

**stdout is discarded (`>/dev/null`) and the exit code is 0 whether or not it
found anything.** The exit code only becomes non-zero when the helper CRASHES —
which the runner treats as "wiring", a separate verdict from "failed".

I ran it four ways and called procest clean each time:

| what I ran | what happened |
|---|---|
| no args | `argv < 3` → early exit, **nothing scanned** |
| log + 22 files, base set | 6 findings written to the log, exit 0 → I read "EXIT=0" |
| same, no base | 6 findings, exit 0 |
| on the PR merge tree | 6 findings, exit 0 |

Every run had already found the bug. I only saw it when I read the runner and
noticed the `grep -cv` line.

**Run the gate's own script AND read the artefact its own runner reads.** For
these helpers that is the log file, never stdout and never `$?`. Print the file
count too — `argv < 3` and a zero-length glob both look like a pass.

Related: [[reference_an-instrument-built-from-the-same-source-is-blind]],
[[quality-tooling]], [[evergreen-refs]].
