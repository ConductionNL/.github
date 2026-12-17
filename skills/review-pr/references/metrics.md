# Measuring what a /review-pr run costs

Two meters. One needs a run, one does not. Both live in
[../scripts/skill-metrics.py](../scripts/skill-metrics.py).

---

## 1. Static — the instruction footprint

```bash
python3 .claude/skills/review-pr/scripts/skill-metrics.py footprint
```

Prints the byte and approximate-token size of `SKILL.md`, the learnings files, and
the reference stack each lane loads. Deterministic: it needs no review, no PR and no
network, so it answers "did that edit make the skill heavier?" at the moment of the
edit.

Token counts are `bytes / 4`. That is an approximation, deliberately. The number is
there to be compared against the same number before the change — precision in the
absolute would not change a single decision.

`LANES` in the script declares which references each lane pulls. **It is a claim about
the skill, and the skill can drift away from it.** When you add or remove a reference
from a step, update that table in the same commit or the footprint quietly lies. The
footprint command flags a lane naming a file that does not exist — that is how the
missing `repo-discovery.md` surfaced on 2026-09-14.

## 2. Runtime — what a run actually consumed

```bash
# after a run, from the repo root
python3 .claude/skills/review-pr/scripts/skill-metrics.py record \
  --skill review-pr --mode Standard
```

Claude Code tags every assistant message in its own session transcript with
`attributionSkill`. `record` reads this session's transcript, sums the token usage the
API reported for the messages attributed to this skill, tags the row with a version
fingerprint, and appends one JSON line to `~/.claude/metrics/skill-runs.jsonl`.

The fingerprint is the last **committed** SHA touching the skill directory, suffixed
`-dirty` when the working tree has uncommitted changes there (`c99d569-dirty`). It is not
a hash of what ran: a dirty row tells you the measurement is mid-edit and must not be
pooled with the clean rows under the same SHA, which is all it can honestly claim. Compare
versions on clean rows only.

`--prs` is **derived from the invocation** and only needs passing when the derivation
cannot see the count — it reads the PR/MR URLs (or the bare numbers of `/review-pr 628
630`) out of the recorded command args, counts them distinct, and records
`prs_source: derived`. Passing `--prs` overrides it (`prs_source: flag`).

This matters because `total_per_pr`, not `total`, is the number worth steering on: a
four-PR batch is not four times the review a one-PR run is. Leaving it to a flag is how
69 of the first 78 rows ended up with no PR count at all, which left the baseline
itself unnormalised — so every `%` in the version table compared batches against
single-PR runs. `backfill` recovers it for past rows:

```bash
python3 .claude/skills/review-pr/scripts/skill-metrics.py backfill --skill review-pr --dry-run
python3 .claude/skills/review-pr/scripts/skill-metrics.py backfill --skill review-pr
```

Two repair flags, both one-offs — `--dry-run` first, always:

* `--recompute` re-measures subagent spend even where it is already set. Needed once,
  for rows written while the spend was keyed on the session rather than the run: those
  rows carry a value, so the normal pass skips them.
* `--dedupe` drops rows that record a run already recorded — same `(session,
  started_at)`. `record` invoked twice on one run leaves two rows: once mid-run and
  again after it, or re-run under a newer `skill_version`. Both get counted, which
  doubles `total` and files one run under two versions, corrupting exactly the
  comparison this tool exists for. The fullest record is kept (most turns, then larger
  total, then the row carrying subagent spend, then the later row) and each drop is
  named. Runs that merely share a session id are untouched — a session resumed across
  days holds genuinely separate runs.

It rewrites the store in place (after a `.bak`) rather than appending — a second row for
the same run would double it in every median — and re-reads the ORIGINAL transcript for
the invocation, because the copy kept in the store is truncated and would miss every PR
after the first. Rows whose transcript is gone keep no PR count rather than a guess.

### What it measures, and what it cannot

| Measured exactly | How |
|---|---|
| Orchestrator input, cache-creation, cache-read and output tokens | the API's own `usage`, per message |
| Turns, tool calls, agents spawned, agent models | the transcript's tool-use blocks |
| Bytes of every tool result pulled into context | the tool-result blocks |
| Subagent input, cache-creation, cache-read and output tokens | each child's own `subagents/agent-*.jsonl`, deduped by `message.id` |
| PRs covered by the run | counted off the recorded invocation (`prs_source: derived`) |

