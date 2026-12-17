# Git Host Abstraction — review-pr

Every PR-review operation in this skill is mapped onto the supported git hosts. Resolve `{PLATFORM}`, `{HOST}`, `{PR_CLI}` once at the start of the skill (§1, per PR — batch mode may mix hosts) and key every downstream call off them.

**Platform preference (ConductionNL policy, 2026-08-22 — supersedes the 2026-05-29 Codeberg-first order):**

> 🔴 **ConductionNL does NOT use Codeberg.** The Codeberg migration was reversed
> (directive 2026-07-17, executed 2026-07-23). Code, PRs **and issues** all live on
> GitHub under `ConductionNL`. Verified 2026-08-22: zero codeberg remotes fleet-wide.

1. **GitHub** — primary/recommended for all ConductionNL work. Use `gh`.
2. **GitLab** — non-Conduction client work. Use `glab`.
3. **Gitea / Forgejo (incl. codeberg.org)** — only for a non-Conduction repo that genuinely lives on a Forgejo host. Never the default.

| Platform key | Host pattern | Default CLI | Review verdict model |
|---|---|---|---|
| **codeberg** *(non-Conduction only)* | `codeberg.org`, or any host where `GET /api/v1/version` returns 200 | `tea` | APPROVED / REQUEST_CHANGES / COMMENT — mirrors GitHub at the REST layer. **Caveat:** `tea pulls review` cannot post inline file:line comments (top-level verdict only). REST `POST /repos/{o}/{r}/pulls/{n}/reviews` accepts the full payload incl. `comments[]`. Hydra scripts: use the REST reviews endpoint (`POST /repos/{o}/{r}/pulls/{n}/reviews`) from `scripts/lib/forgejo-rest.sh` |
| **github** *(primary)* | `github.com` (or GHE) | `gh` | APPROVE / REQUEST_CHANGES / COMMENT (event field) — reference implementation |
| **gitlab** | `gitlab.com`, or any host where `GET /api/v4/version` returns 200 | `glab` | approve / unapprove + threaded comments — **no REQUEST_CHANGES verdict.** We map it as "un-approve + body note naming the blockers" (§3.7) |

**Critical for review-pr**: the Gitea family's API mirrors GitHub almost 1:1 — review payload shape is the same (`event`, `body`, `commit_id`, `comments:[{path, body, new_position, old_position}]`). Only the inline-comment positioning field name differs (`new_position`/`old_position` instead of GitHub's `line`/`side`). **`tea` itself cannot post inline comments — always fall back to REST.**

**Codeberg setup recap:** SSH key for git ops + `tea login add --name codeberg --url https://codeberg.org --token <PAT>` (scopes `read/write:repository`, `read/write:issue`).

---

## 1. Detect Platform From Remote URL

```bash
detect_platform() {
  local url="$1"
  local host=$(echo "$url" | sed -E 's|^(https?://|git@)||; s|[:/].*$||')
  case "$host" in
    codeberg.org) echo "codeberg" ;;
    github.com)   echo "github" ;;
    gitlab.com)   echo "gitlab" ;;
    *)
      # Self-hosted — probe in PREFERENCE order (github, then gitlab, then forgejo)
      if curl -sf -o /dev/null --max-time 5 "https://${host}/api/v1/version"; then
        echo "codeberg"
      elif curl -sf -o /dev/null --max-time 5 "https://${host}/api/v4/version"; then
        echo "gitlab"
      else echo "unknown"; fi ;;
  esac
}
HOST=$(echo "$REMOTE_URL" | sed -E 's|^(https?://|git@)||; s|[:/].*$||')
PLATFORM=$(detect_platform "$REMOTE_URL")
```

If `PLATFORM=unknown`, ask the user via AskUserQuestion which family applies, listing **GitHub / GitHub Enterprise** first (Recommended), then GitLab self-hosted, then Gitea / Forgejo, then Stop.

