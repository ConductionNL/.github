# Git Host Abstraction — create-pr

Maps every PR-creation operation in this skill onto the supported git hosts.

**Platform preference (ConductionNL policy, 2026-08-22 — supersedes the 2026-05-29 Codeberg-first order):**

> 🔴 **ConductionNL does NOT use Codeberg.** The Codeberg migration was reversed
> (directive 2026-07-17, executed 2026-07-23). Code, PRs **and issues** all live on
> GitHub under `ConductionNL`. Verified 2026-08-22: zero codeberg remotes fleet-wide.

1. **GitHub** — primary/recommended for all ConductionNL work. Use `gh`.
2. **GitLab** — non-Conduction client work. Use `glab`.
3. **Gitea / Forgejo (incl. codeberg.org)** — only for a non-Conduction repo that genuinely lives on a Forgejo host. Never the default.

| Platform key | Host pattern | Default CLI | PR/MR term | Notes |
|---|---|---|---|---|
| **codeberg** *(non-Conduction only)* | `codeberg.org`, or any self-hosted host where `GET /api/v1/version` returns 200 (Gitea / Forgejo) | `tea` | Pull Request | Gitea Actions / Forgejo Actions runs `.github/workflows/` too, so existing CI keeps working during migration |
| **github** *(primary)* | `github.com` (or GHE) | `gh` | Pull Request | — |
| **gitlab** | `gitlab.com`, or any self-hosted host where `GET /api/v4/version` returns 200 | `glab` | Merge Request | Uses `description` not `body`; no first-class REQUEST_CHANGES verdict |

Codeberg, Gitea and Forgejo share the same API surface — internally one platform key, **codeberg**. GitLab is its own thing.

