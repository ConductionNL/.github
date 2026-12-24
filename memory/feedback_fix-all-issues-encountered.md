---
name: fix-all-issues-encountered
description: Bugs, test failures, and quality-gate violations must be fixed when encountered — pre-existing status is irrelevant. Don't claim a gate "passes" if it doesn't.
originSessionId: dd8520b9-7abd-4b95-9267-39346f76b5f7
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
Any bug, failing test, or quality-gate violation encountered while working on a task must be fixed in the same session — not deferred or excused as "pre-existing on the branch." Pre-existing status is irrelevant; broken is broken.

**Why:** A gate or test that's red blocks merges and erodes the team's ability to trust CI. Saying "the failure is pre-existing, not from my change" has shipped broken main branches and let regressions accumulate. Every red signal is on the table when a developer touches the area, regardless of who first introduced it. This applies to PHPCS/PHPMD/PHPStan/Psalm/lint, PHPUnit, Newman/E2E, runtime errors observed in dev, and any other failure surfaced by the work. Reported in the openregister PR #1419 context where Newman was failing — distinguishing "ours" vs "theirs" was floated as a way to skip the fix; user explicitly rejected that framing.

**How to apply:**
- When a check or test reports a failure, treat it as an in-scope task even if `git blame` points elsewhere. Investigate root cause, fix the underlying issue, commit alongside the work that exposed it.
- Don't write summaries that say "X passes" when X actually fails — describe the actual state. If a gate is red because of pre-existing breakage, say "gate is red on N pre-existing failures; fixing now" rather than "all gates pass except some pre-existing ones."
- "Pre-existing baseline" / "inherited from dev" / "not a regression from my PR" are NOT valid excuses to stop. They describe ownership of blame, not whether the failure should be fixed. Fix them.
- The only acceptable deferral is when the user explicitly authorizes leaving a specific failure for a follow-up PR — and even then, file a tracking spec/issue so it isn't forgotten.
- Same rule for runtime bugs surfaced during dev/QA: fix them, don't note them.

**Reinforced 2026-05-20:** During a 6-PR CI sweep (openbuilt#121/#122, procest#491/#496, deskdesk#15/#18) I fixed only the "new" regressions and waved away the remaining `Security (composer)`, `Security (npm)`, `License (npm)`, and `Vue Quality (eslint/stylelint)` failures as "pre-existing baseline." User pushed back hard: the rule is the rule, fix every failure encountered. Same task, no exceptions.
