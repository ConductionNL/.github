# Git Host Abstraction — report-out

Every daily-activity discovery + comment-posting operation in this skill is mapped onto the supported git hosts. Repo discovery in Step 3 may surface repos from different hosts in the same run — detect per repo and key every later call off `{repo.platform}`.

**Platform preference (ConductionNL policy, 2026-08-22 — supersedes the 2026-05-29 Codeberg-first order):**

> 🔴 **ConductionNL does NOT use Codeberg.** The Codeberg migration was reversed
> (directive 2026-07-17, executed 2026-07-23). Code, PRs **and issues** all live on
> GitHub under `ConductionNL`. Verified 2026-08-22: zero codeberg remotes fleet-wide.

1. **GitHub** — primary/recommended for all ConductionNL work. Use `gh`.
2. **GitLab** — non-Conduction client work. Use `glab`.
3. **Gitea / Forgejo (incl. codeberg.org)** — only for a non-Conduction repo that genuinely lives on a Forgejo host. Never the default.

| Platform key | Host pattern | Default CLI | PR/MR terminology |
|---|---|---|---|
| **codeberg** *(non-Conduction only)* | `codeberg.org`, or any host where `GET /api/v1/version` returns 200 (Gitea / Forgejo) | `tea` | Pull Request |
| **github** *(primary)* | `github.com` (or GHE) | `gh` | Pull Request |
| **gitlab** | `gitlab.com`, or any host where `GET /api/v4/version` returns 200 | `glab` | Merge Request |

In the Slack message and chat overview, always say "PR" — keep the language consistent for the user even when the underlying platform calls them MRs.

---

## 1. Detect Platform Per Repo

```bash
detect_platform_for_repo() {
  local repo_path="$1"
  local url=$(git -C "$repo_path" remote get-url origin 2>/dev/null)
  [ -z "$url" ] && { echo "none"; return; }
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
```

Build a per-repo map in Step 3 so every later step (commit scan, PR/issue
fetch, comment post) keys off it:

```bash
declare -A REPO_PLATFORM REPO_HOST REPO_SLUG
for repo in "${REPO_LIST[@]}"; do
  REPO_PLATFORM[$repo]=$(detect_platform_for_repo "$repo")
  url=$(git -C "$repo" remote get-url origin 2>/dev/null)
  REPO_HOST[$repo]=$(echo "$url" | sed -E 's|^(https?://|git@)||; s|[:/].*$||')
  REPO_SLUG[$repo]=$(echo "$url" | sed -E 's|^.*[/:]([^/]+/[^/]+(/[^/]+)*?)(\.git)?$|\1|')
done
```

For GitLab, `REPO_SLUG[$repo]` may be a nested path (`group/sub/proj`).
URL-encode when calling REST: `printf '%s' "$slug" | jq -sRr @uri`.

---

## 2. CLI Choice + Authentication

Per-platform identity + login:

| Platform | CLI | Whoami | Auth setup |
|---|---|---|---|
| codeberg *(non-Conduction only)* | `tea` | `tea logins show {name} --output yaml \| awk '/user:/{print $2}'` | `tea login add --name {short} --url https://{HOST} --token <PAT>` (scopes `read/write:repository`, `read/write:issue`) |
| github *(primary)* | `gh` | `gh api user --jq '.login'` | `gh auth login --hostname {HOST}` |
| gitlab | `glab` | `glab api user --jq '.username'` | `glab auth login --hostname {HOST}` (scopes: `api`, `read_user`) |

Capture `{GH_LOGIN[platform]}` once per platform — the user may have a different username on each host. Step 5 (interaction discovery) filters by `{user.login} == {GH_LOGIN[platform]}` per platform.

If a CLI is missing or unauthenticated, fall back to REST with these tokens:

| Platform | Token | Header |
|---|---|---|
| codeberg | `$FORGE_TOKEN_CODEBERG` / `$GITEA_TOKEN` / `tea logins show <name> --token` | `Authorization: token $TOKEN` |
| github   | `$FORGE_TOKEN_GITHUB` / `$GITHUB_TOKEN` / `gh auth token` | `Authorization: token $TOKEN` |
| gitlab   | `$FORGE_TOKEN_GITLAB` / `$GITLAB_TOKEN` / `glab auth status -t` | `PRIVATE-TOKEN: $TOKEN` |

Hydra-internal scripts can read `$GIT_TOKEN` and call `scripts/lib/forgejo-rest.sh` helpers directly for the Codeberg path.

**Rate-limit note** — Codeberg HAProxy-enforces 2000 req/300s shared. report-out's per-day search can trip this on big days; throttle batch ops with sleeps if you cross 100 PRs in scope.

---

## 3. Operation Mapping

### 3.1 — Search PRs/MRs the user authored or merged today (Step 5)

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | `curl -sH "Authorization: token $TOKEN" "https://{HOST}/api/v1/repos/issues/search?type=pulls&state=all&created_by={LOGIN}&since={DATE}T00:00:00Z"` — gets all PRs the user authored. **`tea` has no search subcommand**, REST only. |
| github *(primary)* | `gh search prs --author "@me" --updated ">=$DATE" --json number,title,state,url,repository,updatedAt,createdAt,isDraft` and `--merged ">=$DATE"` for the merged-today subset |
| gitlab | `glab api "/merge_requests?scope=created_by_me&updated_after={DATE}T00:00:00Z"` — returns per-project flat list |

