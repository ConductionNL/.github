# Git Host Platform Policy (org-wide)

This is the single source of truth for how ALL Hydra skills + scripts pick a git-hosting platform. Every skill that talks to a git host (GitHub / GitLab / Forgejo) reads from here.

The detailed per-skill API mappings live in each skill's `references/git-host.md` (for create-pr, review-pr, report-out — the three flagship skills). For all other skills, this doc is the contract.

---

## 1. Preference order (established 2026-08-22, supersedes the 2026-05-29 Codeberg-first order)

> 🔴 **ConductionNL does NOT use Codeberg.** The 2026-05-29 migration onto the `Conduction`
> org on Codeberg was **reversed** — directive 2026-07-17, executed 2026-07-23. All ConductionNL
> work — **code, PRs and issues** — lives on GitHub under the `ConductionNL` org.
> Verified 2026-08-22: **zero codeberg remotes fleet-wide.**
>
> Never present Codeberg/Gitea/Forgejo as an option for ConductionNL work, and never
> file a ConductionNL issue anywhere but GitHub. A `codeberg.org` URL found inside a repo
> is **stale data to be fixed**, not evidence of where that repo lives — read
> `git remote -v`, not `appinfo/info.xml` or a README badge.

When a skill needs to interact with a git-hosting platform:

| Priority | Platform | CLI | Why |
|---|---|---|---|
| **1** *(Recommended)* | GitHub | `gh` | The ConductionNL org. Code, PRs and issues all live here. |
| **2** | GitLab | `glab` | Non-Conduction client work hosted on GitLab. |
| **3** | Gitea / Forgejo (incl. codeberg.org) | REST | Only for a **non-Conduction** repo that genuinely lives on a Forgejo host. Never the default. |

**Detection: from the git remote URL.** Run this once per repo (cache the result):

```bash
detect_platform() {
  local url="$1"
  local host=$(echo "$url" | sed -E 's|^(https?://|git@)||; s|[:/].*$||')
  case "$host" in
    github.com)   echo "github" ;;
    gitlab.com)   echo "gitlab" ;;
    codeberg.org) echo "forgejo" ;;   # non-Conduction only — see the banner above
    *)
      # Self-hosted — probe in PREFERENCE order (GitHub Enterprise, then GitLab, then Forgejo)
      if curl -sf -o /dev/null --max-time 5 "https://${host}/api/v3/meta"; then
        echo "github"
      elif curl -sf -o /dev/null --max-time 5 "https://${host}/api/v4/version"; then
        echo "gitlab"
      elif curl -sf -o /dev/null --max-time 5 "https://${host}/api/v1/version"; then
        echo "forgejo"
      else echo "unknown"; fi ;;
  esac
}
```

When `PLATFORM=unknown`, ask the user via `AskUserQuestion` — **list GitHub FIRST as Recommended**, then GitLab, then Gitea/Forgejo, then Stop.

---

## 2. Authentication

| Platform | CLI auth | REST token (fallback) | Header |
|---|---|---|---|
| github | `gh auth login --hostname github.com` (scopes `repo`, `read:org`) | `$FORGE_TOKEN_GITHUB` / `$GITHUB_TOKEN` / `gh auth token` | `Authorization: token $TOKEN` |
| gitlab | `glab auth login --hostname gitlab.com` (scope `api`) | `$FORGE_TOKEN_GITLAB` / `$GITLAB_TOKEN` | `PRIVATE-TOKEN: $TOKEN` |
| forgejo | `tea login add --name <n> --url https://<host> --token <PAT>` (scopes `read/write:repository`, `read/write:issue`) | `$FORGE_TOKEN_CODEBERG` / `$GITEA_TOKEN` | `Authorization: token $TOKEN` |

