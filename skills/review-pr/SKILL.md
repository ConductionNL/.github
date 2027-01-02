---
name: review-pr
description: Review one or more Pull/Merge Requests — detects re-reviews, asks strictness (Quick/Standard/Thorough/Strict), posts 🔴/🟡/🟢 inline comments, optionally tests changes locally, then submits APPROVE or REQUEST_CHANGES. Supports GitHub, GitLab and Codeberg/Gitea/Forgejo. Accepts multiple PRs for parallel batch review.
metadata:
  category: Delivery
  tags: [github, gitlab, codeberg, gitea, pull-request, merge-request, code-review, inline-comments, re-review, batch]
---

# PR Review

Fetches one or more PRs/MRs (any of GitHub, GitLab, Codeberg, Gitea, Forgejo), checks for prior reviews, determines strictness, runs deep analysis (in parallel when multiple PRs), posts each finding as a separate inline comment, then submits a formal review per PR.

Every host-specific command lives in [references/git-host.md](references/git-host.md). The skill body uses `{PLATFORM}` and operation references — resolve once in Step 3 (per PR — batch mode may mix hosts) and reuse throughout.

**Input**: `/review-pr <PR/MR URL or number> [<URL or number> ...]`

Single PR: `/review-pr https://github.com/org/repo/pull/123` or `https://codeberg.org/org/repo/pulls/5` or `https://gitlab.com/group/proj/-/merge_requests/9`
Batch: `/review-pr 123 456` or any mix of full URLs.
Pool (unattended worker): `review-pr ConductionNL/dossiq#812 pool`, or any reference with `REVIEW_PR_MODE=pool` set.

---

## Pool Mode (unattended workers)

When the arguments contain the token `pool`, or `REVIEW_PR_MODE=pool` is set and the
arguments do not say `interactive`, set `{POOL_MODE}=true` and read
[references/pool-mode.md](references/pool-mode.md) before Step 2. It reviews one PR,
never asks, never posts, picks depth by hand-written size, consumes green CI gates
instead of re-running them, and writes `body.md`, `comments.json`, `replies.json` and
`result.json` for the worker to post with `bin/review-queue.py post`. Each step below
that behaves differently says so in a **Pool mode** line; a step without one runs as
written. Without the selector nothing in this section applies.

---

## Model Recommendation

This skill needs Sonnet or Opus for the orchestrator — Haiku misses subtle bugs in diff analysis. If the active model ("You are powered by the model named…") is Haiku, stop and tell the user: *"PR review requires Sonnet or Opus — switch models and re-run."* Otherwise proceed and store as `{ORCHESTRATOR_MODEL}`. In pool mode, stop by writing `result.json` with `verdict: "NONE"`, `reason: "haiku"` instead of telling anyone.

---

## Step 1: Select Analysis Agent Model

**Single PR**: analysis sub-agent inherits `{ORCHESTRATOR_MODEL}`. Skip this step.

**Pool mode**: skip; pool mode reviews one PR.

**Batch mode only** — ask using AskUserQuestion:

> **"Which model should the {N} parallel analysis agents use?"**
>
> | Model | Speed | Quota | Best for |
> |-------|-------|-------|----------|
> | **Sonnet** *(recommended)* | Balanced | Moderate | Reliable review depth — catches subtle bugs, null-safety issues, logic errors |
> | **Opus** | Slowest | High | Deepest analysis — for security-sensitive or architecturally complex PRs |
> | **Haiku** | Fastest | Low | Not recommended — shallow analysis misses subtle issues in code review |
>
> Sonnet is the default. Haiku saves quota but produces noticeably weaker findings on
> diff analysis. Opus is best when any PR in the batch is security-sensitive or large.

Store as `{AGENT_MODEL}`. Pass `model: "{AGENT_MODEL}"` when spawning each analysis
sub-agent in Step 19.

---

## Step 2: Parse PR References

Split `$ARGUMENTS` on whitespace to get one or more PR/MR references. For each token, parse one of:

- Full URL — supports `github.com/<o>/<r>/pull/<n>`, `gitlab.com/<o>/<r>/-/merge_requests/<n>`, `codeberg.org/<o>/<r>/pulls/<n>`, and any self-hosted GitLab / Gitea / Forgejo equivalent. Extract host, owner, repo, number from the path.
- `<n>` only — infer host + repo from `git remote get-url origin` in the current directory.
- `<n> <owner>/<repo>` — use as given; resolve host from `origin`.
- `<owner>/<repo>#<n>` — GitHub, owner/repo/number as given.
- The mode tokens `pool`, `interactive`, `out=<dir>` and `strictness=<mode>` are options, not references ([references/pool-mode.md](references/pool-mode.md) §1).

Store as `{PR_LIST}`: an array of `{HOST, OWNER, REPO, PR_NUMBER}` objects. Single PR sets `{BATCH_MODE}=false`; multiple sets `{BATCH_MODE}=true`.

For every PR in `{PR_LIST}`, store its resolved metadata as `{PR_MAP}[PR_NUMBER]` (owner, repo, platform, title, additions, deletions, changedFiles, headSha, isRereview, lastReview, sensitivity, strictnessMode, findings, etc.) — this map is the per-PR scratchpad used in Steps 4–25.

---

## Step 3: Resolve Git Host Platform (per PR)

For each `{PR_LIST}[i]`, follow [references/git-host.md](references/git-host.md) §1–§2 to detect the platform and verify CLI auth. Store on `{PR_MAP}[PR_NUMBER]`:

- `platform` — `github` / `gitlab` / `gitea`
- `host` — actual hostname
- `prCli` — `gh` / `glab` / `tea`
- `projectId` (GitLab only — URL-encoded path) and `commentLineKey` (github=`line`+`side`, gitea=`new_position`+`old_position`, gitlab=`position[new_line]`)

If CLI is missing/unauthed for any PR, stop and surface the per-platform login command from §2. In batch mode the PRs may live on different hosts — that is supported; each Step 4+ call keys off `{PR_MAP}[N].platform`.

**Codeberg PR detected** — canonical auth + cookie-setup doc: <https://codeberg.org/Conduction/.github/raw/branch/main/docs/claude/codeberg-auth-setup.md>. Source of truth when this skill's behaviour diverges from it. Fetch with `curl -sL <url>` only for sections not already mirrored into [references/git-host.md](references/git-host.md) §3.8 and [references/codeberg-thread-resolve.md](references/codeberg-thread-resolve.md).

---

## Step 4: Fetch PR Metadata and Detect Re-review

Capture the user's identity per platform (once, cached per `{host}`) — see [references/git-host.md](references/git-host.md) §2.

**For each PR in `{PR_LIST}`** (parallel in batch mode), fetch metadata using the per-platform call from §3.1 (PR view), §3.2 (file list), §3.4 (head SHA, commits), and §3.5 (reviews / inline comments / PR-level comments). Store on `{PR_MAP}[PR_NUMBER]`: title, body, author, state, additions, deletions, changedFiles, headSha, baseRef, headRef, url, mergeable, reviewDecision.

**Merged / closed PR check** (per PR): normalize the platform-specific state field — `MERGED/CLOSED/OPEN` on github, `opened/closed/merged` on gitlab, `open/closed` + `merged:true/false` on gitea (§3.1 of git-host.md). Treat MERGED / CLOSED as non-open.

Collect every non-open PR into `{NON_OPEN_PRS}`. If non-empty, ask the user before proceeding (single PR: "already {state} — review anyway?"; batch: "Review all / Skip / Select"). Remove user-skipped PRs from `{PR_LIST}`; if empty, stop.