Per-PR `mergedAt` validation (mandatory before claiming "merged today"):

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | `curl ... /repos/{OWNER}/{REPO}/pulls/{N} --jq '.merged_at'` |
| github *(primary)* | `gh pr view {N} --repo {OWNER}/{REPO} --json mergedAt` |
| gitlab | `glab api projects/{ID}/merge_requests/{N} --jq '.merged_at'` |

### 3.2 — Search issues the user authored or commented on today (Step 5)

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | `curl ... /repos/issues/search?type=issues&created_by={LOGIN}&since={DATE}T00:00:00Z` (also `mentioned_by` for comments). **No `tea search` — REST only.** |
| github *(primary)* | `gh search issues --author "@me" --updated ">=$DATE"` + `--commenter "@me"` |
| gitlab | `glab api "/issues?scope=created_by_me&updated_after={DATE}T00:00:00Z"` — also `?author_username={LOGIN}` |

### 3.3 — Fetch reviews the user submitted today (Step 5.7)

Iterating: collect candidate PRs first (PRs the user has touched today), then
per-PR fetch reviews and filter by submitter + date.

| Platform | Candidate list | Per-PR reviews |
|---|---|---|
| codeberg *(non-Conduction only)* | `curl ... /repos/issues/search?type=pulls&reviewed_by={LOGIN}&since=...` | `curl ... /repos/{O}/{R}/pulls/{N}/reviews` (mirrors GitHub shape — same `state` field) |
| github *(primary)* | `gh search prs --reviewed-by "@me" --updated ">=$DATE"` | `gh api repos/{O}/{R}/pulls/{N}/reviews` |
| gitlab | `glab api "/merge_requests?reviewer_username={LOGIN}&updated_after=..."` | `glab api projects/{ID}/merge_requests/{N}/notes` (filter where note `body` looks like a review summary, OR check `/approval_state`) |

Verdict normalisation across platforms:

| Concept | github *(primary)* | gitlab | codeberg |
|---|---|---|---|
| approved | `state=APPROVED` | recorded in `/approvals` `.approved_by[]` | `state=APPROVED` |
| requested changes | `state=CHANGES_REQUESTED` | no first-class equivalent — infer from body-comment marker + unresolved threads | `state=REQUEST_CHANGES` |
| commented | `state=COMMENTED` | a note with no approval action | `state=COMMENT` |

For the Slack "N PR reviews uitgevoerd verspreid over <repos>" line, count
unique `(repo, N)` pairs where the user posted any review-equivalent today —
the verdict breakdown is not exposed to the user anyway (per `feedback_report_out_no_review_breakdowns`).

### 3.4 — Detect branches without an open PR (Step 5.5)

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | `curl ... "/repos/{O}/{R}/pulls?state=open&head={BRANCH}"` (or `tea pulls list --state open -o json` and filter) |
| github *(primary)* | `gh pr list --repo {O}/{R} --head {BRANCH} --state open --json number` |
| gitlab | `glab api "projects/{ID}/merge_requests?source_branch={BRANCH}&state=opened"` |

