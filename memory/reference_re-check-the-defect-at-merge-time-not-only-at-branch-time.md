---
name: re-check-the-defect-at-merge-time-not-only-at-branch-time
description: "I checked gate-111 was unregistered before branching, another session fixed it mid-flight, and my merge registered it twice on main."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T10:30:58.158Z
  hub: hub_agent-orchestration
  visibility: public
---

I measured that gate-111 was unregistered, wrote #706 against that, and merged
it. Between those two moments #700 merged `50ee1ffe`, "wire gate-111 into the
runner", fixing the same defect. `main` ended up with the gate registered
**twice**.

**Why:** [[check-for-a-parallel-fix-before-building-one]] says search before
building. I did. The gap is that I never searched again before MERGING, and a
PR can sit in CI for half an hour on this repo.

🔑 **Re-run the original measurement immediately before merging**, not only
before branching. For a gate: `grep -c 'GATE <n>'` on the CURRENT base. For a
fix: re-read the base's file, not the branch's.

⚠️ **`check_gate_numbers_unique.sh` cannot see this.** It counts
`_pass|_fail|_skip <n>` OCCURRENCES, so two complete blocks for one gate still
report "91 gates, every number claimed once" and stay green. The duplicate is
only visible as `grep -c 'GATE <n>' == 2`.

The cost is real: two blocks reporting one number means one verdict overwrites
the other in the report, and the COVERAGE tally counts one slot for two gates,
so a gate that never ran is indistinguishable from one that passed.

**When both fixes are good, keep the one that landed first** and delete yours.
Theirs is already the base everyone else built on. (#710 did this.)
