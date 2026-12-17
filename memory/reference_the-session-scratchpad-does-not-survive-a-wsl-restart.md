---
name: the-session-scratchpad-does-not-survive-a-wsl-restart
description: "A WSL crash on 2026-09-27 wiped /tmp and with it the session scratchpad holding every lane brief, the fix ledger, the lessons file and the verification tarballs"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-27T10:35:11.489Z
  hub: dev-environment
  visibility: public
---

On 2026-09-27 WSL crashed and restarted mid-run. Every subagent died (expected), and the session scratchpad under `/tmp/claude-1000/.../scratchpad/` was gone with `/tmp`. Lost: `fix-brief.md`, `brief-wave5.md`, `fix-progress.md` (the 60-PR fix ledger), `lane-ids-wave5.md`, `doc-updates-owed.md`, `skills-fold-4.md` (about ten lessons not yet folded into hydra), `cross-lane-corrections-6.md` (never applied), `verify-983/` (tarballs and transition list).

What survived: `~/memcap-work/*` clones (with their `_lane/` state, pushed wip branches, `STATE.md`), memory files, GitHub.

**Why:** the scratchpad lives in `/tmp`, which is a fresh tmpfs after a restart. A lane that keeps its ledger only there loses it at the first crash; the memory dir and a clone's `_lane/` under `~` survive.

**How to apply:** anything a coordinator must be able to re-read after a crash (briefs, progress ledgers, lessons not yet folded, corrections not yet applied) goes under `~/memcap-work/<lane>/` or the memory dir, never only in the scratchpad. A lane's `STATE.md` in its clone and a pushed `wip/` branch are what made the 27 Sep recovery possible. Lessons that were in the lost `skills-fold-4.md` and are worth refiling: [[a-lifecycle-guard-test-must-resolve-the-guard-through-the-platform-registry]] (49 learniq guards had green tests and never ran), [[a-self-loop-transition-runs-no-guard-and-no-action]] (openregister#4074), [[a-transition-listener-behind-a-default-off-flag-is-dark]] (`transition_event_slug_contract`), a helper merging the wrong PR number (dossiq#3145), a security claim needs a live read before it goes to Ruben (learniq#963 overstated).
