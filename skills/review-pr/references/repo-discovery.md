# Repo Discovery + Clone Protocol

Shared protocol for locating a local clone of `{OWNER}/{REPO}` so the analysis
subagent (Step 15 → Step 19) and the local-testing step (Step 22) can use Read /
Grep / Glob directly on the codebase instead of hitting `gh api .../contents`
file-by-file.

**Always-ask policy**: even when a local clone is found, ASK the user before
using it — a found clone may be on a different branch, have uncommitted work,
or simply not be the copy the user wants to risk switching branches on. The
caller should never silently switch branches on a user-owned clone.

---

## 1. Discovery — find candidate clones

For the given `{OWNER}/{REPO}`, try the following lookup order:

1. **Current working directory** — if `git remote get-url origin` (case-insensitive
   match on the URL path) resolves to `{OWNER}/{REPO}`, add the CWD to the
   candidate list.
2. **Common workspace roots** — search depth ≤3 under each of these for a `.git`
   dir whose `origin` remote matches `{OWNER}/{REPO}`:
   - `~/`
   - `~/nextcloud-docker-dev/workspace/server/apps-extra/`
   - `~/nextcloud-docker-dev/workspace/server/`
   - `~/wordpress-docker/`
   - Any path in `$HYDRA_LOCAL_REPO_DIRS` (colon-separated, optional override)
3. **Existing `/tmp/review-clones/` entry** — if `/tmp/review-clones/{REPO}-pr{PR_NUMBER}`
   exists and is a git clone of `{OWNER}/{REPO}`, add it as a candidate.
   (This catches the case where the user re-runs `/review-pr` on the same PR
   without cleaning up the previous /tmp clone.)

Store the result as `{CANDIDATES}`: a list of `{path, currentBranch, dirty}` —
where `dirty = (git status --porcelain | non-empty)`. An empty list means no
local clone exists yet.

---

## 2. Always-ask presentation

Use AskUserQuestion to let the user decide what to do, regardless of how many
candidates were found. The option set varies with `{CANDIDATES}`:

### 2a. One candidate found

> **"Found a local clone of `{OWNER}/{REPO}` at `{candidates[0].path}` (branch
> `{currentBranch}`{, dirty? " — has uncommitted changes" : ""}). What should
> I do for this review?"**
>
> | Option | What it does |
> |---|---|
> | **Use this clone** *(recommended if clean)* | Switch to the PR head (warning below). Restore on cleanup. |
> | **Clone fresh to `/tmp/review-clones/{REPO}-pr{PR_NUMBER}`** | Leave the local clone untouched; clone a fresh isolated copy. |
> | **I have another clone at: `___`** | User provides a different path; treat as a single-candidate path. |
> | **Skip — work from `gh api` / diff only** | No clone; analysis subagent has no codebase access. |

Always include the **branch-switching warning** in the question body when the
"Use this clone" option is offered:

> ⚠️ "Use this clone" will run `git fetch origin pull/{PR_NUMBER}/head:pr-{PR_NUMBER}`
> and `git checkout pr-{PR_NUMBER}` in `{path}` — switching off `{currentBranch}`.
> If you have uncommitted work, stash it first, or pick "Clone fresh" instead.

If the candidate is dirty (`git status --porcelain` non-empty), reorder the
options so **Clone fresh** is recommended and "Use this clone" is described as
"requires stash/commit first."

### 2b. Multiple candidates found

> **"Found N local clones of `{OWNER}/{REPO}`. Which should I use?"**
>
> List each candidate with `(branch, dirty)` annotations, plus:
> - **Clone fresh to `/tmp/review-clones/{REPO}-pr{PR_NUMBER}`**
> - **Skip — work from `gh api` / diff only**

Branch-switching warning applies the same way once a user-owned clone is chosen.

### 2c. No candidates found

> **"No local clone of `{OWNER}/{REPO}` found. What should I do?"**
>
> | Option | What it does |
> |---|---|
> | **Clone to `/tmp/review-clones/{REPO}-pr{PR_NUMBER}`** *(recommended)* | Fresh, ephemeral, isolated. Cleanup prompted at end. |
> | **I have it at: `___`** | User provides a path that the discovery missed. Validate it's a clone of the right repo before continuing. |
> | **Clone to: `___`** | User provides an alternative persistent path. No cleanup prompt for non-/tmp paths. |
> | **Skip — work from `gh api` / diff only** | No clone; analysis subagent has no codebase access. |

If the user provides a user-supplied path, validate it:
- Path exists and is a directory.
- It's a git repo: `git -C <path> rev-parse --git-dir` exits 0.
- `git -C <path> remote get-url origin` matches `{OWNER}/{REPO}`.

On validation failure, surface the specific reason and re-ask.

---

## 3. Clone + checkout the PR head

For "Clone to …" outcomes:

