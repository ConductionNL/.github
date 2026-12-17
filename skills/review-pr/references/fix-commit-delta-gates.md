# Fix-commit Delta Gates (Step 17)

Optional step for re-reviews. Runs the mechanical gates against the fix commits since the last review, and diffs the result against the gate report at the prior review's HEAD. Any NEW gate failure that appears only in the after-state is flagged as a **fix-commit regression** — the fix introduced a new issue that wasn't there before.

## Why

Reference case (2026-07-03): opencatalogi PR #79 round-3. The fix commit resolved 6 review threads (F1/F2/F6/F8/F10/F12) but silently introduced two NEW gate failures — gate-12 (nc-input-labels regex tripped by `:reduce="(o) => o"`) and gate-16 (spec-coverage on 19 newly-changed Vue methods without `@spec` tags). Both surfaced only in the next review round. The fix commit made the PR *worse* in one dimension while making it *better* in another; no one caught it at push time.

This step provides a mechanical delta signal on the fix commit itself, so the reviewer flags the regression before the author gets a full round of concern-list.

## When to run

- Runs only on re-reviews (`{PR_MAP}[PR_NUMBER].isRereview === true`).
- Runs only when the fix window is well-defined: prior HEAD SHA cached, new HEAD SHA differs, and the mechanical-gates infra is available for the app.
- Skips when the fix window is huge (>50 files changed) — too much noise; use judgment.

## Recipe

```bash
# 1. Snapshot the pre-fix gate report at the last-reviewed SHA.
git checkout {LAST_REVIEWED_SHA}
bash /home/wilco/hydra/scripts/run-hydra-gates.sh --scope-to-diff --base origin/{BASE_REF} . \
    > /tmp/pr-{PR_NUMBER}-gates-before.log 2>&1
BEFORE_EXIT=$?
git checkout {HEAD_SHA}

# 2. Run gates at the current HEAD.
bash /home/wilco/hydra/scripts/run-hydra-gates.sh --scope-to-diff --base origin/{BASE_REF} . \
    > /tmp/pr-{PR_NUMBER}-gates-after.log 2>&1
AFTER_EXIT=$?

# 3. Extract FAIL lines from each, diff.
grep -E '\[gate-[0-9]+\].*: FAIL' /tmp/pr-{PR_NUMBER}-gates-before.log | sort -u > /tmp/pr-{PR_NUMBER}-fails-before.txt
grep -E '\[gate-[0-9]+\].*: FAIL' /tmp/pr-{PR_NUMBER}-gates-after.log  | sort -u > /tmp/pr-{PR_NUMBER}-fails-after.txt
comm -13 /tmp/pr-{PR_NUMBER}-fails-before.txt /tmp/pr-{PR_NUMBER}-fails-after.txt \
    > /tmp/pr-{PR_NUMBER}-fix-regressions.txt

# 4. Any new FAIL is a fix-commit regression.
```

If `/tmp/pr-{PR_NUMBER}-fix-regressions.txt` is non-empty, treat each new FAIL as a `blocker` finding sourced by `source: "fix-commit-regression"`. The finding body should link to:

- The specific fix commit(s) introducing the regression (compare `LAST_REVIEWED_SHA...HEAD_SHA` and locate the offending file's diff).
- The gate's SKILL.md for the fix guidance.

## Storage

Store on `{PR_MAP}[PR_NUMBER]`:

- `preFixGates` — parsed FAIL list from the before-log.
- `postFixGates` — parsed FAIL list from the after-log.
- `fixCommitRegressions` — set difference (post minus pre).

## Integration with Step 21

Step 21's Re-review header gets an extra line when regressions are non-empty:

```
### Re-review: #N — title  [N new commits since prior review]
⚠️ Fix-commit regressions: gate-12 (nc-input-labels) + gate-16 (spec-coverage)
```

The regression findings appear in the top block of the finding list, above concerns from the code review itself, because they're the most actionable signal (a specific gate went red because of the fix commit).

## Non-goals

- Doesn't catch semantic regressions that gates can't see (e.g. a fix commit that resolves one blocker by introducing a subtle logic bug). That's still the reviewer's job.
- Doesn't grade regressions by severity — a new gate-1 (SPDX headers) failure and a new gate-8 (unsafe-auth-resolver) failure are both listed, and the reviewer decides which to escalate.

## Author-side prevention

The equivalent for the *author* (running locally before push) is:

- Al Gorithm's Rule 0c (fix mode — pipeline-driven) — see `hydra/agents/al-gorithm/behavior.md`.
- The [workflow.md § Post-fix-commit gate verification](https://codeberg.org/Conduction/.github/src/branch/main/docs/claude/workflow.md) recipe for human contributors.

The Step 17 gate delta is the reviewer's backstop when the author skipped the pre-push check.