Recently-merged check (don't suggest a fresh PR for a branch merged today): same endpoints with `state=closed` (codeberg/github) or `state=merged` (gitlab), then filter by `mergedAt` matching `{TARGET_DATE}`.

### 3.5 — Fetch issue comments (Step 7a — 24h history check)

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | `curl ... /repos/{O}/{R}/issues/{N}/comments` — **`tea issues comments` does not exist**, REST only |
| github *(primary)* | `gh api repos/{O}/{R}/issues/{N}/comments` |
| gitlab | `glab api projects/{ID}/issues/{N}/notes` (issue notes, NOT MR notes) |

For MRs/PRs the issue-comment endpoint is also reachable as
`/repos/.../issues/{N}/comments` on github+codeberg (PRs are issues underneath).
GitLab MRs use `projects/.../merge_requests/{N}/notes`.

### 3.6 — Post / patch issue comment (Step 7b, Step 7d.5)

Post:

| Platform | Command |
|---|---|
| github *(primary)* | `gh api repos/{O}/{R}/issues/{N}/comments -X POST -f body=...` |
| gitlab | `glab api projects/{ID}/issues/{N}/notes -X POST -f body=...` |
| codeberg  | `curl ... -X POST /repos/{O}/{R}/issues/{N}/comments -d '{"body":"..."}'` |

Patch (edit existing comment, 24h window):

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | `curl ... -X PATCH /repos/{O}/{R}/issues/comments/{CID} -d '{"body":"..."}'` |
| github *(primary)* | `gh api repos/{O}/{R}/issues/comments/{CID} -X PATCH -f body=...` |
| gitlab | `glab api projects/{ID}/issues/{N}/notes/{NID} -X PUT -f body=...` |

GitLab requires both the issue id and the note id for the PUT, unlike codeberg + github which key only on comment id.

### 3.7 — Patch PR/MR title and body (Step 8)

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | `tea pulls edit {N} --title "..." --description "..."` or `curl -X PATCH .../api/v1/repos/{O}/{R}/pulls/{N} -d '{"title":"...","body":"..."}'` |
| github *(primary)* | `gh api repos/{O}/{R}/pulls/{N} -X PATCH -f title=... -f body=...` (NEVER `gh pr edit`) |
| gitlab | `glab api projects/{ID}/merge_requests/{N} -X PUT -f title=... -f description=...` |

Note GitLab uses `description`, not `body`.

### 3.8 — Close / re-open issue with state_reason (Step 7c)

| Platform | Close completed | Close not-planned | Re-open |
|---|---|---|---|
| codeberg *(non-Conduction only)* | `PATCH /issues/{N}` with `state:closed` — **no `state_reason` field**; add a `wontfix` label for the not-planned case | label `wontfix` | `state:open` |
| github *(primary)* | `PATCH /issues/{N}` with `{state:closed, state_reason:completed}` | `state_reason:not_planned` | `state:open` |
| gitlab | `PUT /issues/{N}` with `state_event=close` — **no first-class `state_reason`**; use a label (`wontfix`, `closed-completed`) | label `wontfix` | `state_event=reopen` |

When platform is codeberg or gitlab, and the user picks "Close as not-planned", also add the label `wontfix` (or whichever label the repo uses for that purpose — `$HYDRA_NOT_PLANNED_LABEL` env var lets the user override). Hydra scripts: `forgejo_patch` + `forgejo_add_label wontfix` for not-planned from `scripts/lib/forgejo-rest.sh` handles this automatically.

### 3.9 — Create issue (Step 7d follow-up, Step 7e standalone)

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | ⚠️ `tea issues create` requires a TTY (see memory [[tea-no-tty]]). Use REST: `curl -sH "Authorization: token $TOKEN" -X POST .../api/v1/repos/{O}/{R}/issues -d '{"title":"...","body":"..."}'` |
| github *(primary)* | `gh api repos/{O}/{R}/issues -X POST -f title=... -f body=...` |
| gitlab | `glab api projects/{ID}/issues -X POST -f title=... -f description=...` |

### 3.10 — Org-wide Kanban / project board (Step 7d.5 In-Progress sweep)

GitHub Projects v2 (the ConductionNL `Conduction KanBan` query) is GitHub-specific. Codeberg has **no cross-repo board** — only per-repo Projects (see [Codeberg Community #694](https://codeberg.org/Codeberg/Community/issues/694) tracking the kanban rework). Per-platform equivalents:

- **codeberg / gitea / forgejo** — `GET /repos/{O}/{R}/projects` + `/projects/{id}/columns/{col}/cards`. Per-repo only; no cross-repo aggregation in the API. Hydra's post-migration pattern will be one project per app + a custom aggregator script.
- **github** — Projects v2 GraphQL (`organization(login).projectsV2`).
- **gitlab** — "Issue Boards": `GET projects/{ID}/boards` + `/boards/{board_id}/lists/{list_id}/issues`. Group-level boards live at `/groups/{group_id}/boards`.

In practice the In-Progress sweep is currently a ConductionNL-on-GitHub-specific workflow. When all detected repos are non-GitHub, skip Step 7d.5's Kanban portion and tell the user once:

> "The In-Progress board sweep is GitHub-Projects-specific. Skipping for the codeberg/gitlab repos in scope. After the Codeberg migration, the equivalent per-repo project boards can be aggregated by a custom script — out of scope for report-out."

### 3.11 — Slack message link format (Step 10)

Slack auto-unfurls bare URLs from any host. The existing rule (full URL per
PR/issue in `PR's:` / `Issues:` lists) applies to all three platforms:

```
https://github.com/{O}/{R}/pull/{N}: {title} {emoji}
https://gitlab.com/{O}/{R}/-/merge_requests/{N}: {title} {emoji}
https://codeberg.org/{O}/{R}/pulls/{N}: {title} {emoji}
```

Note GitLab uses `-/merge_requests/` and Gitea uses `pulls/` (plural).
Construct the URL from `{platform}` + `{host}` + `{slug}` + `{N}`.

---

## 4. Multi-Host Run Notes

- **Identity per host** — the user's GitHub login does NOT equal their GitLab
  / Codeberg username. Always look up the per-host `{GH_LOGIN}` from the CLI
  at the start of the run; reuse per platform.
- **Search-index lag** is platform-wide. Always cross-check via per-PR
  `mergedAt`/`merged_at` before claiming a PR landed today — the existing
  rule in `interaction-discovery.md` applies on all platforms.
- **Default branches** — Codeberg/Gitea repos commonly default to `main`;
  GitLab to `main` or `master`; older Gitea instances to `master`. Skip-list
  in `branch-pr-detection.md` (`main|master|development|beta|staging|production`)
  already covers all three.
