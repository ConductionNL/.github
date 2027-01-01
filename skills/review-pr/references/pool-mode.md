# Pool Mode

Unattended review for the cloud worker pool. The skill reviews one PR, asks nothing,
posts nothing, and writes its verdict body and inline comments to files. The worker
posts them with `bin/review-queue.py post` (ConductionNL/openregister branch
`sig-pipeline/state`), which adds the `Reviewed by <worker> at <sha>.` line.

Interactive use by a person is unchanged: without the selector below, every step runs
as written in SKILL.md.

---

## 1. Selecting it

Pool mode is on when **either** holds:

- the arguments contain the bare token `pool`, e.g. `review-pr ConductionNL/dossiq#812 pool`;
- the environment has `REVIEW_PR_MODE=pool` (check once: `echo "${REVIEW_PR_MODE:-}"`).

The argument wins over the environment: `interactive` in the arguments turns pool mode
off even when the variable is set. Store `{POOL_MODE}=true|false`.

Optional tokens after the PR reference, in any order:

| Token | Meaning |
|---|---|
| `pool` | Select pool mode |
| `out=<dir>` | Output directory (default below) |
| `strictness=<Quick\|Standard\|Thorough>` | Override the size table upward only; a lower value than the table gives is ignored |

Pool mode reviews **exactly one PR**. When more references are given, review the first
and list the others under `ignored:` in `result.json`.

---

## 2. What is skipped and what is kept