**GitHub standing setup** (user's config): `gh` is authed as **rubenvdlinde**; git operations use HTTPS.
Some repos have branch rulesets that block a direct merge — `gh pr merge --admin` is available
where the existing merge authority allows it. Always open PRs with `--base development`.

**Hydra-internal**: `scripts/lib/forgejo-rest.sh` still ships the low-level Forgejo REST verbs
(`forgejo_get/post/patch/put/delete`, 429-retry, Bearer fallback) because the pipeline supervisor
and cron scripts historically sourced it. It is **legacy** — no ConductionNL repo routes through it
any more. Do not add new call sites; use `gh` / `gh api`.

---

## 3. `gh` notes

`gh` covers every operation the skills need from a TTY-less Claude Code session — unlike `tea`,
it does not require a terminal for write operations. The recipes below are the ones skills use most:

| Operation | Recipe |
|---|---|
| PR create | `gh pr create --base development --title … --body-file …` |
| Issue create | `gh issue create --title … --body-file …` (`--label`, `--assignee`, `--milestone`) |
| Inline review comments at file:line | `gh api repos/{o}/{r}/pulls/{n}/reviews -f event=COMMENT -F 'comments[][path]=…' -F 'comments[][line]=…'` |
| Search across repos | `gh search prs --author "@me" --created ">=<date>"` / `gh search issues` |
| Issue comments list | `gh api repos/{o}/{r}/issues/{n}/comments` |
| Project boards | `gh project` (Projects v2, GraphQL-backed) |
| Close as not-planned | `gh issue close <n> --reason not_planned` |
| JSON output | `--json <fields>` on every list/view command |

**Rate limit**: authenticated GitHub is 5000 req/hour (REST) — comfortable for batch loops,
but the **secondary** rate limit on content creation is much tighter. Batch issue/comment
creation must sleep between writes and back off on `403 … secondary rate limit`.

⚠️ **`gh` under snap** prints `WARNING: cannot start document portal…` to **stderr** on every
invocation on this box. It is harmless but it corrupts `$(gh … )` capture when stderr is merged —
always `2>/dev/null` when capturing, and never parse stderr for success.

---

## 4. Behavioural differences (the real divergences)

These aren't API mappings — they're product differences that affect what a skill should do.

- **No REQUEST_CHANGES verdict on GitLab.** Map APPROVE → `POST .../approve`; map REQUEST_CHANGES → `POST .../unapprove` + a `notes` comment prefixed `**REQUEST_CHANGES** — ...`.
- **GitLab uses `description` not `body`** in MR/issue payloads. `iid` not `number` for the MR identifier.
- **No `state_reason` on Gitea/Forgejo issue close.** Use a `wontfix` label for "not planned" instead. GitHub has `--reason not_planned` natively.
- **No thread-resolution merge gate on Gitea/Forgejo.** Their branch protection exposes `block_on_rejected_reviews`, `required_approvals: N`, `dismiss_stale_approvals` instead of GitHub's `required_review_thread_resolution`.
- **Forgejo Actions reads both `.github/workflows/` AND `.forgejo/workflows/`** (v15.0+, April 2026). ConductionNL repos use `.github/workflows/` only.
- **Rate limits**: GitHub authenticated 5000/hour + a separate secondary limit on writes. GitLab.com 2000/min authenticated. Codeberg HAProxy 2000 req/300s shared regardless of auth.
- **URL patterns** for Slack/Markdown links:
  - github: `https://github.com/{owner}/{repo}/pull/{N}` (or `/issues/{N}`)
  - gitlab: `https://gitlab.com/{group}/{proj}/-/merge_requests/{N}` (or `/-/issues/{N}`)
  - forgejo: `https://{host}/{owner}/{repo}/pulls/{N}` (or `/issues/{N}`)

---

## 5. "Ask the user" rule

When a skill has a genuine platform-related fork, surface it via `AskUserQuestion` — do not guess silently. Common forks:

- The repo doesn't exist under `ConductionNL` on GitHub — ask whether it is a client repo on GitLab, or whether the repo needs creating.
- Multiple remotes detected on the local repo — ask which is the source of truth.
- The user might be testing on a fork — ask which the PR should land on.

Defaults can be sensible (**lead with GitHub as Recommended**) but never silent.
For a ConductionNL repo there is no fork to surface: it is GitHub.

⚠️ **The fleet was renamed 2026-08-21** — a repo's GitHub name may differ from its local
directory name and its `appinfo` id (`docudesk`→`filinq`, `procest`→`dossiq`,
`decidesk`→`decidiq`, `openconnector`→`integriq`, `openbuild`→`buildiq`, `scholiq`→`learniq`,
`app-versions`→`versioniq`, `doriath`→`keepiq`, `softwarecatalog`→`stackiq`,
`larpingapp`→`larpinq`, `planix`→`planninq`, `hrmq`→`humaniq`). Old GitHub names redirect,
but **resolve the real name via `gh api repos/ConductionNL/<name> --jq .full_name`** before
constructing a URL you will show to a human.

---

## 6. Helpers (for Hydra-internal scripts)

Use `gh` / `gh api` directly. There is no Hydra-internal GitHub REST wrapper and none is needed —
`gh api` already handles auth, pagination (`--paginate`) and JSON extraction (`--jq`).

`scripts/lib/forgejo-rest.sh` remains in the tree for the legacy Forgejo path (see §2). The
supervisor, orchestrator, reconcile and cron-* scripts still source it; migrating those call
sites to `gh api` is tracked separately. **No new code should source it.**

---

## 7. Bidirectional support — never write host-only logic

Every operation still needs a fallback path on the other hosts. Read the platform from the git
remote URL — don't hardcode `gh` calls in a skill that also serves GitLab client work.

In particular:
- `gh issue close --reason not_planned` becomes "PATCH state + add `wontfix` label" on GitLab/Forgejo.
- GitHub Projects v2 (GraphQL) has no Forgejo equivalent — per-repo Projects only.
- If a skill cannot work without GitHub-specific features, gate that capability on
  `{PLATFORM} == github` and surface the limitation to the user — don't silently no-op.

This cuts both ways: the 2026-05→2026-07 Codeberg detour happened *because* the skills had
GitHub-only logic that had to be rewritten under time pressure. Keep the seams.