In batch mode each PR may live on a different host. Detect per PR — the user may legitimately review one PR on github.com and another on codeberg.org in the same run.

For GitLab, capture the URL-encoded project path for REST:
```bash
PROJECT_PATH=$(echo "$REMOTE_URL" | sed -E 's|^.*[/:]([^/]+/[^/]+(/[^/]+)*?)(\.git)?$|\1|')
PROJECT_ID=$(printf '%s' "$PROJECT_PATH" | jq -sRr @uri)
```

---

## 2. CLI Choice + Authentication

| `{PLATFORM}` | `{PR_CLI}` | Auth check |
|---|---|---|
| `codeberg` *(non-Conduction only)* | `tea` | `tea login list \| grep {HOST}` |
| `github` | `gh` | `gh auth status --hostname {HOST}` |
| `gitlab` | `glab` | `glab auth status --hostname {HOST}` |

If the CLI is missing or unauthenticated, fall back to REST with token from the env/credentials store:

| Platform | Token source | Header |
|---|---|---|
| codeberg | `$FORGE_TOKEN_CODEBERG` / `$GITEA_TOKEN` / `tea logins show <name> --token` | `Authorization: token $TOKEN` |
| github   | `$FORGE_TOKEN_GITHUB` / `$GITHUB_TOKEN` / `gh auth token` | `Authorization: token $TOKEN` |
| gitlab   | `$FORGE_TOKEN_GITLAB` / `$GITLAB_TOKEN` / `glab auth status -t` | `PRIVATE-TOKEN: $TOKEN` |

Hydra-internal scripts can read `$GIT_TOKEN` and call `scripts/lib/forgejo-rest.sh` helpers directly for the Codeberg path.

**Rate limit warning** — Codeberg HAProxy-enforces ~2000 req / 300s shared across all auth states. Batch-review of more than ~30 PRs needs 429-backoff. GitHub authenticated is 5000 req/hour. GitLab is 2000 req/min for authenticated requests on gitlab.com.

---

## 3. Operation Mapping

API base prefix per platform:
- github: `repos/{OWNER}/{REPO}/...`
- gitlab: `projects/{PROJECT_ID}/...`
- codeberg:  `repos/{OWNER}/{REPO}/...`

GitLab MR identifier is `iid` (project-scoped, what users see in URLs); use it
in place of `{PR_NUMBER}` for all GitLab paths.

### 3.1 — Fetch PR/MR metadata + state (Step 4)

| Platform | Command |
|---|---|
| github *(primary)* | `gh pr view {PR_NUMBER} --repo {OWNER}/{REPO} --json title,body,state,author,additions,deletions,changedFiles,baseRefName,headRefName,url,mergeable,reviewDecision` |
| gitlab | `glab api projects/{PROJECT_ID}/merge_requests/{PR_NUMBER}` |
| codeberg  | `curl -sH "Authorization: token $TOKEN" "https://{HOST}/api/v1/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}"` |

Normalize state: `OPEN` (github) / `opened` (gitlab) / `open` (codeberg) →
treat all three as "open". Closed-without-merge maps to `CLOSED`. Merged maps
to `MERGED`.

### 3.2 — Fetch PR/MR file list (Step 4)

| Platform | Command |
|---|---|
| github *(primary)* | `gh api --paginate "repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/files" --jq '.[] \| "\(.status)\t+\(.additions)/-\(.deletions)\t\(.filename)"'` |
| gitlab | `glab api --paginate "projects/{PROJECT_ID}/merge_requests/{PR_NUMBER}/changes" --jq '.changes[] \| "\(.new_file)\t\(.new_path)"'` |
| codeberg  | `curl -sH "Authorization: token $TOKEN" "https://{HOST}/api/v1/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/files?limit=50&page=N"` |

**Project the fields you need — never `--jq '.[]'`.** The raw element carries 13
fields including three URLs and the whole `patch` blob, per file. A 122-file PR is
~2,000 lines of JSON where four columns would do, and the diff is fetched separately
in §3.3 anyway.