**Subagent tokens ARE measured** (since 2026-09-15). Claude Code writes each child's own
transcript to `<slug>/<sessionId>/subagents/agent-*.jsonl`, with full `usage` per
message. This reference previously said they were unobservable; that was true only of
the *parent* transcript, which records no usage for a backgrounded child
([claude-code#76484](https://github.com/anthropics/claude-code/issues/76484)).

Two caveats, both measured here rather than assumed:

* **Naive summation nearly doubles the figure.** A subagent transcript writes one record
  per content block of a response, each carrying a *running* count, so one response is
  counted several times. Measured across this session's two agents: 320,787 vs 185,625
  billable, a 73% overstatement. The script dedupes by `message.id`, taking the max of
  each usage field — the handling
  [claude-code#93620](https://github.com/anthropics/claude-code/issues/93620) recommends.
  Main-session transcripts repeat the final usage on every record and need no dedupe.
* **It lands within ~3-21% of the harness's own figure** (185,625 vs 179,505 reported;
  234,990 vs 194,915). No simple rule matched both exactly, so the script claims no
  exactness. It never under-counts.

Subagent spend lands in its own `sub_*` fields and is deliberately **not** folded into
`total`, so the 78 rows recorded before this existed stay comparable. `grand_total` is
the sum for when you want it. `sub_total` follows the same definition as `total`
(fresh input + cache reads + output), which is why it dwarfs the orchestrator figure —
cache reads dominate both.

The proxies remain useful and are still recorded: agent count, model, and the bytes each
report added to context. When the Step 19 output contract (findings to a file, index in
the reply) works, `tool_result_kb` drops — and that is measurable.

If you want a per-agent signal, the brief already requires each agent to end with
`TOOLCALLS: <n>`. It costs ~10 tokens and is directly comparable between runs.

### ⚠️ A run inside a long unrelated session inherits that session's cost

`cache_read` counts the whole conversation context re-read per turn — including
everything the session did *before* the review started. A review run at the end of a
long working session therefore reports a `cache_read` that mostly is not the review's.

Measured 2026-09-14: a Quick review of a 1-file, 4-line-deletion PR recorded
`cache_read=3.07M` while its own `fresh_in` was 35.5k over 10 turns. The review did not
cost three million tokens; the session it ran in did.

So:

- **Compare `fresh_in`, `out`, `turns`, `agents` and `tool_result_kb` freely** — these
  are the run's own, whatever session it ran in.
- **Compare `total` and `cache_read` only between runs in comparable sessions** — ideally
  a fresh session per review, which is the normal case for real work.
- Pass `--note` when a run is embedded in unrelated work, so a later reader knows why its
  `total` is an outlier.

The 69-run baseline is largely clean on this: those were sessions whose work *was* the
review. Treat a mixed session's `total` as unusable rather than as a regression.

### Reading the numbers

The 69-run baseline of 2026-09-14 put the median run at **3.3M tokens, of which ~95%
was cache-read**. That is the resident context being re-read on every turn, so the
dominant cost driver is *context size × turns*, not the size of any single fetch.

The practical consequence: trimming 20k tokens of resident instructions saves roughly
20k × turns — on a 25-turn run, about 500k. A one-off fetch of the same size saves
20k. That is why the footprint meter matters as much as the run meter, and why "read
this 28k-token file every session" was the most expensive line in the skill.

## 3. The steering loop

```bash
skill-metrics.py report --skill review-pr
```

Groups recorded runs by `skill_version` (the git SHA of the skill directory) and shows
median total, median per-PR, turns, agents and tool-result volume per version, with the
percentage delta against the first version recorded. That is the before/after for a
skill change: make the edit, run some reviews, compare the groups.

Two honest caveats when reading a delta:

- **Runs are not uniform.** A nine-PR batch and a docs-only re-review differ by more
  than any skill edit will. Compare within a `--mode`, and use `total_per_pr`.
- **Small n.** Three runs per version is a direction, not a measurement. The medians
  are there so one 22M outlier does not decide the question.

## 4. Seeding a baseline

`baseline` reconstructs past runs from transcripts already on disk — no instrumentation
needed, and it works retroactively:

```bash
# what did this skill cost before any of this existed?
skill-metrics.py baseline --skill review-pr --all-projects

# freeze it as the comparison point
skill-metrics.py baseline --skill review-pr --all-projects --json \
  | jq -c '.skill_version = "pre-optimisation"' >> ~/.claude/metrics/skill-runs.jsonl
```

A run is a contiguous span of skill-attributed activity inside one session, split on a
60-minute silence. Two reviews in one sitting merge into one row; that is a known
imprecision of the reconstruction and it does not apply to `record`, which takes the
last span in the current session.

## 5. Why the data lives outside the repo

`~/.claude/metrics/skill-runs.jsonl` — one line per run, ~600 bytes, append-only. Sixty-nine
baseline runs are 40 KB. It stays out of git deliberately: the measurements are per
machine and per operator, they would churn on every run, and a metrics file in the
tree invites commits that are pure noise. Point `SKILL_METRICS_FILE` elsewhere if you
want to share a store between machines.

**What the store contains that you might not expect.** Every field is derived from the
transcript except one: `invocation` carries the first 120 characters of the message that
invoked the skill. For review-pr that message is usually a PR URL, often on a private
repo. "Outside the repo, so git never carries it" answers a different question from
"should this be written to disk at all", so:

- URLs are replaced with `<url>` before the line is written. What survives is enough to
  tell two runs apart, which is the whole purpose of the field.
- `record --no-invocation` stores nothing in that field at all.

**Which session gets measured.** `record` uses `--session`, else `CLAUDE_CODE_SESSION_ID`.
With neither, it falls back to the most recently modified transcript in the project — a
guess that can land on another Claude window, so it now names the session it picked on
stderr. A named session with no transcript is still refused outright rather than
silently swapped for a different run.

The tooling is in the repo. The data is not.
