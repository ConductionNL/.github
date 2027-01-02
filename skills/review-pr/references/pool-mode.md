# Pool Mode

Unattended review for the cloud worker pool. The skill reviews one PR, asks nothing,
posts nothing, and writes its verdict body and inline comments to files. The worker
posts them with `bin/review-queue.py post` (ConductionNL/openregister branch
`sig-pipeline/state`), which adds the `Reviewed by <worker> at <sha>.` line.

Interactive use by a person is unchanged: without the selector below, every step runs
as written in SKILL.md.

The body is rendered by `scripts/pool-body.py` from what the session recorded and what
the GitHub API answers (§6, §7), never typed: the marker line, the list of files read
and the check state all come from it.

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

Pool mode never asks a question: where an interactive run would ask, it takes the rule
in this file, and where no rule applies it writes `verdict: "NONE"` with the reason.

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
| 21 Present findings | No prompt; the findings go to `facts.json` (§6). |
| 22 Local testing | Skipped. |
| 23 Inline comments | Written to `comments.json`, not posted. The hunk pre-flight is kept. |
| 24 Resolve threads | No GraphQL: thread authors come from REST `pulls/{N}/comments` (`user.login`, `in_reply_to_id`). Addressed threads of my own go to `replies.json` as `/resolve` replies. |
| 25 Verdict | Derived and rendered by `scripts/pool-body.py` into `body.md` (or `hold.md`) and `result.json` (§7), not submitted. |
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
whose base is `main` or a stable branch and whose head is `development`, `beta`, a
`feature/*` stream branch, or a frozen snapshot of one
(`feature/promote/<stream>-<YYYYMMDD>-<HHMM>`, the branch the promotions are opened from).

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

A green check on an earlier commit proves nothing about this head. A required check that
is red on the head goes with `APPROVE` only when the same check is red on the base
branch's head too (an inherited red, read from the API by the script). Otherwise the
findings the local run explains make it `CHANGES`, and without such a finding the verdict
is `HOLD` (§7).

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

## 6. Honest read: every sentence is something this session did

Workers run in Claude Code's auto mode, and its classifier refuses a post as
**[Deception]** when the body claims more than the session did. On 1 Jan 2027, 122
worker runs ended with a refused review post: bodies said "reviewed the whole diff" after a
read that stopped at a cut-off, asserted changes on the base branch nobody had
fetched, carried a marker line typed by hand, were copied from another PR, or
approved over a red required check. So the body is not written by hand. The session
records what it did in `facts.json` and `scripts/pool-body.py` renders the body from
those facts plus what it reads from the GitHub API itself.

Keep `facts.json` in the output directory while reviewing:

- `files`: one entry per changed file the session opened, with `read`:
  - `full`: every hunk of that file's diff was read (by the orchestrator, or by the
    subagent, which ends its report with `FILES_READ: <path>, ...` and
    `FILES_PARTIAL: <path> <hunks> (<reason>)`);
  - `partial`: only the hunks named in `hunks` were read; `reason` says why (time,
    context, the subagent budget);
  - `searched`: the file was only grepped or searched; `reason` says for what.
  A file the session did not open is left out: the script lists it as "Not opened in
  this session" from the PR's real file list, so nobody has to remember it.
- `other_reads`: anything else read, with its source (a Dependabot bump's release
  notes and their URL, the story, an ADR).