**Summarise generated paths instead of listing them.** Collapse anything matching
`l10n/`, `dist/`, `build/`, `vendor/`, `node_modules/`, `*.lock`, `*-lock.json`,
`*.min.*` into one line and keep the count:

```bash
gh api --paginate "repos/{O}/{R}/pulls/{N}/files" \
  --jq '.[] | "\(.status)\t+\(.additions)/-\(.deletions)\t\(.filename)"' \
  | awk -F'\t' '$3 ~ /(^|\/)(l10n|dist|build|vendor|node_modules)\/|\.lock$|-lock\.json$|\.min\./ \
      { gen++; next } { print } \
      END { if (gen) printf "…plus %d generated files (l10n/dist/lock) — not reviewed individually\n", gen }'
```

Those files are review-irrelevant by construction: generated, and covered by the
gate that owns their source. Observed on the 2026-09-14 batch — 76 of 122 files were
`l10n/*` with `+8/-0` each, and none produced a finding.

⚠️ **Do NOT use `gh pr view --json files`** — it silently truncates to the first ~7 files without any warning. Verified 2026-08-28 on ConductionNL/hydra#628 (9 real files, `--json files` returned 7). Always use the paginated files API from the start — it costs the same and is authoritative. GitLab and Codeberg endpoints also paginate for mega-PRs (>300 files); the `--paginate` flag or explicit `?page=N` loop handles it uniformly.

### 3.3 — Fetch PR/MR diff (Step 12)

| Platform | Command |
|---|---|
| github *(primary)* | `gh pr diff {PR_NUMBER} --repo {OWNER}/{REPO}` (or paginated files API for mega-PRs) |
| gitlab | `glab mr diff {PR_NUMBER} -R {OWNER}/{REPO}` — `GET projects/{PROJECT_ID}/merge_requests/{PR_NUMBER}/changes` returns JSON with per-file diff strings |
| codeberg  | `curl -sH "Authorization: token $TOKEN" "https://{HOST}/api/v1/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}.diff"` (raw unified diff; `.patch` also available) |

### 3.4 — Fetch HEAD SHA + commits (Step 4, Step 5, Step 13)

| Platform | HEAD SHA | Commit list |
|---|---|---|
| github *(primary)* | `gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER} --jq '.head.sha'` | `gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/commits` |
| gitlab | `glab api projects/{PROJECT_ID}/merge_requests/{PR_NUMBER} --jq '.sha'` | `glab api projects/{PROJECT_ID}/merge_requests/{PR_NUMBER}/commits` |
| codeberg  | `curl ... /pulls/{PR_NUMBER} --jq '.head.sha'` | `curl ... /pulls/{PR_NUMBER}/commits` |

### 3.5 — Fetch reviews, inline comments, PR-level comments (Step 4, Step 8)

| Op | github *(primary)* | gitlab | codeberg |
|---|---|---|---|
| Reviews | `repos/.../pulls/{N}/reviews` | `projects/.../merge_requests/{N}/approvals` + `/award_emoji` | `repos/.../pulls/{N}/reviews` (same shape as github) |
| Inline comments | `repos/.../pulls/{N}/comments` | `projects/.../merge_requests/{N}/discussions` (filter where `position` is non-null) | `repos/.../pulls/{N}/reviews/{review_id}/comments` (or per-review fetch) |
| PR-level comments | `repos/.../issues/{N}/comments` | `projects/.../merge_requests/{N}/notes` (filter where `position` is null) | `repos/.../issues/{N}/comments` |

GitLab's `discussions` endpoint returns BOTH inline + PR-level — split on
whether `position` is present.

**Filter bots and truncate bodies at the API, not after reading them.** CI bots
re-post the same Quality Report table on every push; five copies of it reach context
before anything is decided. For adjudicating "what did the humans say", the first
~300 characters of each body is enough — fetch the full body only for a thread you
are about to reply to.

