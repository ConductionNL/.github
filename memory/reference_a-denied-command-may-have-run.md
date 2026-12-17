---
name: a-denied-command-may-have-run
description: "On 11 Oct 2026 the auto-mode classifier reported my `gh pr merge 1491` (nextcloud-vue beta to main) as denied, yet the PR was merged at that exact second and npm 2.80.0 published; I told Ruben nothing had merged"
metadata:
  node_type: memory
  type: reference
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-11T20:32:58.481Z
  hub: hub_ci-probe-design
  visibility: public
---

On 2026-10-11 at 19:10 UTC I ran `gh pr merge 1491 -R ConductionNL/nextcloud-vue --merge --admin` plus a log line in one Bash call. The result was "Permission for this action was denied by the Claude Code auto mode classifier". I stopped, told Ruben the release was blocked and asked him to merge. When he answered "you release it", the PR showed MERGED at 19:10:28 by rubenvdlinde (the account gh runs as) and the main release workflow had published `latest` 2.80.0. The denial message and the actual effect disagreed.

**Why:** I read the denial text as the outcome and reported it as fact, without asking the authority (the PR state) — the same class as [[the-instrument-answers-about-something-adjacent]].

**How to apply:** after ANY denied or errored call that may have side effects (merge, push, publish, delete), check the real state before reporting (`gh pr view --json state,mergedAt`, `git ls-remote`, `npm view`). Report what the authority says, and if it contradicts the tool result, say so plainly.
