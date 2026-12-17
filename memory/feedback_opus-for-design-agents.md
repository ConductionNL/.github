---
name: opus-for-design-agents
description: "Design and board-drawing sub-agents run on Fable, build sub-agents on Opus, never Sonnet for either (Ruben, 12 Oct 2026; replaces \"design on Opus\" of 10 Oct)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 17d45dde-a932-4918-be74-80fb6cf6df50
  modified: 2026-10-12T14:44:54.968Z
  hub: hub_agent-orchestration
  visibility: public
---

Design sub-agents (drawing boards, screens, UI design drafts) run on Fable. Build sub-agents (code, spikes, plugins) run on Opus. Neither runs on Sonnet.

**Why:** Ruben, 10 Oct 2026, on Opus over Sonnet for design: "its way better at designing then sonet". On 12 Oct he asked for Fable design agents twice: in the morning for the OpenProject mail boards (to limit tokens), and in the afternoon as a plain instruction: "Use opus for building sub agents an fable for design sub agents". My reading: the second one is the standing split, not a one-off.

**How to apply:** pass `model: "fable"` on every Agent call whose job is design, `model: "opus"` on every Agent call that builds. Sonnet stays fine for CI/CD shepherding and verify-and-tick sweeps. Related: [[the-drawn-boards-are-the-ui-canon]], a private note.

**2026-11-22 slip:** I briefed Opus BUILD lanes to "also update the boards" for Ruben's launchpad review, so design-system #1188, #1189, #1190 and #1191 were drawn by Opus; Ruben asked "did we use fable?". Rule of thumb: a build brief never includes board work. Split it: the build lane changes code and specs, and a separate Fable agent (`model: fable`) draws the boards, starting from any branch the build lane already pushed.

**Design stays local, not in the cloud pool** (Ruben, 16 Dec 2026: "should the design not be done locally by fable?"). The pool workers run Sonnet or Opus, never Fable. A design lane in `accounts/LANES.tsv` therefore breaks this rule. On 16 Dec I queued design-wcag-boards-r1 there and worker ag-6 started it (design-system#1549), so I stopped it and handed it to the local Fable agent. Building stays in the pool. Drawing, WCAG fixes on boards and dark twins run on a local Fable sub-agent. Related: [[boards-for-restyled-apps-follow-the-real-dom]], [[coordinator-pool]].