**Codeberg setup (per user's standing config):** SSH key + `~/.ssh/config` host entry for `codeberg.org` (covers all git ops). Then `tea login add --name codeberg --url https://codeberg.org --token <PAT>` (scopes: `read/write:repository`, `read/write:issue`). VSCode "Gitea" extension reuses the same token.

---

## 1. Detect Platform From Remote URL

Run this once per skill invocation, after `{REMOTE_URL}` is known:

```bash
detect_platform() {
  local url="$1"
  local host
  host=$(echo "$url" | sed -E 's|^(https?://|git@)||; s|[:/].*$||')
  case "$host" in
    github.com)    echo "github" ;;
    gitlab.com)    echo "gitlab" ;;
    codeberg.org)  echo "forgejo" ;;   # non-Conduction only, see PLATFORM-POLICY.md
    *)
      # Self-hosted. ConductionNL work is always github.com, so anything
      # reaching this branch is a customer or third-party host.
      if curl -sf -o /dev/null --max-time 5 "https://${host}/api/v3/meta"; then
        echo "github"
      elif curl -sf -o /dev/null --max-time 5 "https://${host}/api/v4/version"; then
        echo "gitlab"
      elif curl -sf -o /dev/null --max-time 5 "https://${host}/api/v1/version"; then
        echo "forgejo"
      else
        echo "unknown"
      fi
      ;;
  esac
}

REMOTE_URL=$(git -C "{REPO_ROOT}" remote get-url origin)
HOST=$(echo "$REMOTE_URL" | sed -E 's|^(https?://|git@)||; s|[:/].*$||')
PLATFORM=$(detect_platform "$REMOTE_URL")
```

If `PLATFORM=unknown`, ask the user using AskUserQuestion:

> **"Could not detect git host for `{HOST}`. Which platform is this?"**
> - **GitHub or GitHub Enterprise** *(Recommended)*, GitHub-compatible v3 API
> - **GitLab self-hosted**, v4 API
> - **Self-hosted Forgejo or Gitea**, Gitea-compatible v1 API
> - **Stop — I'll fix the remote URL**

The user may also override even when detection succeeds — e.g. when the same repo is mirrored on multiple hosts and they want to target the mirror. If `{REPO_ROOT}` has multiple remotes (`git remote` returns > 1), ask:

> **"This repo has multiple remotes: `origin → {host_a}` ({platform_a}), `upstream → {host_b}` ({platform_b}). Which should the PR target?"**
> - **`origin` ({platform_a})** *(Recommended if `platform_a == github`)*
> - **`upstream` ({platform_b})**
> - **Pick a different remote** → list all available

Store `{PLATFORM}`, `{HOST}` for use in every later step. Parse `{OWNER}/{REPO}` from the URL with:

```bash
SLUG=$(echo "$REMOTE_URL" | sed -E 's|^.*[/:]([^/]+/[^/]+?)(\.git)?$|\1|')
OWNER=$(echo "$SLUG" | cut -d/ -f1)
REPO=$(echo "$SLUG" | cut -d/ -f2-)
```

GitLab projects can live under nested groups (`group/subgroup/project`). When
that pattern matches, store the full path as `{PROJECT_PATH}` and URL-encode it
for REST calls: `PROJECT_ID=$(printf '%s' "$PROJECT_PATH" | jq -sRr @uri)`.

---

## 2. CLI Choice + Authentication

Pick the right CLI per platform. If the CLI isn't installed, fall through to
the REST recipe in §3.

| `{PLATFORM}` | `{PR_CLI}` | Auth check | Install link |
|---|---|---|---|
| `github` *(recommended)* | `gh` | `gh auth status` | https://cli.github.com |
| `gitlab` | `glab` | `glab auth status` | https://gitlab.com/gitlab-org/cli |
| `forgejo` *(self-hosted customers)* | REST `/api/v1` | token in `$FORGE_TOKEN_FORGEJO` | write ops need REST, not `tea` |

**Auth failure short-circuit** — if the CLI is installed but not authenticated against `{HOST}`, stop and tell the user how to log in:

- `tea` *(Gitea/Forgejo, non-Conduction only)*: `tea login add --name codeberg --url https://codeberg.org --token <PAT>` — token from `https://codeberg.org/user/settings/applications` with scopes `read:repository`, `write:repository`, `read:issue`, `write:issue`. For self-hosted Gitea/Forgejo, swap the URL.
- `gh`: `gh auth login --hostname {HOST}` (scopes: `repo`, `read:org`)
- `glab`: `glab auth login --hostname {HOST}` (scopes: `api`)

**Codeberg auth recap** (this is the user's standing setup):

- `~/.ssh/id_ed25519_codeberg` + `~/.ssh/config` host entry for `codeberg.org` → every `git clone/push/pull` works without prompts.
- `tea login add` → `tea pr/issue` subcommands work.
- VSCode "Gitea" extension reuses the same `tea` token for sidebar UX.

If `tea login list` is empty, surface the setup instructions before asking the user to proceed.

**REST-only fallback** — when the user does not want to install a CLI, every operation in §3 has a `curl` recipe. The token lives in:

| `{PLATFORM}` | Token env var | Header |
|---|---|---|
| `codeberg` | `$FORGE_TOKEN_CODEBERG` / `$GITEA_TOKEN` / `tea login default --token` | `Authorization: token $TOKEN` |
| `github` | `$FORGE_TOKEN_GITHUB` / `$GITHUB_TOKEN` / `gh auth token` | `Authorization: token $TOKEN` |
| `gitlab` | `$FORGE_TOKEN_GITLAB` / `$GITLAB_TOKEN` / `glab auth token` | `PRIVATE-TOKEN: $TOKEN` |

Hydra-internal scripts can source `scripts/lib/forgejo-rest.sh` for the Codeberg path; the auth header is set automatically from `$GIT_TOKEN`. The `gh`/`glab` paths use their own auth chains.

---

## 3. Operation Mapping

Use the mapping for the detected `{PLATFORM}`. Recommended-platform rows are listed first (github).

### 3.1 — List PRs/MRs for `{HEAD}` → `{BASE}` (Step 3.5: existing-PR check)

| Platform | CLI | REST |
|---|---|---|
| codeberg *(non-Conduction only)* | `tea pulls list --state open -o json` (filter with jq by branch) | `GET /api/v1/repos/{OWNER}/{REPO}/pulls?state=open&head={HEAD}&base={BASE}` |
| github *(primary)* | `gh pr list --repo "{OWNER}/{REPO}" --head "{HEAD}" --base "{BASE}" --state open --json number,title,url,createdAt,author` | `GET /repos/{OWNER}/{REPO}/pulls?head={OWNER}:{HEAD}&base={BASE}&state=open` |
| gitlab | `glab mr list --source-branch "{HEAD}" --target-branch "{BASE}" --state opened -F json` | `GET /api/v4/projects/{PROJECT_ID}/merge_requests?source_branch={HEAD}&target_branch={BASE}&state=opened` |

Repeat with `--state merged` (codeberg/github) or `--state merged` (glab) to spot a previously-merged PR for the same branch pair.

### 3.2 — Fetch recently merged titles (Step 6: title-convention detection)

| Platform | Command |
|---|---|
| codeberg *(non-Conduction only)* | `tea pulls list --state closed --limit 5 -o json \| jq -r '.[] \| select(.merged) \| .title'` (or REST: `curl ... /pulls?state=closed&limit=5&type=merged`) |
| github *(primary)* | `gh pr list --repo "{OWNER}/{REPO}" --state merged --limit 5 --json title --jq '.[].title'` |
| gitlab | `glab mr list --state merged -P 5 -F json \| jq -r '.[].title'` |

### 3.3 — Create the PR/MR (Step 7: new PR)

| Platform | CLI | REST |
|---|---|---|
| codeberg *(non-Conduction only)* | ⚠️ `tea pulls create` requires a TTY — fails from Claude Code's Bash tool (`huh: could not open a new TTY`). **Use REST instead** when invoked from Claude. See memory [[tea-no-tty]]. | `curl -sH "Authorization: token $TOKEN" -H "Content-Type: application/json" -X POST "https://{HOST}/api/v1/repos/{OWNER}/{REPO}/pulls" -d "{\"head\":\"{HEAD}\",\"base\":\"{BASE}\",\"title\":\"{TITLE}\",\"body\":\"{BODY}\"}"` |
| github *(primary)* | `gh api repos/{OWNER}/{REPO}/pulls -X POST -f title="{TITLE}" -f head="{HEAD}" -f base="{BASE}" -f body="{BODY}"` | same |
| gitlab | `glab mr create --source-branch "{HEAD}" --target-branch "{BASE}" --title "{TITLE}" --description "{BODY}"` | `POST /api/v4/projects/{PROJECT_ID}/merge_requests` JSON `{source_branch, target_branch, title, description}` |

**Token for the REST call** (codeberg): `TOKEN=$(grep -A5 'name: codeberg' ~/.config/tea/config.yml | grep 'token:' | head -1 | awk '{print $2}')`. Note `-A5` (not `-A1`) — the token line is ~2 lines below the matching `name:` entry.

Hydra scripts can shortcut the Codeberg path via `forgejo_create_pr` from `scripts/lib/forgejo-rest.sh` — REST under the hood, no TTY needed. The `gh`/`glab` paths use their own CLIs.

**`tea pr create`** has a different shape and (as of 0.9.x) does not always
accept a `--description` flag reliably for multi-line bodies — prefer the REST
form above. If you do use the CLI, validate the body landed via §3.5 fetch.

Capture the returned `number` (gh/codeberg) or `iid` (gitlab) as `{PR_NUMBER}`.

### 3.4 — Update existing PR/MR (Step 7: update branch)

| Platform | REST |
|---|---|
| github *(primary)* | `PATCH /repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}` with `{title, body}` |
| gitlab | `PUT /api/v4/projects/{PROJECT_ID}/merge_requests/{PR_NUMBER}` with `{title, description}` |
| codeberg | `PATCH /api/v1/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}` with `{title, body}` |

Note GitLab uses `description`, the other two use `body`.

### 3.5 — Verify created PR/MR (post-create read-back)

| Platform | Command |
|---|---|
| github *(primary)* | `gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER} --jq '{number, title, body, url:.html_url}'` |
| gitlab | `glab api projects/{PROJECT_ID}/merge_requests/{PR_NUMBER}` |
| codeberg | `curl -sH "Authorization: token $TOKEN" "https://{HOST}/api/v1/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}"` |

`{PR_URL}` = `.html_url` (gh/codeberg) or `.web_url` (gitlab).

---

## 4. Behavioural Differences To Surface To The User

These are not API mappings — they are real product differences the skill must adapt to per platform.

**Branch protection / required CI** — `.github/workflows/` is parsed by Step 3.2's branch-protection probe. Important: **Gitea Actions / Forgejo Actions on Codeberg also run `.github/workflows/` natively** as a GitHub-Actions compatibility shim. Forgejo Actions ALSO reads `.forgejo/workflows/` (which is the Codeberg-native path). On GitLab look at `.gitlab-ci.yml`. Step 3.2's behaviour is documented in [branch-protection-guide.md](branch-protection-guide.md) — the parse runs whenever the workflows directory exists, regardless of platform; the bootstrap-deadlock sub-steps stay GitHub-only.

**Reusable workflow syntax** — Forgejo Actions supports `uses: org/repo/.forgejo/workflows/foo.yml@ref` (note the `.forgejo/` path). GitHub-style `uses: org/repo/.github/workflows/foo.yml@ref` also works on Codeberg/Forgejo as of Forgejo v15.0 (April 2026). Be aware of the path divergence when authoring new workflows for a repo hosted on Forgejo.

**Required-check bootstrap deadlock** (Step 3.2b/c) — uses the GitHub `/rulesets` API; no equivalent on Codeberg/Gitea/Forgejo (their branch protection has `required_approvals`, `block_on_rejected_reviews`, `block_on_outdated_branch`, but no per-status-check bootstrap concept) or GitLab. Stay GitHub-only.

**Thread-resolution merge gate** — GitHub's `required_review_thread_resolution: true` has no equivalent on Codeberg/Gitea/Forgejo. Closest is `block_on_rejected_reviews` (a REQUEST_CHANGES vote blocks merge) — set this on the base branch protection if you need a similar guarantee.

**Auto-close issue keyword** — all three honour `Closes #123` in the PR body. GitLab additionally accepts `Closes !456` to close MRs from MRs; honour the existing `Closes #` form.

**Title length truncation** — `gh pr create` silently truncates at ~70 chars; `glab mr create` and `tea pulls create` do not. The skill already uses REST (`POST /pulls`) for GitHub, so no truncation on any platform. Keep the read-back validation in any case.

**Rate limits** — Codeberg HAProxy-enforces ~2000 req / 300s (6.7 rps) shared bucket regardless of auth — much tighter than GitHub's 5000 req/hour authenticated. Skills that loop over many PRs (batch review, daily report-out) must back off on 429.