**Pool mode**: REST only (`gh api`, never `gh pr view` or GraphQL). A non-open PR is not asked about: write `result.json` with `verdict: "SETTLED"` and stop.

**Re-review detection** (per PR): filter reviews by `{CURRENT_USER[platform]}`. If any exist, store most-recent as `{PR_MAP}[PR_NUMBER].lastReview` and set `isRereview=true`. On GitLab, reviews are inferred from approvals + notes (§3.5).

**CI check status** (per PR): fetch checks for `{HEAD_SHA}` using §3.9 — `check-runs` (github), `pipelines/{id}/jobs` (gitlab), `commits/{sha}/statuses` (gitea).

⚠️ On GitHub, `gh pr checks --json` silently returns `[]` in some envs — always go via the check-runs API. The endpoint returns BOTH old base-commit runs AND new head runs; dedupe by name + latest `completed_at`.

Fetch branch protection / required checks (§3.10) — note the GitHub ruleset endpoint (`GET /rulesets`) has no equivalent on GitLab / Gitea; on those, fall back to whatever the platform exposes (GitLab: `/protected_branches/{base}`; Gitea: `/branch_protections/{base}`).

Derive `{PR_MAP}[PR_NUMBER].failingChecks` (checks where conclusion/state indicates failure) and `failingRequiredChecks` (subset where `name` is in the required set). Both arrays drive Step 25 verdict overrides.

---

## Step 5: Batch Scope Pre-check (batch mode only)

Skip when `{BATCH_MODE}` is false, and in pool mode. Before anything is staged, check whether one PR's
head already contains another's commits — a stacked branch whose base got retargeted
presents as two PRs whose diffs overlap almost entirely.

```bash
# For each pair (A, B) in {PR_LIST} that shares a repo:
comm -12 <({PR_COMMITS_A} | sort) <({PR_COMMITS_B} | sort) | wc -l
```

Where `{PR_COMMITS_X}` is the SHA list from git-host.md §3.4. If the shared count
equals one PR's full commit count, that PR is contained in the other.

**Right move**: ask which scope the user wants, then review the dependent PR against
the other's head (`compare(A_head, B_head)`) so each finding lands on the PR that
introduced it. Read `baseRefName` from the API, never the PR body — a retargeted
branch makes the prose stale immediately (keepiq#677/#678, 2026-09-11: reviewing both
at face value would have analysed ~4,900 lines twice).

---

## Step 6: PR Quality Pre-check

For each PR in `{PR_LIST}` (after Step 4 metadata, before strictness): validate title and
description quality per [references/pr-quality-precheck.md](references/pr-quality-precheck.md).

If a non-trivial PR has a missing/stub description, post a 🟡 top-level comment requesting
one and use AskUserQuestion to ask whether to stop or continue. If only the title is a
stub, note as 🟢 Minor in the analysis brief. For batch mode, aggregate flagged PRs and
ask once. Branch-promotion PRs are an exception — see the reference for the alternative
context-gathering path.

**Pool mode**: run the check, but post nothing and ask nothing; a missing or stub
description on a non-trivial PR becomes a 🟡 finding in the body.

---

## Step 7: Settled-PR Gate — does this PR need an analysis at all?

Runs per PR, before any diff, gate, guide, clone or subagent. Its only job is to
answer "is there anything here that has not already been reviewed?", from data
Step 4 has already fetched. Nothing in this step costs a new API call.

| State | Lane | What runs |
|---|---|---|
| Non-open (merged/closed) **and** no commits after `{lastReview.submitted_at}` | `settled` | Nothing. Drop from `{PR_LIST}` after recording the note below. |
| Non-open **and** commits landed after the last review | `delta` | Analysis scoped to `compare(lastReviewedSha, headSha)` — never the full PR diff. |
| Open re-review with commits since the last review | `delta` | As above. |
| Open re-review, **no** commits since the last review | `full` | Only reachable by the user declining Step 8's early-exit gate. See below. |
| Open, no prior review by `{CURRENT_USER}` | `full` | The whole pipeline. |

Store `{PR_MAP}[N].lane`. **Every step from Step 14 onward keys off it**, so the table must
be total: the four obvious rows left "open + a prior review by me + nothing landed
since" matching none of them, and the lane then stayed unset while later steps tested
`lane != full` and `lane == settled` against it. That degraded to the full pipeline —
safe, but the stated invariant was false, and an unset lane is one step away from an
unsafe default.

That row is `full` rather than an empty `delta` on purpose. It is reachable only when
Step 8's early-exit gate fired and the user chose to continue anyway; a `delta` scoped
to an empty compare would then analyse nothing, which is not what someone who just
declined "there is nothing new here" is asking for.

A settled PR produces one line in the Step 21 table and nothing on the forge:

> #N — merged, no commits since my {verdict} on `{sha[:7]}` ({date}). Nothing new to review.

Never post a second APPROVE on a PR that already carries one and has not moved. If the
user wants a comment anyway, post one top-level note — no inline comments, no subagent.
On the nine-PR batch of 2026-09-14 (WOO-556) six PRs were settled by this test and each
still got a full analysis subagent.