```bash
mkdir -p /tmp/review-clones    # default; or use the user-supplied dir
gh repo clone {OWNER}/{REPO} {CLONE_PATH}
cd {CLONE_PATH}
git fetch origin pull/{PR_NUMBER}/head:pr-{PR_NUMBER}
git checkout pr-{PR_NUMBER}
```

For "Use this clone" outcomes (existing local clone):

```bash
git -C {LOCAL_REPO_PATH} status --porcelain   # MUST be empty; if not, see §2a
git -C {LOCAL_REPO_PATH} rev-parse --abbrev-ref HEAD > /tmp/pr-{PR_NUMBER}-original-branch
git -C {LOCAL_REPO_PATH} fetch origin pull/{PR_NUMBER}/head:pr-{PR_NUMBER}
git -C {LOCAL_REPO_PATH} checkout pr-{PR_NUMBER}
```

The saved `original-branch` is restored at cleanup time (§5).

---

## 4. State to store

After the user's choice resolves, store on `{PR_MAP}[PR_NUMBER]`:

| Key | Type | Value |
|---|---|---|
| `localRepoPath` | string \| null | Resolved clone path, or null if user picked "Skip" |
| `isTmpClone` | bool | True if `localRepoPath` starts with `/tmp/review-clones/` |
| `isUserOwnedClone` | bool | True if `localRepoPath` is a pre-existing user clone (the "Use this clone" branch) |
| `originalBranch` | string \| null | The branch the user-owned clone was on before checkout (null for fresh /tmp clones) |

The downstream consumers:
- **Step 16** (mechanical gates): runs only when `localRepoPath` is non-null.
- **Step 19** (analysis subagent): `localRepoPath` goes into the brief so the
  subagent can Read/Grep/Glob the codebase.
- **Step 22** (local testing): skips its own clone prompt and uses `localRepoPath`
  directly; only asks the testing-specific questions (`/test-*` skill picks).

---

## 5. Cleanup (post-Step-25)

After the verdict is submitted (Step 25), branch on the stored state:

**`isUserOwnedClone == true`**: ask whether to restore the original branch.

> "Used your local clone at `{localRepoPath}` for review. Restore branch to
> `{originalBranch}`?" — **Yes** (default) / **No, leave on `pr-{PR_NUMBER}`**

On Yes: `git -C {localRepoPath} checkout {originalBranch}`. On No: leave it.
Either way, the `pr-{PR_NUMBER}` branch stays in the local clone — it's a
disposable tracking branch and easy to delete manually.

**`isTmpClone == true`**: **do NOT run any removal command.** Both `Bash(rm -rf:*)`
and `Bash(rm -Rf:*)` are in the global deny-list at `~/.claude/settings.json`, and
the auto-classifier separately blocks `find … -delete` on destructive paths even
after the user has confirmed via AskUserQuestion (see [learnings-index.md](learnings-index.md)
2026-05-28 — sapp #5 and #8 both denied the destructive call after explicit
"Yes, remove it" answers). Re-attempting the call just produces another denial
and wastes a turn.

Instead, print a copy-paste block in plain chat — no tool call:

```
The clone at /tmp/review-clones/{REPO}-pr{PR_NUMBER} is no longer needed.
I can't remove it myself (Bash(rm -rf:*) is denied at the harness level).
To clean up, run:

    rm -rf /tmp/review-clones/{REPO}-pr{PR_NUMBER}
```

For batch mode, collapse the paths into a single command:

```
    rm -rf /tmp/review-clones/{REPO}-pr{N1} /tmp/review-clones/{REPO}-pr{N2} …
```

Do NOT wrap the instruction in `AskUserQuestion` — there is no model-side action
to confirm; it's pure instruction for the user to copy. Skip the prompt entirely
if the user picked "Skip — work from `gh api` only" earlier (nothing was cloned).

**`localRepoPath == null`** (user picked "Skip"): no cleanup.

In batch mode, ask once per unique `localRepoPath` (not once per PR).

---

## Guardrails

- **NEVER switch branches on a user-owned clone without explicit confirmation** —
  the always-ask flow exists exactly for this reason.
- **NEVER attempt destructive cleanup yourself.** `Bash(rm -rf:*)` /
  `Bash(rm -Rf:*)` are in the global deny-list at `~/.claude/settings.json`
  (which is itself `Edit`/`Write`-denied, so the project can't override it),
  and the auto-classifier blocks `find … -delete` on destructive paths even
  after the user confirms via AskUserQuestion. The skill's cleanup step prints
  a copy-paste `rm -rf /tmp/review-clones/…` block for the user to run; it
  never executes the command. If the user explicitly chats `run it anyway` /
  `just do it` after seeing the instruction, the command is still denied —
  do not retry; re-print the instruction and move on.
- **Validate user-supplied paths** before treating them as the repo path —
  a typo into the "I have it at" field should never silently target a wrong
  directory.
- **Always store `originalBranch` before checkout** — the cleanup step is the
  only undo path for the user's local workspace.
- **Skip is always a first-class option** — small PRs and config-only PRs may
  not benefit enough to justify a clone; the user gets to decide.