```bash
# PR-level comments, humans only, heads of bodies
gh api --paginate "repos/{O}/{R}/issues/{N}/comments" \
  --jq '.[] | select(.user.type != "Bot")
           | "\(.user.login) \(.created_at[:10]): \(.body[0:300])"'
```

**Inline comments: prefer the GraphQL `reviewThreads` query over the REST dump.**
Step 24 needs `isResolved` and the thread author anyway, and one GraphQL call returns
thread id, path, line, `isResolved`, author and the first comment together — where
the REST `/pulls/{N}/comments` route returns every comment body on the PR with no
resolution state, and then still needs the GraphQL call. Query shape in
[post-inline-comments.md](post-inline-comments.md).

### 3.6 — Post inline review comment

The hardest operation; semantics differ materially.

⚠️ **`tea` CANNOT post inline review comments**, AND `tea pulls review` (top-level verdict) requires a TTY that Claude's Bash tool can't provide (`huh: could not open a new TTY` — see memory [[tea-no-tty]]). The REST endpoint below is the only path that works from Claude. Hydra scripts should call the REST reviews endpoint (`POST /repos/{o}/{r}/pulls/{n}/reviews`) from `scripts/lib/forgejo-rest.sh` which already bakes the right payload shape per platform.

**codeberg / gitea / forgejo (non-Conduction only)** — REST `POST /repos/{o}/{r}/pulls/{n}/reviews` accepts the full review + inline-comments payload in one call:
```bash
curl -sH "Authorization: token $TOKEN" -H "Content-Type: application/json" \
  -X POST "https://{HOST}/api/v1/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/reviews" \
  -d '{
    "commit_id":"{HEAD_SHA}",
    "event":"COMMENT",
    "body":"",
    "comments":[
      {"path":"file.php","new_position":42,"body":"..."}
    ]
  }'
```
Gitea uses `new_position` (added-line index) and `old_position` (removed-line index) where GitHub uses `line` + `side`. Map `line + side=RIGHT` → `new_position`, `line + side=LEFT` → `old_position`. Confirmed payload shape per `gitea/go-sdk/gitea/pull_review.go` (`CreatePullReviewOptions` + `CreatePullReviewComment`).

**github** — same payload, GitHub field names:
```bash
gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/reviews \
  --input - <<'JSON'
{
  "commit_id": "{HEAD_SHA}",
  "event": "COMMENT",
  "comments": [{"path":"file.php","line":42,"side":"RIGHT","body":"..."}]
}
JSON
```

**gitlab** — must fetch the SHA triplet first:
```bash
VERS=$(glab api projects/{PROJECT_ID}/merge_requests/{PR_NUMBER}/versions | jq '.[0]')
BASE_SHA=$(echo "$VERS" | jq -r '.base_commit_sha')
START_SHA=$(echo "$VERS" | jq -r '.start_commit_sha')
HEAD_SHA=$(echo "$VERS" | jq -r '.head_commit_sha')

glab api projects/{PROJECT_ID}/merge_requests/{PR_NUMBER}/discussions \
  -X POST -f body="..." \
  -f position[base_sha]="$BASE_SHA" \
  -f position[start_sha]="$START_SHA" \
  -f position[head_sha]="$HEAD_SHA" \
  -f position[position_type]=text \
  -f position[new_path]=file.php \
  -f position[new_line]=42
```

### 3.7 — Submit formal review verdict (Step 25)

| Platform | APPROVE | REQUEST_CHANGES | Notes |
|---|---|---|---|
| codeberg *(non-Conduction only)* | `POST /repos/.../pulls/{N}/reviews` `event=APPROVED` + body | `event=REQUEST_CHANGES` + body | Mirrors GitHub's API but uses `APPROVED` (past tense), not `APPROVE`. Hydra: the REST reviews endpoint (`POST /repos/{o}/{r}/pulls/{n}/reviews`) does the mapping. |
| github *(primary)* | `POST .../reviews` with `event=APPROVE` + body | `event=REQUEST_CHANGES` + body | existing flow |
| gitlab | `POST .../merge_requests/{N}/approve` | **no equivalent** — see below | non-symmetric |

