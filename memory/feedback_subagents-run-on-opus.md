---
name: subagents-run-on-opus
description: "Ruben, 2026-09-13: subagents run on Opus (model: \"opus\" on every Agent call); the day burned through three accounts' limits with Fable subagents"
metadata:
  type: feedback
  node_type: memory
  hub: dev-environment
  visibility: public
---

On 2026-09-13, after four lanes were killed by a fourth rate limit of the day ("session limit", then "weekly limit" on the previous account), Ruben said: "we are burning through our tokens too quickly ... let's make sure we use sonnet for sub sessions", then corrected: "I mean opus for sub agents".

**Why:** a driving lane costs 300k to 600k tokens; four in parallel on Fable exhaust an account's session and weekly limits within hours, and every kill costs a re-brief and a partial redo. The lanes' work is mechanical against a written brief and a worked example; Opus does it at a lower cost than the main model.

**How to apply:** pass `model: "opus"` on every `Agent` call unless Ruben asks otherwise. Keep the main session on the model he chose. Brief lanes to commit and push after every task regardless (a kill still costs the in-flight step). Related: [[a-rate-limit-kills-subagents-mid-task]] · [[working-style]]

## Amended 2026-09-25 (Ruben, learniq competitor round)
Ruben asked mid-round "can we speed this up by using more agents", then "can we do like sonnet agent, with you managing and controlling them". So for research fan-out (web research columns, code censuses, capture lanes) with the main session orchestrating, briefing, verifying and merging: **Sonnet is fine, and the cap of four is lifted for that shape of work.** The Opus rule stands for build lanes that must survive alone (commit and push after every task). Brief every agent to write its output file after each unit of work, because a 429 still kills them all at once.

- Amended 29 Sep 2026 about 21:20 (Ruben, build-all): "i herby grant merging permission, you may use sonnet where you want, and ask me the desicions trought he ask user question feature". Applied as Sonnet for spec-only decision lanes (deciding rows, writing proposals, no code) and Opus for build lanes. The first Sonnet decisions lane finished in about ten minutes, and its decisions held up.
