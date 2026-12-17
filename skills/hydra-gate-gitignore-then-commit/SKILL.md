---
name: hydra-gate-gitignore-then-commit
description: Detect the "added a path to .gitignore in the same PR that ships tracked files at exactly that path" oversight. The ignore rule only prevents future re-adds; existing tracked files persist until `git rm --cached {path}`. Observed on opencatalogi#539 where 116 `.phpunit.cache/` files shipped to main alongside a new `.phpunit.cache/` ignore rule. Diff-scope gate — only fires under `--scope-to-diff`.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, gitignore, hygiene]
---

## Purpose

A common oversight in PRs that touch `.gitignore`: an author adds an ignore rule for a path they've also committed tracked files at. The ignore rule only prevents future re-adds — it does NOT remove the files from the index. Result: the tracked files persist on the branch, and merging them ships unwanted artifacts (build outputs, cache files, IDE configs) to `main`.

The fix is always `git rm --cached <path> && git commit --amend` (or a follow-up commit), but it has to happen explicitly. The gate catches the oversight at PR-review time so it can be fixed before merge.

## Check

```bash
# Newly-added .gitignore lines in this PR (exclude blanks + comments)
NEW_IGNORES=$(git diff "${BASE_REF}...HEAD" -- .gitignore | grep -E '^\+[^+]' | sed 's/^+//' | grep -vE '^\s*(#|$)')
# For each new ignore, check if any tracked file lives at that path prefix
while read pat; do
    [ -z "$pat" ] && continue
    PREFIX=$(echo "$pat" | sed -E 's|^/||; s|/$||; s|^!||')
    # Skip wildcard-only entries (*.log, etc.) — they match too broadly
    case "$PREFIX" in \**|*\*\**) continue ;; esac
    git ls-files | grep -E "^${PREFIX}(/|$)" | head -5
done <<< "$NEW_IGNORES"
```

Hits land in `/tmp/hydra-gate-gitignore-then-commit.log` as `ignore_pattern=<pat> tracked_file=<path>` lines (up to 5 per pattern).

## Fix action

For each hit:

1. **Remove tracked files from the index** (without deleting the working-tree copy):
   ```bash
   git rm --cached -r <path>
   ```
2. **Commit the removal** with a clear message: `chore: stop tracking <path> now that it's gitignored`
3. **Verify** by re-running this gate — log should be empty.

If the files SHOULD be tracked (the ignore rule was a mistake), remove the ignore rule instead.

## Known pitfalls

- The check only fires under `--scope-to-diff` because it's intrinsically diff-relative. Running the gate without `--scope-to-diff` would re-scan the whole `.gitignore` file every time — too much noise.
- Wildcard-only patterns (`*.log`, `node_modules/**`) are deliberately skipped — `git ls-files | grep '^*'` doesn't work and the patterns match too broadly to be a useful signal.
- The cap at 5 hits per pattern keeps the log readable when an author commits e.g. 100+ cache files alongside the ignore rule (opencatalogi#539 had 116).

## Rationale

Pure mechanical detection of a regression class that's invisible to phpcs / phpstan / phpunit (none of them care about file tracking). Catches the same shape every time the user adds `.<cache>/` or `build/` or similar to `.gitignore` in the same PR as content at that path.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds an oversight; per-finding detail is in `/tmp/hydra-gate-gitignore-then-commit.log`. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.

Evals live in [evals/evals.json](evals/evals.json) — 3 scenarios (positive oversight / negative clean / wildcard-skip edge case) exercised by `/home/wilco/hydra/.claude/skills/hydra-gates/eval_runner.py`. Re-run via:

```bash
python3 .claude/skills/hydra-gates/eval_runner.py .claude/skills/hydra-gate-gitignore-then-commit/evals/evals.json
```