| Step | Pool mode |
|---|---|
| Model recommendation | Kept: a Haiku orchestrator stops and writes `result.json` with `verdict: "NONE"`, `reason: "haiku"`. |
| 1 Analysis agent model | Skipped (single PR; the subagent inherits the orchestrator model). |
| 2 Parse references | Kept, and also accepts `<owner>/<repo>#<n>`. |
| 3 Platform | Kept (GitHub only in the pool; `gh api`, REST only). |
| 4 Metadata, re-review, CI | Kept, REST only (`gh api`, never `gh pr view` or GraphQL). A merged or closed PR is not asked about: it stops with `verdict: "SETTLED"`. |
| 5 Batch pre-check | Skipped (one PR). |
| 6 Quality pre-check | Kept as a check, without the prompt or the top-level comment: a missing or stub description on a non-trivial PR is a 🟡 finding in the body. |
| 7 Settled-PR gate | Kept. |
| 8 Re-review context | Kept, without the prompt: zero commits since my last review on this head stops with `verdict: "SETTLED"` (one review per head). |
| 9 Sensitivity | Kept. |
| 10 Strictness | No prompt: the size table in §3 decides. |
| 11 Persistence-audit offer | Skipped. A security-sensitive PR is reviewed at Thorough instead. |
| 12, 13 Diff and commits | Kept. |
| 14 Merged-PR context | Thorough only. |
| 15 Repo discovery | Replaced by the shallow clone in §5. No discovery, no worktrees. |
| 16 Mechanical gates | CI first, local run only as a fallback (§4). |
| 17 Fix-commit delta gates | Skipped: the CI gate run on the new head covers it. |
| 18 Guides and ADRs | Thorough only. |
| 19 Analysis subagent | By size (§3), with a call budget. |
| 20 Claim verification | Kept, every 🔴. |
| 21 Present findings | No prompt; the findings go to the body file. |
| 22 Local testing | Skipped. |
| 23 Inline comments | Written to `comments.json`, not posted. The hunk pre-flight is kept. |
| 24 Resolve threads | No GraphQL: thread authors come from REST `pulls/{N}/comments` (`user.login`, `in_reply_to_id`). Addressed threads of my own go to `replies.json` as `/resolve` replies. |
| 25 Verdict | Written to `body.md` and `result.json`, not submitted. |
| 26 Cleanup | Skipped (the clone lives in the run's own temp directory). |
| 27 Metrics | Skipped. |

---

## 3. Depth by size

Count **hand-written lines**: additions plus deletions over the PR's files, leaving out
the same files the 1,000-line PR rule leaves out.

```bash
gh api --paginate "repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/files?per_page=100" \
  --jq '.[] | select(.filename | test(
      "(^|/)(composer\\.lock|package-lock\\.json|yarn\\.lock|pnpm-lock\\.yaml)$"
    + "|(^|/)sigrid[^/]*\\.ya?ml$|^tools/sig/deptrac/areas\\.yaml$|(^|/)l10n/"
    + "|baseline[^/]*\\.(xml|neon|json|txt)$|(^|/)\\.phpcs-baseline"
    + "|(^|/)__snapshots__/|\\.snap$|-snapshots/"
    + "|^js/|^dist/|(^|/)dist/") | not) | .additions + .deletions' \
  | awk '{s+=$1} END {print s+0}'
```

Store `{HAND_LINES}` and the list of excluded files (they appear as "not read
(generated, lock or build output)" in the body).

| Hand-written lines | Strictness | Analysis | Subagent budget | Minutes a worker needs |
|---|---|---|---|---|
| under 200 | Standard (Quick only for a Dependabot patch or minor bump) | Orchestrator reads the diff itself, no subagent | none | 10 |
| 200 to 1,000 | Standard | One analysis subagent | 30 tool calls, report ≤ 400 words | 20 |
| 1,001 to 2,000 | Thorough | One analysis subagent | 80 tool calls | 35 |
| security-sensitive, access control or migrations, any size up to 2,000 | Thorough | One analysis subagent | 80 tool calls | 35 |
| above 2,000 | none | No line-by-line review | none | 5 |

Security-sensitive is Step 9's `{IS_SECURITY_SENSITIVE}`; migrations are files under
`lib/Migration/` or `migrations/`. Pool mode never picks Strict by itself.

The orchestrator-only row overrides the guardrail "never skip isolated analysis for PRs
above 5 files": under 200 lines the diff fits in the orchestrator's own context.

**Above 2,000 lines.** When the PR was opened at or after 2026-12-30T20:00:00Z and is
not a promotion PR, do not review it line by line. Write `verdict: "CHANGES"` with a body
that gives the count, asks for a split, and proposes one from the file list (group the
files into steps of at most 1,000 hand-written lines each, in an order that builds). Older
PRs and promotion PRs are reviewed at Thorough across runs (§7). A promotion PR is one
whose base is `main` or a stable branch and whose head is `development`, `beta` or a
`feature/*` stream branch.

---

## 4. Gates: CI first

Read the required checks for the base branch once:

```bash
gh api "repos/{OWNER}/{REPO}/rules/branches/{BASE_REF}" \
  --jq '[.[] | select(.type=="required_status_checks") | .parameters.required_status_checks[].context] | unique'
```

Then read the check-runs on exactly `{HEAD_SHA}` (Step 4 already fetched them; dedupe by
name, latest `completed_at`).

| State of the required gate checks on `{HEAD_SHA}` | Action | Marker `gates` |
|---|---|---|
| All completed and `success` (or `skipped` by a path filter) | Consume them, no local run. Record `gateSource = "ci:<names>@<sha7>"`. | `ci` |
| Any still queued or in progress | Run the gate runner locally, diff-scoped (below). | `ran` |
| Any `failure`, `cancelled` or `timed_out` | Run it locally, diff-scoped, before any gate finding goes into the body. | `ran` |
| Local run impossible (exit 97/98/99, missing runner) | Note it in the body. | `skipped` |

A green check on an earlier commit proves nothing about this head.

Local run, in the §5 clone:

```bash
RUNNER=/opt/conduction-knowledge/hydra-gates/bin/hydra-gates
[ -x "$RUNNER" ] || RUNNER="$(git -C "{SKILL_DIR}" rev-parse --show-toplevel 2>/dev/null)/scripts/run-hydra-gates.sh"
cd "{CLONE}" && bash "$RUNNER" --scope-to-diff --base "origin/{BASE_REF}" > "{OUT}/gates.log" 2>&1
```

Gate findings are read as in [mechanical-gates.md](mechanical-gates.md); the protected
list still forces `CHANGES`.

---

## 5. Shallow clone at the head

```bash
CLONE="$(mktemp -d)/{REPO}"
git init -q "$CLONE" && cd "$CLONE"
git remote add origin "https://github.com/{OWNER}/{REPO}.git"
git fetch -q --depth 1 --no-tags origin "{HEAD_SHA}" || git fetch -q --depth 1 --no-tags origin "pull/{PR_NUMBER}/head"
git checkout -q FETCH_HEAD
```

Only a local gate run needs the base: `git fetch -q --depth 50 --no-tags origin
"{BASE_REF}:refs/remotes/origin/{BASE_REF}"` and `git fetch -q --deepen 100 origin
"{HEAD_SHA}"` until `git merge-base HEAD origin/{BASE_REF}` answers (at most three
times, else `gates skipped`). The subagent uses this clone as its working root.

---

## 6. Honest read

Every body lists what this session actually read. Keep two lists while reviewing:

- `FILES_READ`: every changed file whose whole diff the orchestrator or the subagent
  read. Brief the subagent to end its report with `FILES_READ: <path>, <path>, ...`
  before its `TOOLCALLS:` line, and merge that list into yours.
- `NOT_READ`: every other changed file, split into excluded files (§3) and hand-written
  files that were not read.

When a hand-written file is left unread, the verdict cannot be `APPROVE`: write
`verdict: "PROGRESS"` (§7). Never write "the whole diff" or "every file" in a body
unless `NOT_READ` has no hand-written file.

---

## 7. Output

Directory: `out=<dir>` when given, else `${REVIEW_PR_OUT:-$HOME/review-pr-out}/{OWNER}__{REPO}__{PR_NUMBER}/`.
Create it fresh (`mkdir -p`; overwrite the files in it). Four files:

**`body.md`**, the verdict body without an opening line and without a signature
(`review-queue.py post` adds `Approved.` / `Changes requested.` before it and
`Reviewed by <worker> at <sha>.` after it):

```
<one or two sentences: what the PR does and the verdict reason>

Findings:
- 🔴 <finding> (inline on `path:line`)        # or "No findings."
- 🟡 ...
- 🟢 ...

Checked against: <spec or story named by the PR, or "no spec named">
Gates: <ci: names@sha7 | ran locally: n failed | skipped: reason>
Read: <path>, <path>, ...
Not read: <path>, ... (generated, lock or build output)      # omit when empty
Not read: <path>, ...                                          # hand-written; PROGRESS only

review-pr {SKILL_VERSION}: strictness {STRICTNESS_MODE}, {INLINE_COMMENT_COUNT} findings inline, gates {ran|ci|skipped}
```

The marker is the last line, exactly as in Step 25. `{INLINE_COMMENT_COUNT}` is the
number of entries in `comments.json`. Findings that could not be anchored in the diff
stay in the body only.

**`comments.json`**, a JSON array for the GitHub review `comments` field, after the
hunk pre-flight of [post-inline-comments.md](post-inline-comments.md):
`[{"path": "...", "line": 42, "side": "RIGHT", "body": "🔴 ..."}]`. Use `[]` when there
are none. One bad line makes GitHub reject the whole review, so never skip the pre-flight.

**`replies.json`**, re-reviews only: `[{"comment_id": 123, "body": "/resolve"}]` for
threads this login opened that `{HEAD_SHA}` addresses. `[]` otherwise.

**`result.json`**:

```json
{"ref": "{OWNER}/{REPO}#{PR_NUMBER}", "head": "{HEAD_SHA}", "verdict": "APPROVE|CHANGES|PROGRESS|SETTLED|NONE",
 "strictness": "Standard", "hand_lines": 412, "gates": "ci", "findings_inline": 2,
 "reason": "", "ignored": []}
```

Verdicts: `APPROVE` and `CHANGES` follow Step 25's table (Quick, Standard and Thorough
rules, plus the CI and protected-gate overrides). `PROGRESS` means the read is
incomplete: `body.md` then opens with `Review progress (head {HEAD_SHA[:12]}): ` and has
no marker line; the worker posts it as a plain PR comment and the next run continues
from it. `SETTLED` and `NONE` write no body.

The last message of the skill in pool mode is one line naming the output directory and
the verdict, e.g. `review-pr pool: CHANGES, 3 inline, gates ci -> ~/review-pr-out/ConductionNL__dossiq__812/`.

---

## 8. Skill version

```bash
SKILL_VERSION=$(git -C /opt/conduction-knowledge log -1 --format=%h -- skills/review-pr 2>/dev/null)
if [ -z "$SKILL_VERSION" ] && git -C "{SKILL_DIR}" ls-files --error-unmatch SKILL.md >/dev/null 2>&1; then
  SKILL_VERSION=$(git -C "{SKILL_DIR}" log -1 --format=%h -- .)
fi
[ -n "$SKILL_VERSION" ] || SKILL_VERSION=unversioned
```

`{SKILL_DIR}` is the directory this SKILL.md was loaded from. The workers copy the skill
out of `/opt/conduction-knowledge` (a clone of ConductionNL/.github), so the copy itself
is not tracked, and a bare `git log` there answers about whatever repo happens to enclose
it: markers read `review-pr 123` and `review-pr bc711be` on 1 Jan 2027. The
`ls-files` test only trusts a directory where SKILL.md is tracked.