**Mid-flight merge** — Step 23's stale-fetch guard re-runs this classification as its
first check (see Step 23, "State re-check"). A PR that merges *during* the review
(portaliq#513, 2026-09-11) becomes settled at that moment: no inline comments, no
verdict, one top-level closing comment, and the findings offered as a follow-up PR from
a fresh branch.

---

## Step 8: Fetch Re-review Context (re-review only)

Skip this step unless `{IS_REREVIEW}` is true.

**Run the early-exit check before opening the reference.** One call answers it:

```bash
# new commits since the last review? (github; §3.4 for the other hosts)
gh api "repos/{OWNER}/{REPO}/compare/{LAST_REVIEWED_SHA}...{HEAD_SHA}" \
  --jq '{commits: (.commits|length), files: (.files|length)}'
```

Zero commits **and** no new PR-level comments or replies since
`{LAST_REVIEW.submitted_at}` → the gate fires; ask via AskUserQuestion whether to
stop, and do not read the reference at all. Only when the answer is "continue" does
the full protocol below earn its context.

**Pool mode**: no prompt. When the gate fires, write `result.json` with
`verdict: "SETTLED"` and stop (one review per head).

Follow the full fetch protocol in [references/re-review-context.md](references/re-review-context.md). Store results as `{PREV_REVIEW_COMMENTS}`, `{PREV_REVIEW_VERDICT}`, `{COMMITS_SINCE_REVIEW}`.

**This step contains an early-exit gate.** If there are no new commits, no new PR-level comments, and no replies to your prior review comments since `{LAST_REVIEW.submitted_at}`, the protocol uses AskUserQuestion to recommend stopping (with an option to continue anyway). This gate fires BEFORE Step 10 — do not ask for strictness mode until it has been checked.

---

## Step 9: Classify PR Sensitivity

Scan changed files for auth / OAuth / session / token / RBAC / permission / CI-CD / Dockerfile / secrets / SSO signals. Set `{IS_SECURITY_SENSITIVE}=true` and `{SECURITY_SIGNALS}=[...]` accordingly. Used by Step 10 (Strict recommendation) and Step 11 (persistence-audit offer) — security-sensitive PRs always recommend Strict.

---

## Step 10: Recommend and Confirm Strictness Mode

Read [references/strictness-modes.md](references/strictness-modes.md) for the full
behaviour of each mode.

**Recommend a mode per PR** based on PR metadata (use `{IS_SECURITY_SENSITIVE}` from Step 9):

| Signal | Recommended mode |
|--------|-----------------|
| `{IS_SECURITY_SENSITIVE}` is true (auth, RBAC, permissions, …) | **Strict** |
| PR size >500 additions OR >15 files changed | **Thorough** |
| Re-review with only small new commits | **Quick** |
| Hotfix, config tweak, or <50 additions | **Quick** |
| Anything else | **Standard** |

Use AskUserQuestion to confirm. For single PR: "How strictly should I review PR #{PR_NUMBER} — {title}? I recommend **{RECOMMENDED_MODE}** based on {brief reason}." For batch: if all recommendations match, ask once; if they differ, show a per-PR table and offer "Use recommended per PR" or a single override mode (Quick / Standard / Thorough / Strict).

**PRs added mid-flow — batch the confirmations.** When the user adds a new PR while an earlier one is already past its strictness confirmation (e.g. `/review-pr 628` then a follow-up message with #630), bundle the outstanding decisions into ONE AskUserQuestion call: strictness for the new PR + `{AGENT_MODEL}` (now that batch mode is triggered) + any other pending confirmation. Do not ping the user three times when the recommendations are unambiguous and could be presented together. If the recommendations are ambiguous or the PRs differ in shape, keep them separate.

**This step is mandatory — never skip it, even for re-reviews or tiny fix commits.** The recommendation changes based on signals; the confirmation question does not get omitted.

**Pool mode** is the one exception: no question. Count the hand-written lines and take
the mode from the depth-by-size table in [references/pool-mode.md](references/pool-mode.md) §3:
under 200 lines Standard without a subagent, 200 to 1,000 Standard with one, 1,001 to
2,000 or security-sensitive (access control, migrations) Thorough, above 2,000 no
line-by-line review but `CHANGES` asking for a split. Pool mode never picks Strict.

Store `{PR_MAP}[PR_NUMBER].strictnessMode` per PR (or the override for all PRs).

---

## Step 11: Offer Persistence Audit (security PRs only)

Skip unless `{IS_SECURITY_SENSITIVE}` is true, and always in pool mode (the PR is reviewed at Thorough instead). Full protocol in [references/persistence-audit-integration.md](references/persistence-audit-integration.md). Store choice as `{PERSISTENCE_AUDIT_ACTION}` (inline | top-level | show-first | skip).

---

## Step 12: Stage the Diff

**Lane gate (from Step 7).** `settled` PRs never reach this step. On the `delta`
lane, the analysis input is the compare diff **only** — do not stage the full PR
diff "for context". A re-review's scope is what changed since the last review; the
rest was already reviewed and re-reading it is what makes round three cost as much
as round one.

For each PR in `{PR_LIST}` (parallel in batch mode), save the diff for analysis using the per-platform command from [references/git-host.md](references/git-host.md) §3.3:

- **github** — `gh pr diff {PR_NUMBER} --repo {OWNER}/{REPO} > /tmp/pr-{N}-diff.txt`
- **gitlab** — `glab mr diff {PR_NUMBER} -R {OWNER}/{REPO}` or `GET projects/{ID}/merge_requests/{N}/changes`
- **gitea / codeberg** — `curl .../api/v1/repos/{O}/{R}/pulls/{N}.diff` (raw unified diff)

**Pool mode**: `gh pr diff` resolves the PR over GraphQL, which pool tokens cannot use. Fetch it over REST instead: `gh api -H "Accept: application/vnd.github.v3.diff" repos/{OWNER}/{REPO}/pulls/{PR_NUMBER} > /tmp/pr-{PR_NUMBER}-diff.txt` (the mega-PR fallback below still applies).

**Mega-PR fallback** (>~300 files on github): `gh pr diff` and `Accept: application/vnd.github.v3.diff` both return HTTP 406 `too_large`. Use the paginated files API and concatenate the per-file `.patch` blobs — they preserve `@@ -old +new @@` headers:

```bash
gh api --paginate "repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/files" \
  --jq '.[] | "=== FILE: \(.filename) (status=\(.status), +\(.additions)/-\(.deletions)) ===\n\(.patch // "(no patch — binary)")\n"' \
  > /tmp/pr-{PR_NUMBER}-diff.txt
```

GitLab / Gitea both support `?per_page=N&page=N` on the files endpoints — paginate the same way when the diff is large.

For a **re-review**: also save the diff of only the new commits using the platform's compare endpoint (`repos/.../compare/{A}...{B}` on github+gitea; `projects/.../repository/compare?from={A}&to={B}` on gitlab) to `/tmp/pr-{N}-new-diff.txt`.

**Fix-commit-window override**: when the author both pushed fix commits AND merged the base branch in, the `LAST_REVIEWED_SHA…HEAD_SHA` window contains hundreds of unrelated files. Use `compare(fix_commit_parent, fix_commit)` instead to isolate the author's intentional changes. Pick this when `{NEW_COMMITS}` contains a clearly-named fix commit plus a separate `Merge branch '…'` commit.

If a specific file's diff is needed during analysis, extract it: `sed -n '/^diff --git a\/{PATH}/,/^diff --git/p' /tmp/pr-{N}-diff.txt | head -200`.

---

## Step 13: Fetch PR Commit List

Skip if `{IS_REREVIEW}` is true (Step 8 already fetched the list). Otherwise fetch the commit list using the per-platform call from [references/git-host.md](references/git-host.md) §3.4 → store as `{PR_COMMITS}` for use by Step 14.

---

## Step 14: Fetch Merged PR Context

**Skip when `lane != full`, and in pool mode below Thorough.** Merged-PR context answers "was this already discussed
elsewhere?" — a question that was answered in round one and whose answer does not
change between rounds.

**Reuse before fetching.** If `/tmp/pr-{PR_NUMBER}-merged-context.md` exists from an
earlier round on this PR, reuse it. Refetch only when the user asks or the file is
older than the PR's base-branch head.

Read [references/merged-pr-context.md](references/merged-pr-context.md) for the full fetch
protocol, context file format, and truncation rules.

Set `{HAS_MERGED_CONTEXT}=true` if any PRs were fetched, otherwise `false`.

---

## Step 15: Locate or Clone Repo for Deep Analysis

Always run, per PR. A local clone lets the analysis subagent (Step 19) use Read / Grep / Glob across the codebase to verify cross-file claims — much faster and more reliable than fetching files via API one by one.

**Pool mode**: no discovery, no prompt, no worktrees. Make a depth-1 clone at
`{HEAD_SHA}` in a fresh temp directory as in [references/pool-mode.md](references/pool-mode.md) §5,
and skip the rest of this step.

Follow the full discovery + always-ask + clone protocol in [references/repo-discovery.md](references/repo-discovery.md). The clone-and-checkout commands differ per platform (see [references/git-host.md](references/git-host.md) §3.12) — `gh repo clone` (github), `glab repo clone` (gitlab), `git clone https://{host}/{owner}/{repo}.git` (gitea). PR head ref fetch is also platform-specific: `pull/{N}/head` (github+gitea) vs `merge-requests/{N}/head` (gitlab).

Store on `{PR_MAP}[PR_NUMBER]`: `localRepoPath`, `isTmpClone`, `isUserOwnedClone`, `originalBranch`, `worktreePath` (see next block). Downstream: Step 16 needs `localRepoPath` non-null for gates; Step 19 passes it into the subagent brief; Step 22 reuses it. In batch mode, run discovery per PR (different repos → different clones).

### Batch mode — use worktrees so subagents can grep locally in parallel

When two or more PRs in `{PR_LIST}` share the same repo AND a local clone was discovered, create one `git worktree` per PR pinned to that PR's head SHA. Each Step 19 subagent gets its own isolated checkout — the subagent can `grep -rn` / `Read` / `Glob` freely without touching the other PR's branch, and without falling back to per-file `gh api /contents/...?ref=<sha>` round-trips. On ConductionNL/hydra#628 (2026-08-28) the subagent had a clone available but on the wrong branch, so it used `gh api` for every file read — 87 tool calls, ~45 min. Worktrees would have collapsed each read to a sub-second local grep.

```bash
# For each PR in {PR_LIST} where the clone is shared:
# Guard against clobbering a pre-existing user branch of the same name.
BRANCH="pr-{PR_NUMBER}-head"
if git -C {LOCAL_REPO_PATH} show-ref --verify --quiet "refs/heads/${BRANCH}"; then
  # User already has a branch by this name — use a unique suffix so cleanup
  # can only delete the branch WE created.
  BRANCH="pr-{PR_NUMBER}-review-$(date +%s)"
  CREATED_BRANCH=true
else
  CREATED_BRANCH=true
fi
git -C {LOCAL_REPO_PATH} fetch origin "pull/{PR_NUMBER}/head:${BRANCH}" 2>/dev/null || \
  git -C {LOCAL_REPO_PATH} fetch origin "merge-requests/{PR_NUMBER}/head:${BRANCH}"
git -C {LOCAL_REPO_PATH} worktree add /tmp/pr-{PR_NUMBER}-worktree "${BRANCH}"
# Capture the branch name for the cleanup step (referenced as ${worktreeBranch} below).
WORKTREE_BRANCH="${BRANCH}"
```

Store `worktreePath`, `worktreeBranch` (= `${WORKTREE_BRANCH}` from the block above), and `createdBranch` on `{PR_MAP}[PR_NUMBER]`. Pass `worktreePath` (not `localRepoPath`) into the Step 19 subagent brief in batch mode — the subagent then treats it as its working root. Cleanup in Step 26: `git -C {LOCAL_REPO_PATH} worktree remove --force /tmp/pr-{PR_NUMBER}-worktree` per PR (and `git -C {LOCAL_REPO_PATH} branch -D "${worktreeBranch}"` **only when `createdBranch == true`** — never delete a branch we didn't create).

Skip the worktree step when: single-PR run (the shared clone is fine, no parallel subagents to isolate) or the two PRs live in different repos (no sharing to conflict over). **Note**: even on a `/tmp/` temp clone, use worktrees when running two or more subagents in parallel — a shared checkout across parallel `git checkout` runs is a data race regardless of whether the clone is persistent or ephemeral. Worktrees on temp clones are cheap.

---

## Step 16: Run Mechanical Gates Against PR Diff

**Consume CI before re-running anything.** If the repo's CI ran the gate job (`quality`,
`Hydra Gates`, or equivalent) and concluded `success` on **exactly** `{HEAD_SHA}`, that is
the evidence a local run would produce: record `gateStatus = "passed"`,
`gateSource = "ci:<check>@<sha>"`, skip the local run. Both conditions are required —
the check's `head_sha` must match byte-for-byte (a green check on an earlier commit
proves nothing about this one), and only a **green** check may be consumed. A red gate
check still gets a local run before any finding is posted, because:

⚠️ **A gate failure on an already-tagged method is suspect.** `check_spec_coverage.py`
(gate 16) loses docblock association when a multi-line PHP attribute sits between the
docblock and the declaration — keepiq#678 (2026-09-11), where two of three reported
methods carried correct `@spec` tags. Reproduce before asking an author to fix one.

**Pool mode**: read the base branch's required checks (`gh api repos/{OWNER}/{REPO}/rules/branches/{BASE_REF}`).
All required gate checks completed green on exactly `{HEAD_SHA}` → consume them, no local
run, marker `gates ci`. Still running or red → run the gate runner locally, diff-scoped,
marker `gates ran`. Local run impossible → `gates skipped`. Commands in
[references/pool-mode.md](references/pool-mode.md) §4.

**Lane gate.** On the `delta` lane, scope the gate run to the delta's files, not the
full PR diff.

For each PR (sequential — shared clone), run the hydra-gates against the PR's head SHA,
scoped to the diff. Findings are pre-flagged into the analysis brief as confirmed 🔴
blockers so the analysis agent (Step 19) can focus on semantic issues.

Follow the full protocol in [references/mechanical-gates.md](references/mechanical-gates.md):

- Command: `bash scripts/run-gates-on-pr.sh {OWNER} {REPO} {PR_NUMBER} {BASE_REF}`.
- Exit-code semantics (0 = all pass; 1–13 = N gates failed; 97/98/99 = setup error → skip).
- Storage shape: `{PR_MAP}[PR_NUMBER].gateFindings = [{n, name, reason, file_lines, fix_skill}]`
  plus `gateStatus = "passed" | "failed" | "skipped"`.
- **Protected gates** (5, 7, 8, 9, 10, 11, 12, 13) — failures force `REQUEST_CHANGES`
  in Step 25 regardless of mode.
- **Unprotected gates** (1, 2, 3, 4, 6) — surface as 🔴 findings but follow normal
  strictness rules in Step 25.

---

## Step 17: Fix-Commit Delta Gates (re-reviews only)

Skip on first reviews, and in pool mode (the CI gate run on the new head covers it). On re-reviews with well-defined fix commits, run mechanical gates twice — at the LAST_REVIEWED_SHA and at the current HEAD — and diff the FAIL sets. Any new FAIL that appears only in the after-state is a **fix-commit regression**: the fix commit introduced a new gate failure that wasn't there before.

Full protocol in [references/fix-commit-delta-gates.md](references/fix-commit-delta-gates.md).

Store on `{PR_MAP}[PR_NUMBER]`: `preFixGates`, `postFixGates`, `fixCommitRegressions`. Regressions become `source: "fix-commit-regression"` findings, treated as `severity: blocker` regardless of Strict/Standard mode — they're the fix's fault by definition. Step 21's Re-review header highlights any regressions above the finding list.

---

## Step 18: Detect Content-Type Patterns and Stage Authoring Guides

**Pool mode**: run this step at Thorough only; at Quick and Standard the analysis works from the diff and the clone.

**Skip a pattern whose trigger files are untouched on this lane.** On the `delta`
lane, evaluate the triggers against the delta's file list, not the full PR's. A guide
staged for a file that has not changed since the last review buys nothing.

**Reuse before fetching.** Guides are cached at `/tmp/pr-{PR_NUMBER}-guides/`. If the
directory already holds the guide a trigger asks for, reuse it — canonical guides do
not change between two rounds of the same review. Refetch only when the directory is
absent.

Some file additions/modifications in the PR have canonical authoring guides in `Conduction/.github/docs/claude/` on Codeberg. For each pattern that matches the PR's file list, fetch the relevant guide into `/tmp/pr-{PR_NUMBER}-guides/` so the analysis subagent can compare the new content against the convention.
Run the detection + fetch protocol from [references/content-type-guides.md](references/content-type-guides.md). Triggers fire on additions AND modifications. Patterns: OpenSpec specs, ADRs (files AND free-text `ADR-\d{3}` mentions in PR body / docblocks / design.md — §8), Jira issue references (`WOO-536`-style keys or Atlassian URLs anywhere in the PR — §9), skill SKILL.md (Hydra: also requires `skill-level-overview.html` in the PR), docs, E2E tests, Vue components, migrations, CI/CD workflows, Dockerfiles, dependency manifests, i18n, app manifest.

The reference fetches canonical guides from `ConductionNL/.github/docs/claude/` over HTTPS — works regardless of `{PLATFORM}` since the guide URLs are absolute. When the org moves to Codeberg, point those at `https://codeberg.org/{org}/.github/raw/branch/main/...` instead.

Store outputs on `{PR_MAP}[PR_NUMBER]`: `stagedGuides`, `preflaggedFindings`, `inlineChecklists`, `resolvedAdrs` (§8), `jiraContext` (§9). Step 19's brief embeds all five. Network failures (404) are logged and skipped — they don't block the review. §8 and §9 fire **after Step 15** so the local-fallback / added-lines scan can read the checked-out clone.

---

## Step 19: Deep Analysis

**Skip entirely for `lane == settled` PRs** (Step 7). They have no analysis input.

**For batch mode**: spawn one analysis subagent **per PR in parallel** (all in a single
Agent tool call), each with `model: "{AGENT_MODEL}"` (from Step 1). Each subagent is
independent and receives only its own PR's data. Wait for all subagents to complete before
moving to Step 20. Store each subagent's findings in `{PR_MAP}[PR_NUMBER].findings`.

**Group by repo when the PRs are cheap to review.** One agent per PR reloads the same
repo context — conventions, checkout, guides — once per PR. When two or more PRs are in
the same repo AND every one of them is at Quick strictness **or** on the `delta` lane,
give one agent all of them: it loads the repo context once and reports a separate
findings block per PR. On the 2026-09-14 batch that is four agents instead of nine.

`lane` is only ever `settled` / `delta` / `full` (Step 7) and `{STRICTNESS_MODE}` is only
ever Quick / Standard / Thorough / Strict (Step 10). They are separate axes — there is no
"Quick lane", and the condition above tests one value from each.

Conditions, all required — a grouped agent is cheaper, not better:

- Same repo; every PR in the group is at Quick strictness or on the `delta` lane; at most
  4 per agent.
- **The budget in [references/analysis-brief.md](references/analysis-brief.md) is per PR,
  not per agent.** A grouped agent gets the sum of its PRs' caps — three Quick PRs in one
  agent is 36 tool calls, not 12 — and reports one `TOOLCALLS:` line for the group. Giving
  a grouped agent a single PR's budget is how a group silently reviews its last PR at a
  third of the depth.
- Never group a `full` lane, a Thorough/Strict PR, or a security-sensitive one — those
  keep the isolation the guardrails require.
- The brief names each PR's diff path and demands findings keyed by PR number. A finding
  posted on the wrong PR is a worse failure than a slow review.

**For single PR**: spawn one analysis subagent with `model: "{ORCHESTRATOR_MODEL}"` (inherits
the orchestrator model — no separate choice).

Run the analysis in an isolated context (a fresh general-purpose delegate).
Follow the full briefing and instruction template in [references/analysis-brief.md](references/analysis-brief.md).

**Pool mode**: under 200 hand-written lines the orchestrator reads the diff itself and
spawns no subagent. From 200 lines up, one subagent with the budget from
[references/pool-mode.md](references/pool-mode.md) §3 (Standard 30 tool calls, Thorough
80), working in the Step 15 clone, and told to end its report with a
`FILES_READ: <path>, ...` line and a `FILES_PARTIAL: <path> <hunks> (<reason>)` line per
file it read only in part, before `TOOLCALLS:`. Record both in `facts.json` (§6 of the
reference): a hand-written file left unread or read in part means no `APPROVE`.

---

## Step 20: Verify Subagent Load-Bearing Claims

Mandatory pass after Step 19 delivers subagent findings, before Step 21 presents them.

For every finding of `severity: blocker` in `{PR_MAP}[PR_NUMBER].findings`:

1. Extract the load-bearing factual claim.
2. **If the finding body already cites a `Verification:` line naming a command that meets the reusable-verifier test** — deterministic, read-only, and reaching no network beyond the forge API — copy the cited verifier into the comment body as-is and skip to item 4 below. The test is a property, not a fixed list of binaries; see [verify-subagent-claims.md](references/verify-subagent-claims.md) "The reusable-verifier test" for the rule and its deny-list. Otherwise run an orthogonal verifier (different grep / read / gate execution than the subagent used).
3. Capture the verifier's output.
4. If verification refutes the claim → downgrade the finding (drop or convert to concern) and log to `{PR_MAP}[PR_NUMBER].verifyLog`. If it holds → include the verifier-command output inline in the comment body so the author sees the check happened.

Full protocol, failure-mode catalogue, and integration recipe in [references/verify-subagent-claims.md](references/verify-subagent-claims.md).

**Spec-anchor resolve (part of this step).** For every `@spec openspec/...` tag in the diff (skip `@spec exclude`), resolve the file + fragment. Broken anchors become findings sourced by `source: "spec-anchor-resolve"`. Full protocol in [references/spec-anchor-resolve.md](references/spec-anchor-resolve.md). This is the review-pr equivalent of Juan Claude's mandatory spec-anchor resolver (see `hydra/agents/juan-claude-van-damme/behavior.md`).

---

## Step 21: Present Findings in Chat

Print a header — `### Analysis: #N — title  [Mode: ...]` for first review or `### Re-review: #N — title  [N new commits since ...]` for re-review — followed by 🔴 / 🟡 / 🟢 finding bullets. For batch mode: consolidated table first (PR | Title | Mode | CI | 🔴 | 🟡 | 🟢 | Verdict), then per-PR detail.

**Settled PRs still appear in the table.** They were dropped from `{PR_LIST}` in
Step 7, not from the report — a batch where six of nine PRs silently vanish reads as
a bug. **Build the table from the `{PR_MAP}` keys, not from `{PR_LIST}`** — `{PR_MAP}` is
populated in Step 4 and never pruned, so it is the only structure that still holds every
PR the user asked for. One row each, verdict column `settled`, findings columns `—`, and
the Step 7 note as the reason. They receive no verdict in Step 25 and nothing is posted for them.

CI banner appears only when `{failingChecks}` is non-empty — bold "Required checks failing" if any are required, plain "CI failing" otherwise. Pre-discussed findings get a `_(discussed in merged PR #N)_` suffix but stay in the list.

See [references/finding-presentation.md](references/finding-presentation.md) for the full format templates.

Use AskUserQuestion to confirm before posting. Single PR: "Post these findings and submit a formal review?" (Yes / Skip some / Edit first). Batch: "Post findings for all N PRs?" (Yes / Select PRs / Edit first / Cancel).

**Pool mode**: no chat presentation and no confirmation; the findings go straight to
`body.md` and `comments.json` (Steps 23 and 25).

---

## Step 22: Offer Local Testing (Optional)

After presenting findings, optionally test the PR's changes against a local clone before
submitting the verdict. Skip the rest of this step entirely if the user declines, and in pool mode.

For each PR in `{PR_LIST}` (or once-globally for batch mode):

1. **Detect testable layers** from `{PR_MAP}[PR_NUMBER].changedFiles` — backend
   (`.php`, `lib/`, `appinfo/`, `tests/`, …), frontend (`.vue`, `.ts`, `.js`, `.css`,
   `package.json`, `src/`, …), infra (`Dockerfile*`, workflows). If only docs/configs
   changed, skip Step 22.

2. **Ask via AskUserQuestion**: "PR #{N} touches {detected layers}. Test the changes
   locally before submitting the verdict?" — Yes / No / Per-PR (batch only). On No, skip.

3. **Reuse the Step 15 clone** if `{PR_MAP}[PR_NUMBER].localRepoPath` is set —
   no second prompt. If the user skipped Step 15, ask now (re-run the
   [references/repo-discovery.md](references/repo-discovery.md) protocol);
   re-route through Step 15's storage so cleanup is shared. If they still
   skip, abort Step 22 (testing needs a working copy).

   ⚠️ The PR head is already checked out from Step 15. Local testing
   typically runs against that checkout — if the user picked the
   "Use this clone" branch, switching back to verify pre-PR behavior
   means another branch switch (warn before doing so).

4. **Confirm Docker readiness** per section 3 of the reference. If Docker is down, ask
   whether to start it or have the user start it. For Nextcloud apps, locate the NC dev
   clone by walking up parents and matching `git remote get-url origin` against
   `*/nextcloud-docker-dev(.git)?` (not folder name — the clone may have been renamed).
   If found, offer to start the NC stack with `docker compose up -d nextcloud proxy` in
   that directory.

5. **Map layers to test skills**. Use the routing table in
   [references/local-testing.md](references/local-testing.md) (section 4) — feed in
   `{TESTABLE_LAYERS}`, `{IS_SECURITY_SENSITIVE}` (Step 9), and PR size signals. Mark
   each candidate as recommended or optional.

6. **Build a test plan** using the template in
   [references/local-testing.md](references/local-testing.md) (section 5): repo path,
   layers, fetch + checkout commands, dependency install, recommended `/test-*` skill
   invocations, and per-finding manual checks tied to Step 21's 🔴 list.

7. **Confirm via AskUserQuestion**: "Plan ready — proceed, edit, or cancel?" On Edit,
   take the user's revisions and re-present. On Cancel, fall through to Step 23.

8. **Execute the plan** step by step. Capture pass/fail/notes per step. Merge any new
   issues into `{PR_MAP}[PR_NUMBER].findings` (with `source: "local-test"`) so they
   become inline comments in Step 23. Add a one-line summary to the Step 25 verdict body.

---

## Step 23: Post Inline Comments

**Pool mode**: post nothing. Run the hunk pre-flight from
[references/post-inline-comments.md](references/post-inline-comments.md) on the findings,
write the anchored ones to `comments.json` (`[{path, line, side, body}]`, `[]` when none)
and keep the rest in the body only. The stale-fetch guard is the worker's: `review-queue.py post`
refuses when the head moved. Skip the rest of this step.

Skip if `{INLINE_COMMENT_COUNT}` is 0. The body format and resolution flow are platform-independent, but the posting endpoint differs — github + gitea/codeberg share the `reviews` endpoint with `comments[]` array (gitea uses `new_position`/`old_position` where github uses `line`+`side`), while gitlab requires a SHA triplet from `/versions` and uses `discussions` with a `position` object. See [references/git-host.md](references/git-host.md) §3.6 for the exact per-platform shapes.

**Stale-fetch guard** — Step 4's `{HEAD_SHA}`, commits-list **and PR state** can be 20+ minutes stale by the time Step 23 starts. Re-run the per-platform head-SHA query (§3.4 of git-host.md) once, just before the first `POST`, asking for `state` / `merged` in the same call — one request answers both halves. Then apply the two checks in order:

1. **State re-check — runs first, because it can make the SHA check moot.** If the PR is no longer open **and** no commits landed after `{lastReview.submitted_at}`, re-apply the Step 7 table: the PR is `settled` as of now. Set `{PR_MAP}[N].lane = "settled"`, post **no** inline comments, and skip Step 25 for this PR. Post one top-level closing comment instead:

   > This PR merged while the review was in progress. Not posting inline comments on merged code — findings below are offered as a follow-up, not as blockers.
   >
   > {🔴/🟡 findings, one line each, or "Nothing blocking was found."}

   Offer the findings as a follow-up PR from a fresh branch. If the PR is non-open but commits *did* land after the last review, it is `delta`, not `settled` — proceed to check 2 and post normally.

2. **SHA drift.** If either `head_sha` or commits-count has moved, fetch `compare(cached_head, new_head)`, drop already-resolved findings, then proceed against the new SHA.

Full procedure + recovery recipe (inline-edit + verdict-body PUT) in [references/post-inline-comments.md](references/post-inline-comments.md) "Stale-fetch guard".

Follow the full posting protocol in [references/post-inline-comments.md](references/post-inline-comments.md) — applies on all platforms, with the per-platform endpoint substitution from §3.6.

---

## Step 24: Resolve Prior Threads (re-reviews only)

**Always run on re-reviews — does NOT depend on `{INLINE_COMMENT_COUNT}`.** Skip on first reviews.

**Pool mode**: no GraphQL and no resolve call. Apply the author-of-thread split below, and
write one `{"comment_id": <id>, "body": "/resolve"}` per `{RESOLVED_SELF}` thread to
`replies.json`; `{RESOLVED_OTHER}` threads are named in the body instead. The worker
posts the replies, and the `resolve-review-threads` workflow resolves them.

**Author-of-thread rule (platform-independent — hard invariant, applied before any resolve call).** For every candidate in `{ADDRESSED}` (the set of prior findings verified as addressed by `{HEAD_SHA}` — built in Step 8 per [references/re-review-context.md](references/re-review-context.md)), look up the author of the thread's top-level comment and split:

- `{RESOLVED_SELF}` — top-level comment authored by `{CURRENT_USER}` (a prior review comment left by whoever is now running `/review-pr`). These threads are ours to close.
- `{RESOLVED_OTHER}` — top-level comment authored by anyone else (a co-reviewer, or the PR author when we're not them). These threads are NOT ours to close, even when the fix commit addresses the finding — a maintainer's thread is theirs to resolve.

**The split is by the API's author field, never by attribution inside the body.** A *relayed* review — findings someone gave over Slack or in a call, posted to the PR by `{CURRENT_USER}` with "reviewed by X" in the text — is `{RESOLVED_SELF}`: we own the thread we opened, and the original reviewer will review in their own account. Reading the body's attribution instead sorts every one of those into `{RESOLVED_OTHER}` and leaves the whole review unresolvable by anyone, since the named reviewer has no thread to resolve. Observed on hydra#657 (2026-09-15): eight relayed threads, all authored by `{CURRENT_USER}`, all left open.

For every thread in `{RESOLVED_OTHER}`, post one acknowledgment reply and leave the thread open:

> ✅ Addressed in `{SHA[:7]}`: {one-sentence explanation, linking the change or commit}. Leaving open for {AUTHOR_REF} or the PR owner to resolve.

`{AUTHOR_REF}` is `@{original_author}` when the login is non-null, else the literal string `the original commenter` — GitHub's `Actor.login` returns `null` on deleted / ghosted accounts, and `@null` is a real username on GitHub that would get pinged.

Do **not** call the resolve mechanism on `{RESOLVED_OTHER}`. Resolving someone else's comment misrepresents their agreement — a resolved thread reads as "the commenter confirms this is addressed," and only the commenter (or the PR owner as the thread's steward) can honestly signal that. Rule anchor: Remko's ask 2026-09-03 after the skill resolved bbrands02's threads on keepiq PRs #599/#600/#601 and nextcloud-vue #936; per-comment reply plus author-hand-off is the netter fix.

The verdict-decision rule is platform-independent: on APPROVE, resolve every thread in `{RESOLVED_SELF}` and reply-only on `{RESOLVED_OTHER}`. On REQUEST_CHANGES, resolve `{RESOLVED_SELF}` and reply-only on `{RESOLVED_OTHER}` (leave `{STILL_OPEN}` open — they ARE the blockers). Re-query unresolved count after the loop; `{RESOLVED_OTHER}` legitimately stays in the unresolved count — warn the user before submitting the verdict only when something OTHER than `{RESOLVED_OTHER}` ∪ `{STILL_OPEN}` remains unresolved.

What differs per platform is the *mechanism* (see [references/git-host.md](references/git-host.md) §3.8):

- **github** — ConductionNL rulesets enforce `required_review_thread_resolution: true`. Fetch each thread's top-level `author.login` in the same GraphQL query that lists unresolved threads, split into `{RESOLVED_SELF}` / `{RESOLVED_OTHER}`, then call `resolveReviewThread` on `{RESOLVED_SELF}` only. For `{RESOLVED_OTHER}`, post replies via `POST /pulls/{N}/comments/{comment_id}/replies`. Full protocol in [references/post-inline-comments.md](references/post-inline-comments.md) "Resolve prior threads (re-review)". **Reviewer-without-write-access caveat**: `resolveReviewThread` requires `write` (or `triage`) on the repo — a user invited as a reviewer only gets `FORBIDDEN`. The reference's "FORBIDDEN" decision tree handles this. Do not retry — permissions don't change between two requests. **PR-author + rule collision**: when `{CURRENT_USER} == pull_request.user.login` and every candidate is `{RESOLVED_OTHER}` (every prior comment came from co-reviewers), the resolve loop is empty by design — the reply pass IS Step 24's output. `required_review_thread_resolution: true` still blocks merge until the maintainer clicks Resolve; that's the intended trade-off, not a skill bug.
- **gitlab** — `PUT projects/.../merge_requests/{N}/discussions/{id}?resolved=true` on `{RESOLVED_SELF}`. For `{RESOLVED_OTHER}`, post a reply note in the same discussion via `POST projects/.../merge_requests/{N}/discussions/{id}/notes`. The project's "All threads must be resolved" toggle is the merge-gate equivalent.
- **gitea / codeberg** — `PullReviewComment.resolver` is read-only over REST; the web form `POST /<owner>/<repo>/issues/resolve_conversation` works via browser session cookies. Follow the end-to-end procedure in [references/codeberg-thread-resolve.md](references/codeberg-thread-resolve.md). Apply the same author-split — resolve `{RESOLVED_SELF}` via the cookie flow; for `{RESOLVED_OTHER}` post a top-level `POST /issues/{N}/comments` ack per `reference_codeberg_reply_endpoint` (the inline-reply endpoint returns 405 on Codeberg). Resolution is hygiene on Codeberg (APPROVE alone unblocks merge), but the skill must still propose the cookie flow on every re-review with non-empty `{RESOLVED_SELF}`. Fall back to a verdict-body note only when the user declines.

**Codeberg scope rule** — the candidate set is not limited to `{LAST_REVIEW_ID}`'s comments. Walk every review on the PR (`GET .../pulls/{N}/reviews`), then for each `review_id` fetch `/reviews/{review_id}/comments` and treat any comment with `resolver == null` and finding addressed by `{HEAD_SHA}` as a candidate. See [references/codeberg-thread-resolve.md](references/codeberg-thread-resolve.md) Step 1. The author-split rule above then partitions the union across ALL reviewers into `{RESOLVED_SELF}` / `{RESOLVED_OTHER}`; do not pre-filter reviews by `r['user']['login'] == {CURRENT_USER}` — that would silently drop co-reviewer threads that should get an ack reply.

---

## Step 25: Submit Formal Review

**Skip any PR whose lane is `settled`** — whether it was settled in Step 7 or became
settled in Step 23's state re-check. A settled PR gets a table row and, in the mid-flight
case, one closing comment; it never gets a verdict.

**Pool mode**: submit nothing and write no body by hand. Record what the session read
and found in `facts.json`, then run `scripts/pool-body.py` as in
[references/pool-mode.md](references/pool-mode.md) §6-7: it reads the PR's files and
required checks from the API, derives the verdict (`APPROVE`, `CHANGES`, `FIXED`,
`PROGRESS` or `HOLD`; never `APPROVE` over an unread hand-written file, or over a red
required check unless that check is red on the base head too) and writes `body.md` with the marker line, or `hold.md` when nothing is posted.

Determine event type based on `{STRICTNESS_MODE}` (full rules in [references/strictness-modes.md](references/strictness-modes.md)):

| Mode | Verdict |
|------|---------|
| Quick | APPROVE unless definite 🔴 blockers |
| Standard / Thorough | REQUEST_CHANGES if 🔴; else APPROVE |
| Strict | REQUEST_CHANGES if any 🔴 OR 🟡 |

**Verdict overrides** force REQUEST_CHANGES: non-empty `{failingRequiredChecks}` (CI override) and any failure on the protected mechanical-gate list 5/7/8/9/10/11/12/13.

**Submit per platform** — use [references/git-host.md](references/git-host.md) §3.7:

- **github** — `POST repos/.../pulls/{N}/reviews` with `event=APPROVE` or `REQUEST_CHANGES`.
- **gitea / codeberg** — same endpoint shape, same `event` strings (mirror of GitHub), with **one exception**: when the reviewer equals the PR author (`{CURRENT_USER} == pull_request.user.login`), Codeberg returns HTTP 422 on `event=APPROVED` or `event=REQUEST_CHANGES` (see `reference_codeberg_self_approve_blocked` in memory). Submit with `event=COMMENT` instead and lead the body with `## Verdict: <APPROVE|REQUEST_CHANGES> (<mode>) — self-review posted as COMMENT (Codeberg blocks self-APPROVE)` so the human-readable verdict is preserved. `comments[]` batching stays unchanged — one `POST /reviews` still delivers verdict + all inline comments in a single call (not affected by the 6/5min comment rate-limit, per `reference_codeberg_comment_ratelimit`).
- **gitlab** — has no REQUEST_CHANGES verdict. Map APPROVE to `POST .../approve`; map REQUEST_CHANGES to `POST .../unapprove` + a top-level `notes` comment prefixed `**REQUEST_CHANGES** — N blocker(s) require fixes`. Surface this to the user once: "GitLab has no REQUEST_CHANGES verdict — posting un-approve + body comment instead."

For re-review: also consider `{STILL_OPEN}` prior comments. If all prior blockers are resolved and no new ones exist, lean toward APPROVE (per mode).

### Verdict-form decision (re-review)

Three independent state fields drive the right verdict shape — `reviewDecision`, thread `isResolved`, and CI gates. Match the verdict to which subset is unresolved:

| State at re-review | Right action |
|---|---|
| All blockers resolved (code + CI + threads) | Submit APPROVE + run Step 24's protocol: resolve `{RESOLVED_SELF}`, reply-only on `{RESOLVED_OTHER}`. APPROVE alone does NOT flip `isResolved`. |
| All resolved EXCEPT CI / branch-protection / process gates | Skip Step 25. Run Step 24 (resolve `{RESOLVED_SELF}`, reply on `{RESOLVED_OTHER}`). Post one brief PR-level status comment summarising what's fixed and that only CI/process blockers remain. Don't repeat REQUEST_CHANGES for substantively the same reasons. |
| Partial-verification continuation — prior pass replied to *some* findings before stopping; no new commits in the gap | Quick mode. Verify the un-replied findings against the existing fix commit; post the missing replies; submit APPROVE if clean and run Step 24 on **every** still-`isResolved: false` thread the author-split rule assigns to `{RESOLVED_SELF}` (co-reviewer threads still get an ack reply, not a resolve). |
| Code blockers still open (substantive `{STILL_OPEN}`, protected-gate failures, new findings this pass) | REQUEST_CHANGES per the strictness-mode table. Resolve `{RESOLVED_SELF}` in Step 24, reply-only on `{RESOLVED_OTHER}`; leave `{STILL_OPEN}` open — they ARE the blockers. |

Verdict-body wording (one or two sentences max, with markdown links to inline comments) lives in [references/strictness-modes.md](references/strictness-modes.md).

**Marker line (every verdict body, every platform).** The body's last line is exactly:

```
review-pr {SKILL_VERSION}: strictness {STRICTNESS_MODE}, {INLINE_COMMENT_COUNT} findings inline, gates {ran|ci|skipped}
```

`{SKILL_VERSION}` is `git -C .claude/skills/review-pr log -1 --format=%h -- .` (the SHA Step 27 records), or `unversioned` when the skill runs from a copy outside git; pool mode resolves it as in [references/pool-mode.md](references/pool-mode.md) §8. `{STRICTNESS_MODE}` is the mode confirmed in Step 10 (`Quick`, `Standard`, `Thorough` or `Strict`), `{INLINE_COMMENT_COUNT}` the number of comments Step 23 posted (in pool mode, the entries in `comments.json`), `gates ran` when Step 16 ran the mechanical gates, and `gates ci` when it consumed green required gate checks on exactly `{HEAD_SHA}` instead. Pipelines that post the verdict on the skill's behalf check for this line and refuse an approval without it.

---

## Step 26: Clone Cleanup (if Step 15 cloned)

Skip in pool mode (the clone sits in the run's own temp directory).

If any PR has `{PR_MAP}[PR_NUMBER].localRepoPath` set, apply the cleanup
protocol in [references/repo-discovery.md](references/repo-discovery.md) §5:

- **`isUserOwnedClone == true`** → ask whether to restore the original branch
  with `git checkout {originalBranch}` in the user's local clone. This is a
  safe, reversible op — execute on Yes.
- **`isTmpClone == true`** → **DO NOT attempt removal yourself.** Both
  `Bash(rm -rf:*)` and `Bash(rm -Rf:*)` are in the global deny-list at
  `~/.claude/settings.json`, and the auto-classifier also blocks `find … -delete`
  on destructive paths even after the user confirms via AskUserQuestion. Print
  a copy-paste block instead — see [references/repo-discovery.md §5](references/repo-discovery.md)
  for the exact wording.
- **User-supplied non-/tmp clone path** → no cleanup prompt (we don't manage
  the user's persistent workspace).

In batch mode, group the copy-paste block by unique `localRepoPath` so the user
gets a single `rm -rf path1 path2 …` line covering every clone, not one per PR.

**Worktree cleanup** — if Step 15 created per-PR worktrees under `/tmp/pr-*-worktree`, remove each via `git -C {LOCAL_REPO_PATH} worktree remove --force /tmp/pr-{PR_NUMBER}-worktree` (which IS whitelisted; unlike `rm -rf`). The `--force` is required because subagents routinely leave artifacts inside the worktree (test output, gate reports, staged `/tmp/pr-N-guides/` copies) — without it Git errors out with `fatal: '...' contains modified or untracked files, use --force to delete it`, the worktree persists, and the next run's `worktree add` collides. On ephemeral `/tmp/pr-*-worktree/` paths `--force` is safe: we created them, nothing outside the review skill owns anything inside.

Delete the temporary branch afterwards, **only when `createdBranch == true`** on `{PR_MAP}[PR_NUMBER]`: `git -C {LOCAL_REPO_PATH} branch -D "${worktreeBranch}"`. Never delete a branch the review didn't create — that would trash a user branch of the same name if the guard in Step 15 picked a unique suffix.

Run these directly without a copy-paste prompt — `git worktree remove --force` on an ephemeral `/tmp/` path is safe and reversible via `git worktree add` from the same commit.

---

## Step 27: Record the Run

One command, at the very end, after the verdict is submitted:

```bash
python3 .claude/skills/review-pr/scripts/skill-metrics.py record \
  --skill review-pr --mode {STRICTNESS_MODE}
```

It reads this session's transcript, sums the token usage the API reported, adds each
subagent's own spend from `subagents/agent-*.jsonl`, counts the PRs off the invocation,
tags the row with the skill's git SHA, and appends **one line** to
`~/.claude/metrics/skill-runs.jsonl` — outside the repo, so measurement output never
lands in git.

Pass `--prs {N}` **only** when the run covered a different number of PRs than the
invocation names (e.g. the user dropped one mid-flow). Otherwise leave it off: the
derivation is the default precisely so the field cannot be forgotten, which is how 69
of the first 78 rows ended up with no PR count and left the whole baseline
unnormalised.

`skill-metrics.py report` compares runs by skill version on **median per PR**;
`skill-metrics.py backfill` recovers PR counts and subagent spend for rows recorded
before those existed (with `--recompute` / `--dedupe` as one-off repairs); `skill-metrics.py footprint` measures a skill edit without running
a review at all. Method and caveats in [references/metrics.md](references/metrics.md).

Skip only when the run never reached Step 21 — there is nothing to compare — and in pool mode.

---

## Capture Learnings

Three stages. The point of the ladder is that the end state of a confirmed learning
is a **rule in the skill**, not a bullet in a growing file.

1. **First-time observation** → append to [learning-candidates.md](learning-candidates.md) as `- YYYY-MM-DD: <observation> [1/3 confirmations]`. Increment the count when it recurs. **Delete it if it is not at 3/3 within 30 days** — that clause is load-bearing, and the file had April and June entries still sitting at 1/3 in September.
2. **Confirmed** (3+ confirmations, resolves a measured eval failure, or the user confirms in-session) → write the rule into the step or reference it governs, and add a one-line entry to [learnings-index.md](learnings-index.md) pointing at where it now lives.
3. **Narrative worth keeping** (the incident, the numbers, why the obvious fix was wrong) → [learnings-archive.md](learnings-archive.md). Read on demand, never at session start.

**Size rule, both files**: three sentences maximum. The reusable part is the rule; the
story belongs in the archive. Entries of 1,300–1,900 characters are how `learnings.md`
reached 28k tokens while carrying an instruction to re-read it every session — one
nobody could afford, and which measurement showed was not being followed.

---

## Guardrails

Full rationale, incident refs, and verification recipes in [references/guardrails.md](references/guardrails.md).

- One comment per finding. Never post outside-diff, duplicate, or cross-repo without explicit confirmation.
- Never submit COMMENT and REQUEST_CHANGES/APPROVE in one API call — inline comments go in a COMMENT review, verdict is a separate call.
- Never skip isolated analysis for PRs >5 files (pool mode under 200 hand-written lines excepted, see Step 19).
- Never fabricate findings — APPROVE with empty list when clean.
- Verify author "pre-existing / out-of-scope" deferrals against the diff.
- Verify group completeness — where else in the PR's diff does the same pattern appear?
- Constructor-signature or precondition-guard changes → grep `tests/` for every `new <Class>(` and matching `->method('<check>')` stub. Full recipe in [references/constructor-safety-checks.md](references/constructor-safety-checks.md).
- Grep-verify negative-existence and trailing-newline claims before posting — see [references/guardrails.md](references/guardrails.md) "Trailing-newline protocol". Skipping this is the single biggest source of false-positive 🔴s.
- Quick mode: uncertain → 🟡. Strict mode: uncertain → 🔴.

[learnings-index.md](learnings-index.md) is the one-line-per-rule list of cross-PR
rules — thread resolution, deferral verification, mega-PR diff fetching. **139 rules,
~9.2k tokens**, of which 17 carry a `→` pointer at the step or reference that enforces
them; the rest name no location because their source entry names none, and a pointer
invented here would be worse than its absence. Reach for
[learnings-archive.md](learnings-archive.md) (~30k) only when you need the incident
behind a rule.

Those numbers are measured, not aspirational — this paragraph claimed "one-screen" and
"~1k tokens" for a file that was 4.5× that even while 48 of its 139 rules were cut off
mid-sentence. **Whether 139 rules belong in a session-start read at all is an open
question**: most are already codified in the step or reference that enforces them, and
an index that repeats what the skill already does is cost without instruction. Pruning
it is an editorial pass, not a mechanical one, so it is deliberately not done here.
