---
name: grep-reports-no-match-when-it-timed-out-or-saw-a-binary-file
description: "A grep that timed out, or that treats a text file as binary because of one NUL byte, prints nothing and reads as 'not present'; both produced false absences in Sep 2026"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: a54bb43a-68ce-4e77-bb93-34813b890467.md, 41f0824f-6d90-4735-9d7f-919029f57394.md
  visibility: public
---

Two ways an empty grep result was read as "absent" when nothing had been measured:

1. **Timeouts counted as no match** (2026-09-15, fleet consolidation). A whole-tree containment script grepped development for each candidate branch's patterns under a timeout. A timed-out grep returned no output, which the script scored as "0% landed", so already-merged branches read as unmerged. Fix: record a timeout as UNKNOWN, separate from a real no-match (grep exit 1 vs 124 from `timeout`).
2. **One NUL byte makes grep treat a file as binary** (2026-09-23, portaliq `trafficSummary.js`). A string literal held a literal `\x00` key separator, grep printed nothing for a function that was there. `grep -a` reads it; a Python script had to match the exact byte. The NUL went away in portaliq#812.

**How to apply:** before believing an empty grep, check its exit code and run a control pattern you KNOW is in the file or tree.

Related: [[the-instrument-answers-about-something-adjacent]] [[inline-find-is-bfs-and-fails-relative-dates-silently]]
