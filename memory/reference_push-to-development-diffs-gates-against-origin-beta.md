---
name: push-to-development-diffs-gates-against-origin-beta
description: "A diff-scoped gate judged against origin/beta evaluates the whole dev→beta delta, not your change — but WHICH event does that has changed, so correlate the run's event before believing either."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-20T20:03:17.704Z
  hub: hub_gates-scope-and-baselines
  visibility: public
---

# A DIFF-SCOPED GATE AGAINST `origin/beta` JUDGES THE WHOLE dev→beta DELTA

## ⚠️ UPDATED 2026-08-20 — THE MECHANISM MOVED, THE LESSON DID NOT

**As recorded (launchpad PR #140):** `Hydra Gates` passed on the PR and FAILED on
the `development` push of identical code, because the push set
`HYDRA_GATE_BASE_REF=origin/beta` and `beta` was 332 commits behind. gate-16
spec-coverage went 0 findings on the PR → **15** on the push.

**As of now, `quality.yml@main` no longer does that on push.** Read from the
workflow itself:

```yaml
elif [ "${EVENT}" = "push" ]; then
  # A push HAS a previous tip. We deliberately set NOTHING and let the
  # package's own precedence chain resolve origin/HEAD -> origin/development
  # -> ... then re-scope to github.event.before.
  BASE=""
```

`origin/beta` now appears as the base on a **`pull_request` run whose target
branch is `beta`** — i.e. the *Sync to Beta* promotion PR
([[sync-to-beta-opens-a-pr-it-does-not-merge]]):

```
REASON: this is a pull_request, so the PR's target branch is the base
Diff base: origin/beta
[hydra-gates] Delta base: origin/beta = 8d99b23
[gate-16] spec-coverage: FAIL — 84 changed method(s) missing @spec
```

## How this cost me an hour, twice over

Checking fleet health I selected each repo's latest `Code Quality` run by
`head_sha` **without filtering `event`**, took `sort_by(.run_number)|last`, and
got the *Sync-to-Beta PR* run rather than the development push run. Result:
**"8 of 18 red"**. Filtering `event=="push"` gave the true figure — **13 green,
4 red**, and the four were an unrelated CDN outage.

Then, explaining the 84 findings, I reached for *this memory file* and asserted
the push/beta mechanism that had already been fixed. The workflow said
otherwise.

🔑 **A head SHA carries runs from MULTIPLE events. Correlate `event` FIRST —
`push` and `pull_request` on the same commit answer different questions and can
legitimately disagree.**

🔑 **When a memory explains a symptom, confirm the mechanism still exists before
asserting it.** This file was right when written and wrong when reused; the
authority is the workflow, not the note. See [[a-gate-that-supplies-the-condition-it-tests]]
for the same "read the checker" discipline.

## What remains true regardless of which event carries it

- `development` runs **200–800 commits ahead of `beta`** across the fleet
  (hermiq 809, shillinq 804, pipelinq 570, decidesk 440, scholiq 420).
- Any diff-scoped gate judged against `beta` therefore evaluates that entire
  delta. gate-16 reporting "84 changed methods" is a statement about the
  **promotion**, not about the last commit.
- **A diff-scoped gate reaches LEGACY code the moment you edit its file** — of
  the original 15, five were untouched legacy methods pulled in by proximity.
- To reproduce a promotion verdict before opening the promotion:
  ```
  HYDRA_GATE_BASE_REF=origin/beta python3 <gates>/lib/check_spec_coverage.py --mode gate .
  ```