**GitLab REQUEST_CHANGES mapping** — GitLab has no "block this MR" verdict.
The mapping the skill should use:

1. Call `POST .../merge_requests/{N}/unapprove` to remove any prior approval.
2. Post a PR-level note (`POST .../notes`) with the verdict body, prefixed
   `**REQUEST_CHANGES** — N blocker(s) require fixes`.
3. Leave the inline-comment discussions **unresolved** (the
   `required_review_thread_resolution` equivalent on GitLab is the project's
   `Settings → Merge requests → All threads must be resolved` toggle).

Detect-then-print: when verdict is REQUEST_CHANGES and `{PLATFORM} == gitlab`,
warn the user once in chat:

> "GitLab has no REQUEST_CHANGES verdict. Posting an un-approve + body
> comment instead. The author will see the threaded blockers; merge is only
> blocked if the project requires all threads to be resolved."

### 3.8 — Resolve / re-open review threads (Step 24)

| Platform | Resolve | Re-open / unresolve |
|---|---|---|
| codeberg *(non-Conduction only)* | **No v1 REST API setter** — `PullReviewComment.resolver` is read-only over the API. The web form `POST /<owner>/<repo>/issues/resolve_conversation` (with `action=Resolve&comment_id=<id>`) works programmatically via the user's **browser session cookies** (not the API token). See [codeberg-thread-resolve.md](codeberg-thread-resolve.md) for the end-to-end procedure + `~/.codeberg-cookies.age` persistence helper. | Same endpoint with `action=UnResolve` |
| github *(primary)* | GraphQL `resolveReviewThread(threadId)` | `unresolveReviewThread(threadId)` |
| gitlab | `PUT .../discussions/{discussion_id}?resolved=true` | `?resolved=false` |

On Codeberg / Gitea / Forgejo, **thread resolution is hygiene, not a merge gate.** APPROVE alone is sufficient for the platform's merge logic (`block_on_rejected_reviews: true` adds REQUEST_CHANGES as a vote-style gate, but neither is thread-scoped). The cookie-based resolve endpoint above closes the visual loose-end in the PR sidebar; if it can't be used (no `~/.codeberg-cookies.age` set up; user declines to paste cookies), surface this in the verdict body:

> "ℹ️ Codeberg does not enforce thread resolution as a merge gate. The N inline findings remain visible on the PR sidebar but do not block merge. To clear them, run `cb-cookies-load` and re-run, or click 'Gesprek oplossen' in the UI."

Setup procedure for the persistent-storage helper lives in the canonical Codeberg auth doc: <https://codeberg.org/Conduction/.github/src/branch/main/docs/claude/codeberg-auth-setup.md#step-11--optional-web-session-cookies-for-pr-thread-resolution>.

### 3.9 — Fetch check / CI status (Step 4)

| Platform | Command |
|---|---|
| github *(primary)* | `gh api repos/.../commits/{SHA}/check-runs` + dedupe by name — **project to failures + a count**, see below |
| gitlab | `glab api projects/.../pipelines?sha={SHA}` (latest pipeline) then `/pipelines/{ID}/jobs` |
| codeberg  | `curl ... /repos/{OWNER}/{REPO}/commits/{SHA}/statuses` (GitHub-like statuses API) |

**Print failures, count the rest.** A green suite is one number; enumerating 30
passing checks tells the reviewer nothing and is pulled into context in full.

```bash
gh api "repos/{O}/{R}/commits/{SHA}/check-runs" --jq '
  [.check_runs[]] as $all
  | ($all | map(select(.conclusion != "success" and .conclusion != "skipped"
                       and .conclusion != null))) as $bad
  | "\($all|length) checks, \($bad|length) failing",
    ($bad[] | "  ✗ \(.name) — \(.conclusion)")'
```