- `base_facts`: any statement about the base branch or another PR ("this hunk is
  already on main", "duplicates #123"), each with the `source` call that measured it
  in this session (`gh api repos/o/r/compare/main...<sha>`). No call, no statement.
- `findings`: severity, text, `inline` (`path:line`) when it is in `comments.json`.
  A finding describes only code that was read. A claim the PR makes and the session
  did not test is attributed to the PR: "the PR says the suite passes".
- `summary`, `strictness`, `gates`, `gates_note`, `spec`.

The script refuses (exit 2, naming the field) facts that claim more than a session
can measure: "the whole diff", "read all files", "reviewed everything", "all good",
"LGTM", "all checks green", "nothing else", "fully reviewed", "no regressions",
"safe to merge", and base claims outside `base_facts`. Rewrite the field to name
what was read and run it again. Never work around the refusal by editing `body.md`.

---

## 7. Output

Directory: `out=<dir>` when given, else `${REVIEW_PR_OUT:-$HOME/review-pr-out}/{OWNER}__{REPO}__{PR_NUMBER}/`.
Create it fresh (`mkdir -p`; overwrite the files in it). Write `comments.json` (and
`replies.json`) first, then render:

```bash
python3 "{SKILL_DIR}/scripts/pool-body.py" --ref "{OWNER}/{REPO}#{PR_NUMBER}" --head "{HEAD_SHA}" \
  --facts "{OUT}/facts.json" --out "{OUT}" --version "{SKILL_VERSION}" \
  [--fixed <sha> ...]          # FIXED: the fix commits, checked against the PR's commits
  [--promo-check <file>]       # promotion PRs: the saved output of review-queue.py promo-check
```

Exit 0 writes `result.json` and either `body.md` (to post) or `hold.md` (not to
post); 2 refuses the facts (fix them, run again); 3 the API could not be read (write
`verdict: "NONE"`, `reason: "api"`); 4 the head moved (review the new head or stop).

The script reads the PR's file list and the base branch's required checks on exactly
`{HEAD_SHA}` itself, so the **What I read** and **Checks** sections come from this
session's own calls. The body it writes:

```
<summary>

**What I read** (this session, head <sha12>)
- Full diff of <n> file(s): `a`, `b`
- Part of `c`: hunks @@ ... @@ only (<reason>)
- Searched, not read: `d` (<reason>)
- Not opened in this session: `e`
- Left out by rule (lock, generated, baseline or build output): `composer.lock`
- Also read: <what> (<source>)
- Checked against: <spec or story, or "no spec or story named by the PR">
- Measured on the base: <text> (<source call>)

**Checks** (required checks of `<base>` on <sha12>, read from the GitHub API at <UTC>)
- red: ... / pending: ... / missing: ... / green: ...
- `<check>` on the base head `<base>` <sha12>: <state> (conclusion `<c>`, GET repos/<o>/<r>/commits/<base sha>/check-runs)   # per red check
- Gates: <ci|ran|skipped> (<gates_note>)

**Findings**
- 🔴 ... (inline on `path:line`)
- None in the parts listed under What I read.      # when there are none

**Verdict**: <VERDICT>, because <reason derived below>. <n> hand-written lines in the PR.

review-pr {SKILL_VERSION}: strictness {STRICTNESS_MODE}, {INLINE_COMMENT_COUNT} findings inline, gates {ran|ci|skipped}
```

`review-queue.py post` adds `Approved.` / `Changes requested.` / `Fixed and handed
back.` before it and `Reviewed by <worker> at <sha>.` after it. The marker stays the
last line of `body.md`; `{INLINE_COMMENT_COUNT}` is the number of entries in
`comments.json`. `gates ci` is refused unless every required check is green on the
head.

**The verdict follows from the facts, in this order** (the script applies it):

| Condition | Verdict | What the worker does |
|---|---|---|
| a 🔴 finding (Strict: or 🟡) not fixed | `CHANGES` | post `body.md` |
| a hand-written file not read in full, PR opened before 2026-12-30T20:00Z or a promotion | `PROGRESS` | post `body.md` as a plain comment (it opens `Review progress (head <sha>):`, no marker), keep the claim |
| a hand-written file not read in full, above 1,000 hand-written lines | `CHANGES` | post `body.md`: it says what was read and asks for a split |
| a hand-written file not read in full, otherwise | `HOLD` | post nothing, unclaim |
| a required check red on the head, and green, missing or pending on the base head, or the base head could not be read | `HOLD` | post nothing, unclaim; the PR is not approved over a red check of its own |
| every red required check is red on the base head too | continue below | the body shows each one with the base head sha, its conclusion there and the API call |
| `--fixed` given, every 🔴 fixed in a listed commit | `FIXED` | post `body.md` |
| otherwise | `APPROVE` | post `body.md` |

A required check still pending is listed as pending and does not block `APPROVE`
(the merge round waits for it); the gates then ran locally (§4), so the marker says
`gates ran`. Never post a verdict the script did not write, and never edit `body.md`
after it did.

**`comments.json`**, a JSON array for the GitHub review `comments` field, after the
hunk pre-flight of [post-inline-comments.md](post-inline-comments.md):
`[{"path": "...", "line": 42, "side": "RIGHT", "body": "🔴 ..."}]`. Use `[]` when there
are none. One bad line makes GitHub reject the whole review, so never skip the pre-flight.
Each inline comment is about a line the session read.

**`replies.json`**, re-reviews only: `[{"comment_id": 123, "body": "/resolve"}]` for
threads this login opened that `{HEAD_SHA}` addresses. `[]` otherwise.

**`result.json`** (written by the script): `ref`, `head`, `verdict`
(`APPROVE|CHANGES|FIXED|PROGRESS|HOLD`, or `SETTLED|NONE` written by the skill without
a body), `reason`, `strictness`, `hand_lines`, `gates`, `findings_inline`, `checks`,
`unread`, `fixed`, `post`, `ignored`, `base_head`, `inherited_red`.

The last message of the skill in pool mode is the script's one line, e.g.
`review-pr pool: CHANGES, 3 inline, gates ci -> ~/review-pr-out/ConductionNL__dossiq__812/ (...)`.

### Large PRs and the clock

Read the diff file by file and record each file in `facts.json` as you finish it. When
the time a worker has left (the minutes in §3) runs out before every hand-written file
is read, stop reading and render: the script turns the partial read into `PROGRESS`,
`CHANGES` (above 1,000 lines, asking for a split) or `HOLD`, never `APPROVE`.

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
