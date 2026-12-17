# Local Checks: CI Detection, Tool Verification, Execution, and Reporting Protocol

This reference covers Steps 4a–4f of the create-pr skill: reading CI workflows, determining the check working directory, categorising steps, running installs, verifying tools, running checks, and deciding whether to proceed.

---

### Platform-specific CI file locations

| `{PLATFORM}` | Primary CI path | Also probe (Actions-compatible runners) |
|---|---|---|
| `github` | `.github/workflows/*.{yml,yaml}` | — |
| `gitlab` | `.gitlab-ci.yml` (+ `include:` chain) | `.github/workflows/*.{yml,yaml}` (legacy/dormant — ask before running) |
| `gitea` (Codeberg / Gitea / Forgejo) | `.gitea/workflows/*.{yml,yaml}` **and** `.github/workflows/*.{yml,yaml}` — Gitea/Forgejo Actions run both | `.woodpecker.yml` (Woodpecker CI) |

**Always probe `.github/workflows/` regardless of `{PLATFORM}`.** A GitHub Actions workflow can contain useful platform-neutral checks (unit tests, linters, type checks) that run fine locally even when the host's CI system isn't GitHub Actions:

- **`{PLATFORM} == github`** → proceed with the §4a–§4f flow below directly.
- **`{PLATFORM} == gitea`** → Gitea/Forgejo Actions runs `.github/workflows/` natively. Treat the directory as primary; run §4a–§4f.
- **`{PLATFORM} == gitlab`** AND `.github/workflows/` is present → ask using AskUserQuestion:

  > **"Found `.github/workflows/` on a GitLab repo. The platform doesn't run these natively, but individual steps (lint, unit tests, type checks) may still be useful locally. Parse them?"**
  >
  > | Option | Description |
  > |---|---|
  > | **Yes — parse + run platform-neutral steps** | Walk the workflow, run the steps that don't depend on GitHub-only features. Steps using `gh api`, `actions/upload-artifact`, `${{ secrets.* }}`, `gh-pages`, GitHub Apps, or `${{ github.* }}` context are skipped automatically per §4c. |
  > | **Skip — use `.gitlab-ci.yml` only** | Standard path: parse the GitLab CI file only. |
  > | **Skip both** | No local checks. |

The skippability table in §4c already excludes upload/deploy/secrets steps — so when running `.github/workflows/` on a non-github host, those drop out cleanly, and what remains (typically `composer install` + `composer phpcs` + `phpunit` + `eslint` + `npm audit`) runs identically.

If none of the candidate files exist:
> "No CI workflows found. Skipping local checks."
Then proceed to Step 5.

The rest of this reference walks through the GitHub-Actions case in detail. For GitLab, follow the same execution-plan pattern (read jobs → categorise as install / check / docker / skip → run in order) but parse against `.gitlab-ci.yml`'s actual YAML shape (top-level keys are job names with `script:` arrays).

---

### Step 4a: Read CI Workflows — the Source of Truth

**The workflow files define exactly what to run locally. Do not hardcode assumptions.**

Find all workflow files triggered on `push` or `pull_request`:
```bash
find {REPO_ROOT}/.github/workflows -name "*.yml" -o -name "*.yaml" 2>/dev/null | sort
```

If no `.github/workflows` directory exists, fall back to the platform-specific CI path from the table above. If still no CI files:
> "No CI workflows found — skipping local checks."
Then proceed to Step 5.

Read each workflow file. For each job in a triggered workflow:

**If the job runs steps directly** — read and record every `run:` step in order.

**If the job delegates to a reusable workflow** (`uses: org/repo/.github/workflows/file.yml@ref`) — fetch and read that workflow too:
```bash
# Parse org, repo, path, ref from the 'uses:' value
# e.g. uses: ConductionNL/.github/.github/workflows/quality.yml@main
gh api "repos/{org}/{repo}/contents/{path}?ref={ref}" --jq '.content' | base64 -d
```
Then read the reusable workflow's jobs and their `run:` steps, also noting any `inputs:` the calling workflow passes (e.g. `enable-eslint: true`) — these control which jobs/steps actually execute.

Build a complete ordered list of every `run:` step the CI executes for this repo's push/PR trigger.

### Step 4b: Determine Check Working Directory

For the Nextcloud workspace, checks run inside the app subdirectory. Detect from the changed files:
```bash
git -C {REPO_ROOT} diff --name-only origin/{TARGET_BRANCH}...HEAD
```

Look for which app directory has the most changed files. If ambiguous, ask:

**"Which app directory should we run checks in?"** — list the changed app directories.

Store as `{CHECK_DIR}`.

### Step 4c: Categorise Steps and Build Execution Plan

Read [ci-step-categorisation-guide.md](ci-step-categorisation-guide.md) for the full categorisation rules (Install / Check / Docker check / Skip), mixed-job handling, "requires Nextcloud" detection signals, Docker check adaptations (PHPUnit, Newman), lock file gate, and execution plan display format. Apply the full procedure now.

### Step 4d: Run Install Steps

Run each install step **exactly as it appears in the CI workflow**, in CI order. If any install step fails, stop immediately and show the full error — do not proceed to checks.

### Step 4d-verify: Verify Check Tools Are Available

Read [check-tool-verification.md](check-tool-verification.md) for the full verification procedure: tool checklist by command pattern, local vs Docker probe commands, missing-tool report format, and the three-option resolution prompt. Apply the full procedure now.

### Step 4e: Run Check Steps

Before each check step, compare it with `{RECORDED}` from Step 4 (the `recorded:<check>@<state_id>` lines). The check names in the record are the wrapper's: `hydra-gates`, `check:strict`, `phpunit`, `eslint`, `stylelint`, `npm-audit`, `php-lint`, `diff-check`. A CI step that runs one of those (`composer check:strict`, `vendor/bin/phpunit`, `npm run lint`, the gate runner) and has a recorded line for the current tree is **reported as recorded and not run**; the state id in the line is the proof it is the same tree.

Run every other check step **exactly as it appears in the CI workflow**, in CI order, one by one, showing output as each completes. Record each run so the next reader can cite it:

```bash
verification_record_write {REPO_ROOT} create-pr <check-name> <exit code> <path to the captured output>
```

Read the exit code, not the summary line: eslint has printed `0 errors` and exited 2, phpunit has printed `OK` and exited 1.

For steps flagged as optional (e.g. slow test suites with `phpunit`/`pytest`), ask first:
**"Run `{command}` too? (this may be slow)"**

### Step 4f: Report & Decide

Display a results table with one row per check step:

```
CI check results (tree {state_id}):
  [{job name}] {command}   ✅ PASS (exit 0) / ❌ FAIL (exit {n}) / 📋 RECORDED recorded:{check}@{state_id} by {stage} at {ts}
  [{job name}] {command}   ...
```

Every row is one of those three states. A recorded row is a run that happened on this tree; a skipped row (tool missing, user declined) is listed as "not run" with its reason and is not a pass.

- If **all checks pass** → proceed to Step 5 with a success note.
- If **any check fails** → show the full output and ask using AskUserQuestion:

  **"Some checks failed. How do you want to proceed?"**
  - **Fix issues first, then re-run** — stop here; let the user fix and re-invoke the skill
  - **Create PR anyway** — proceed to Step 5 with a warning note in the PR body listing which checks failed