This also feeds `{failingChecks}` directly. Fetch a specific check's log only when a
failure needs diagnosing — and remember §3.9's other trap: the endpoint returns both
base-commit and head runs, so dedupe by name on latest `completed_at` first.

### 3.10 — Fetch branch protection / required checks (Step 4)

| Platform | Command |
|---|---|
| github *(primary)* | `gh api repos/.../branches/{BASE}/protection` + `gh api repos/.../rulesets` |
| gitlab | `glab api projects/{PROJECT_ID}/protected_branches/{BASE}` |
| codeberg  | `curl ... /repos/{OWNER}/{REPO}/branch_protections/{BASE}` |

### 3.11 — Reply to an existing inline comment (Step 23 re-review)

| Platform | Command |
|---|---|
| github *(primary)* | `POST repos/.../pulls/{N}/comments/{COMMENT_ID}/replies` |
| gitlab | `POST projects/.../merge_requests/{N}/discussions/{discussion_id}/notes` |
| codeberg  | `POST repos/.../issues/comments/{COMMENT_ID}` (Gitea threads inline replies as nested issue comments) |

### 3.12 — Clone for deep analysis (Step 15)

Cloning is platform-agnostic — `git clone` works on any host once SSH/HTTPS
auth is set up. Replace `gh repo clone` with:

| Platform | Command |
|---|---|
| github *(primary)* | `gh repo clone {OWNER}/{REPO} {DEST}` |
| gitlab | `glab repo clone {OWNER}/{REPO} {DEST}` (resolves group paths) |
| codeberg  | `git clone https://{HOST}/{OWNER}/{REPO}.git {DEST}` (or SSH form) |

Fetching the PR head ref:
- github: `git fetch origin pull/{N}/head:pr-{N}`
- gitlab: `git fetch origin merge-requests/{N}/head:mr-{N}` (uses GitLab's
  internal MR ref namespace; works on hosted + self-hosted)
- codeberg:  `git fetch origin pull/{N}/head:pr-{N}` (same as GitHub)

---

## 4. Behavioural Differences To Surface

- **Mechanical-gate scope** (Step 16) is independent of host — gates run on the local clone. No platform adjustment.
- **Content-type guide URLs** (Step 18) currently point at `raw.githubusercontent.com/ConductionNL/.github/main/...`. Once the `.github` repo lives on Codeberg, use `https://codeberg.org/Conduction/.github/raw/branch/main/...`. The skill probes both URL forms with `curl -sf` and uses whichever returns 200 — if both return 200, prefer the Codeberg form per the platform-preference policy.
- **Branch protection ruleset endpoint** (`GET /rulesets`) is GitHub-only. Skip on Codeberg / Gitea / Forgejo / GitLab — they expose protection via their own endpoints (§3.10).
- **`required_review_thread_resolution`** is a GitHub ruleset feature. GitLab equivalent: project's "All threads must be resolved" setting. Codeberg / Gitea / Forgejo: no equivalent — use `block_on_rejected_reviews` on branch protection instead.
- **Rate-limit awareness** — Codeberg HAProxy bucket is 2000/300s shared. Batch review of 30+ PRs must throttle. Hydra scripts that source `forgejo-rest.sh` get 429 retry-with-backoff inside `_forgejo_curl` automatically (in-flight: see `scripts/lib/forgejo-rest.sh`).
- **Forgejo Actions notes** — `.github/workflows/` AND `.forgejo/workflows/` both run on Forgejo. Cross-repo reusable workflows (`uses: org/repo/.forgejo/workflows/foo.yml@ref`) supported since Forgejo v15.0 (April 2026). `permissions:` at workflow/job level still in-flight (forgejo/forgejo#3571); environments + required reviewers not implemented yet.
