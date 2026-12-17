---
name: screens-lane-token-costs-per-lane-kind
description: "Measured on the screens round of 4-5 Nov 2026, a build lane costs about 300k-500k tokens, a backend lane 450k-510k, an integrator 100k-200k and a small lane 90k-300k, so a wave of 4 to 6 lanes costs about 1.5M-2.5M tokens plus coordination."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

From the subagent usage of the 4-5 Nov 2026 dossiq and learniq waves (DQB-B..E, LQB-*, DQB-S1/S2, INT-24u10, INT-LQ-B4, gap/tooling/redraw lanes):
- build lane: 300k-500k; backend lane: 450k-510k; integrator: 100k-200k; small lane (gaps, tooling, redraw): 90k-300k;
- one wave of 4-6 lanes: about 1.5M-2.5M, on top of the coordinator reading every report and merge.
The coordinator cannot see the account's remaining budget; it only notices limits when hit. Estimated remaining dossiq+learniq work on 5 Nov: 6-10 waves, about 12M-20M tokens.
**How to apply:** when Ruben asks whether work fits the budget, estimate in waves with these numbers. Savings that were then applied: mechanical lanes (window runs, data, redraws) on Sonnet, shorter lane reports, no narration of interim notices.

Related: [[use-more-subagents-to-go-faster]] [[subagents-run-on-opus]] [[keep-six-screens-subagents-running]]
