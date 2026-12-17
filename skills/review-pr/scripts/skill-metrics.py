#!/usr/bin/env python3
"""Token-cost meter for Claude Code skills.

Two complementary meters:

  footprint  Static. Bytes/tokens of the instruction surface a lane loads.
             Deterministic, needs no run — compare before/after a skill edit.
  baseline / record / report
             Runtime. Reads Claude Code's own session transcripts, which tag
             every assistant message with `attributionSkill`, and sums the
             usage the API reported. Exact for the orchestrator.

Subagent spend IS measured, since Claude Code writes each child's own transcript
to <slug>/<sessionId>/subagents/agent-*.jsonl. Two caveats, both verified here
rather than assumed (2026-09-15, CLI 2.x):

  * Naive summation roughly doubles the figure. A subagent transcript writes one
    record PER CONTENT BLOCK of a response, each carrying a RUNNING count, so the
    same response is counted several times. Measured on two agents: 320,787 vs
    185,625 billable (+73%). Records are therefore deduped by message.id, taking
    the max of each usage field — the handling anthropics/claude-code#93620
    recommends. Main-session transcripts repeat the final usage on every record
    instead, so they need no dedupe.
  * The result lands within ~3-21% of the figure the harness reports on subagent
    completion (185,625 vs 179,505; 234,990 vs 194,915). No simple rule matched
    both exactly, so no exactness is claimed. It never under-counts.

Subagent tokens are kept in their OWN fields (sub_*) and are NOT folded into
`total`, so rows recorded before this existed stay comparable. `grand_total` is
the sum when you want it.

Data lives OUTSIDE the repo (default ~/.claude/metrics/skill-runs.jsonl) so the
git tree never carries measurement output. One line per run, ~400 bytes.
"""

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

BYTES_PER_TOKEN = 4  # documented approximation; consistency matters, not precision
RUN_GAP_MINUTES = 60  # a gap this long inside one session starts a new run
DEFAULT_STORE = Path.home() / ".claude" / "metrics" / "skill-runs.jsonl"

# Which reference files each lane loads. This is a CLAIM about the skill: when a step
# starts or stops reading a reference, update this table in the same commit or the
# footprint silently lies. A lane naming a missing file is reported as ⚠.
#
# metrics.md is in EVERY lane, settled included: Step 27 records the run on any
# invocation that reaches Step 21, and a settled-only batch still reaches Step 21 to
# print its table. Leaving it out understated standard and thorough.
LANES = {
    # Step 7 settled: no diff, no gates, no guides, no subagent.
    "settled": ["metrics.md"],
    # Step 7 delta lane at Quick: condensed brief, no checklist, no guides.
    "quick-delta": ["git-host.md", "re-review-context.md", "strictness-modes.md",
                    "analysis-brief.md", "post-inline-comments.md", "metrics.md"],
    "standard": ["git-host.md", "strictness-modes.md", "analysis-brief.md",
                 "review-checklist.md", "mechanical-gates.md",
                 "post-inline-comments.md", "verify-subagent-claims.md",
                 "guardrails.md", "repo-discovery.md", "metrics.md"],
    "thorough": ["git-host.md", "strictness-modes.md", "analysis-brief.md",
                 "review-checklist.md", "comment-format.md", "mechanical-gates.md",
                 "content-type-guides.md", "post-inline-comments.md",
                 "verify-subagent-claims.md", "guardrails.md", "repo-discovery.md",
                 "merged-pr-context.md", "finding-presentation.md", "metrics.md"],
}


_URL = re.compile(r"https?://\S+")


def redact(text: str) -> str:
    """Strip URLs from text destined for the on-disk metrics store.

    `invocation` is the one field that carries what the user typed. For review-pr
    that is usually a PR URL on a private repo, and the store lives outside the
    repo precisely so git never carries it — which says nothing about whether it
    should be written at all.
    """
    return _URL.sub("<url>", text or "")


def project_slug(cwd: Path) -> str:
    return str(cwd).replace("/", "-")


def transcript_dir(cwd: Path) -> Path:
    return Path.home() / ".claude" / "projects" / project_slug(cwd)


def parse_ts(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def iter_records(paths):
    for path in paths:
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        yield path, json.loads(line)
                    except json.JSONDecodeError:
                        continue
        except OSError:
            continue


# A PR/MR reference in the invocation: a full forge URL, or a bare number when
# the user typed `/review-pr 123 456`. Counted DISTINCT, because the same PR
# named twice is still one review.
PR_URL_RE = re.compile(
    r"https?://[^\s]+?/(?:pull|pulls|merge_requests)/(\d+)", re.I)
BARE_NUM_RE = re.compile(r"(?<![\w/#-])(\d{1,6})(?![\w/-])")


def prs_from_text(text):
    """How many distinct PRs an invocation names, or None when it cannot tell.

    None is not zero: it means "unknown", and callers must not turn it into a
    per-PR figure. Guessing here would silently halve or double a run's cost.
    """
    if not text:
        return None
    args = text.split("command-args>", 1)[-1] if "command-args>" in text else text
    urls = set(PR_URL_RE.findall(args))
    if urls:
        return len(urls)
    # Rows written by the redacting path carry `<url>` placeholders instead of the
    # real links. One placeholder per URL, so the count survives even though the
    # link does not. Less precise than the real thing — a non-PR URL in the
    # arguments would be counted — but far better than dropping the row from every
    # per-PR median. Recording derives BEFORE redacting, so this is only for
    # backfilling rows stored before that ordering existed.
    placeholders = args.count("<url>")
    if placeholders:
        return placeholders
    # No URL: only trust bare numbers when the text is just the command + numbers,
    # otherwise any stray digit in prose would be read as a PR.
    tail = re.sub(r"</?command-[a-z]+>", " ", args)
    tail = re.sub(r"/review-pr|review-pr", " ", tail).strip()
    if tail and re.fullmatch(r"[\d\s,]+", tail):
        nums = set(BARE_NUM_RE.findall(tail))
        if nums:
            return len(nums)
    return None


def _agent_first_ts(path: Path):
    """When the agent was spawned — the first timestamp in its transcript."""
    for _, rec in iter_records([path]):
        ts = parse_ts(rec.get("timestamp"))
        if ts:
            return ts
    return None


def _agent_owned_by(path: Path, run_start, sibling_starts):
    """Does the run beginning at `run_start` own this agent?

    The owner is the run with the LATEST start at or before the agent's own first
    timestamp. Containment in the run's [first, last] event window is NOT the
    test: a backgrounded agent routinely outlives the parent turn that spawned
    it, so its first record can land after the parent run's last event. Session
    24885d22 is the case in point — an agent first seen at 12:20:32 belongs to
    the run that started 12:12:24 even though that run's last event was 12:17:18.
    An agent older than every run start is given to the earliest run, so nothing
    is silently dropped.
    """
    ts = _agent_first_ts(path)
    if ts is None or run_start is None or not sibling_starts:
        return True       # cannot place it: count it once, here
    eligible = [s for s in sibling_starts if s <= ts]
    owner = max(eligible) if eligible else min(sibling_starts)
    return owner == run_start


SUB_USAGE_FIELDS = ("input_tokens", "output_tokens",
                    "cache_creation_input_tokens", "cache_read_input_tokens")


def subagent_usage(cwd: Path, session_id: str, run_start=None, sibling_starts=None):
    """Token spend of the subagents spawned by one RUN.

    Reads <slug>/<sessionId>/subagents/agent-*.jsonl. Deduped by message.id with
    max-per-field — see the module docstring for why naive summation inflates by
    ~73%. Returns None when the session has no subagents directory, so "no data"
    stays distinguishable from "measured zero".

    One session splits into several runs on a 60-minute gap, so keying this on the
    session alone hands EVERY run the whole session's spend: session 24885d22
    recorded 7,688,206 tokens three times over — 23M for 7.7M spent. `run_start`
    and `sibling_starts` (every run start of that session) place each agent on
    exactly one run, by the rule in `_agent_owned_by`. Every agent lands
    somewhere, so the per-run figures still sum to the session's real spend.
    Omitting them restores the whole-session sum, correct only for a session that
    holds a single run.
    """
    if not session_id:
        return None
    base = transcript_dir(cwd) / session_id / "subagents"
    if not base.is_dir():
        # A short session id (older stored rows keep 8 chars) — resolve by prefix.
        matches = [d for d in transcript_dir(cwd).glob(f"{session_id}*/subagents")
                   if d.is_dir()]
        if not matches:
            return None
        base = matches[0]
    files = sorted(base.glob("agent-*.jsonl"))
    if not files:
        return None

    agents, models = 0, set()
    fresh_in = cache_read = output = 0
    for f in files:
        if not _agent_owned_by(f, run_start, sibling_starts):
            continue
        agents += 1
        meta = f.with_suffix("").with_suffix(".meta.json")
        if not meta.exists():
            meta = Path(str(f)[: -len(".jsonl")] + ".meta.json")
        if meta.exists():
            try:
                models.add((json.loads(meta.read_text(encoding="utf-8")) or {}).get("model"))
            except (OSError, json.JSONDecodeError):
                pass
        per_response = {}
        for _, rec in iter_records([f]):
            message = rec.get("message") or {}
            usage = message.get("usage")
            if not usage:
                continue
            key = message.get("id") or rec.get("requestId")
            slot = per_response.setdefault(key, dict.fromkeys(SUB_USAGE_FIELDS, 0))
            for field in SUB_USAGE_FIELDS:
                slot[field] = max(slot[field], usage.get(field, 0) or 0)
        for slot in per_response.values():
            fresh_in += slot["input_tokens"] + slot["cache_creation_input_tokens"]
            cache_read += slot["cache_read_input_tokens"]
            output += slot["output_tokens"]

    if agents == 0:
        return None
    return {
        "sub_agents": agents,
        "sub_models": sorted(m for m in models if m) or None,
        "sub_fresh_in": fresh_in,
        "sub_cache_read": cache_read,
        "sub_out": output,
        "sub_total": fresh_in + cache_read + output,
    }


def collect_events(paths, skill):
    """Return per-session ordered events: usage rows, tool uses, tool results."""
    sessions = defaultdict(list)
    tool_names = {}          # tool_use_id -> tool name
    tool_skill = {}          # tool_use_id -> attributionSkill of the calling message
    pending_results = []     # (session, ts, tool_use_id, bytes)

    for _, rec in iter_records(paths):
        session = rec.get("sessionId")
        if not session:
            continue
        ts = parse_ts(rec.get("timestamp"))
        message = rec.get("message") or {}
        attribution = rec.get("attributionSkill")

        if rec.get("type") == "assistant" and isinstance(message, dict):
            content = message.get("content") or []
            if isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        tool_names[block.get("id")] = block.get("name")
                        tool_skill[block.get("id")] = attribution
            if attribution != skill:
                continue
            blocks = [b for b in (message.get("content") or [])
                      if isinstance(b, dict) and b.get("type") == "tool_use"]
            if blocks:
                sessions[session].append({
                    "kind": "tools",
                    "ts": ts,
                    "tools": [b.get("name") for b in blocks],
                    "agent_models": [(b.get("input") or {}).get("model") for b in blocks
                                     if b.get("name") == "Agent"],
                })
            usage = message.get("usage")
            if not usage:
                continue
            sessions[session].append({
                "kind": "usage",
                "ts": ts,
                "request_id": rec.get("requestId"),
                "model": message.get("model"),
                "input": usage.get("input_tokens", 0) or 0,
                "cache_creation": usage.get("cache_creation_input_tokens", 0) or 0,
                "cache_read": usage.get("cache_read_input_tokens", 0) or 0,
                "output": usage.get("output_tokens", 0) or 0,
            })

        elif rec.get("type") == "user" and isinstance(message, dict):
            content = message.get("content") or []
            if isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "tool_result":
                        raw = block.get("content")
                        size = len(json.dumps(raw)) if raw is not None else 0
                        pending_results.append((session, ts, block.get("tool_use_id"), size))
            text = ""
            if isinstance(content, str):
                text = content
            elif isinstance(content, list):
                text = " ".join(b.get("text", "") for b in content
                                if isinstance(b, dict) and b.get("type") == "text")
            if f"/{skill}" in text or skill in text:
                # This lands in ~/.claude/metrics/skill-runs.jsonl as `invocation`
                # and is the only field carrying USER PROMPT TEXT. For this skill the
                # prompt is routinely a private repo or PR URL, so URLs are redacted
                # before the text is stored; what remains is enough to tell two runs
                # apart, which is all the field is for. Pass --no-invocation to store
                # nothing at all.
                sessions[session].append({"kind": "invocation", "ts": ts,
                                          "text": text.strip()[:400]})

    for session, ts, tool_use_id, size in pending_results:
        if tool_skill.get(tool_use_id) != skill:
            continue
        sessions[session].append({
            "kind": "result", "ts": ts,
            "tool": tool_names.get(tool_use_id, "unknown"), "bytes": size,
        })

    for events in sessions.values():
        events.sort(key=lambda e: (e["ts"] or datetime.min.replace(tzinfo=None)).timestamp()
                    if e["ts"] else 0)
    return sessions


def group_runs(sessions):
    """Split each session's events into runs on a RUN_GAP_MINUTES silence."""
    runs = []
    gap = timedelta(minutes=RUN_GAP_MINUTES)
    for session, events in sessions.items():
        current, last_ts = [], None
        for event in events:
            ts = event["ts"]
            if current and ts and last_ts and (ts - last_ts) > gap:
                runs.append((session, current))
                current = []
            current.append(event)
            if ts:
                last_ts = ts
        if current:
            runs.append((session, current))
    return [r for r in runs if any(e["kind"] == "usage" for e in r[1])]


def run_starts_by_session(runs):
    """session -> sorted run starts, the input `_agent_owned_by` needs."""
    starts = defaultdict(list)
    for session, events in runs:
        stamps = [e["ts"] for e in events if e["ts"]]
        if stamps:
            starts[session].append(min(stamps))
    return {k: sorted(v) for k, v in starts.items()}


def summarise(session, events, skill, skill_version=None, cwd=None,
              keep_invocation=True, sibling_starts=None):
    seen, usage_rows = set(), []
    for event in events:
        if event["kind"] != "usage":
            continue
        key = event["request_id"]
        if key and key in seen:      # API retries repeat a requestId — count once
            continue
        if key:
            seen.add(key)
        usage_rows.append(event)

    timestamps = [e["ts"] for e in events if e["ts"]]
    tools = Counter()
    agent_models = []
    for event in events:
        if event["kind"] != "tools":
            continue
        tools.update(t for t in event["tools"] if t)
        agent_models.extend(m for m in event["agent_models"] if m)

    result_bytes = Counter()
    for event in events:
        if event["kind"] == "result":
            result_bytes[event["tool"]] += event["bytes"]

    invocation = next((e["text"] for e in events if e["kind"] == "invocation"), None)

    fresh_in = sum(r["input"] + r["cache_creation"] for r in usage_rows)
    cache_read = sum(r["cache_read"] for r in usage_rows)
    output = sum(r["output"] for r in usage_rows)

    row = {
        "skill": skill,
        "skill_version": skill_version,
        "session": session[:8],
        "started_at": min(timestamps).isoformat() if timestamps else None,
        "duration_min": round((max(timestamps) - min(timestamps)).total_seconds() / 60, 1)
        if len(timestamps) > 1 else 0.0,
        "turns": len(usage_rows),
        "fresh_in": fresh_in,
        "cache_read": cache_read,
        "out": output,
        "total": fresh_in + cache_read + output,
        "agents": tools.get("Agent", 0),
        "agent_models": sorted(set(agent_models)) or None,
        "bash_calls": tools.get("Bash", 0),
        "tool_result_kb": round(sum(result_bytes.values()) / 1024, 1),
        "top_result_tools": [f"{t}:{round(b/1024)}k" for t, b in result_bytes.most_common(3)],
        "models": sorted({r["model"] for r in usage_rows if r["model"]}),
        "invocation": (redact(invocation)[:400]
                       if invocation and keep_invocation else None),
    }

    # PR count derived from the invocation. --prs still overrides in cmd_record;
    # deriving it by default is what stops the field from being forgotten, which
    # is how 69 of the first 78 rows ended up without one.
    derived = prs_from_text(invocation)
    if derived:
        row["prs"] = derived
        row["prs_source"] = "derived"
        row["total_per_pr"] = round(row["total"] / derived)

    # Subagent spend, in its own fields — never folded into `total`, so rows
    # recorded before this existed stay comparable.
    if cwd is not None:
        sub = subagent_usage(Path(cwd), session,
                             run_start=min(timestamps) if timestamps else None,
                             sibling_starts=sibling_starts)
        if sub:
            row.update(sub)
            row["grand_total"] = row["total"] + sub["sub_total"]
            if row.get("prs"):
                row["grand_total_per_pr"] = round(row["grand_total"] / row["prs"])

    return row


def skill_version(skill_dir: Path):
    """Fingerprint of the skill that actually ran.

    The last committed SHA touching the skill dir, suffixed ``-dirty`` when the
    working tree has uncommitted changes there. Without the suffix a run recorded
    mid-edit is tagged with the PREVIOUS version, so ``report``'s by-version
    grouping silently averages two different skills into one row — and mid-edit is
    exactly when these measurements get taken.
    """
    try:
        out = subprocess.run(
            ["git", "-C", str(skill_dir), "log", "-1", "--format=%h", "--", "."],
            capture_output=True, text=True, timeout=10)
        sha = out.stdout.strip()
        if not sha:
            return None
        status = subprocess.run(
            ["git", "-C", str(skill_dir), "status", "--porcelain", "--", "."],
            capture_output=True, text=True, timeout=10)
        return f"{sha}-dirty" if status.stdout.strip() else sha
    except (OSError, subprocess.SubprocessError):
        return None


def fmt_thousands(value):
    return f"{value/1000:.1f}k" if value >= 1000 else str(value)


def print_table(rows, title):
    if not rows:
        print(f"{title}: no runs found")
        return
    print(f"\n{title}\n")
    header = (f"{'date':<11}{'sess':<10}{'min':>6}{'turns':>7}{'fresh_in':>10}"
              f"{'cache_rd':>10}{'out':>8}{'total':>9}{'subagent':>10}{'PRs':>5}"
              f"{'per PR':>9}{'agents':>8}{'toolres':>9}")
    print(header)
    print("-" * len(header))
    for row in rows:
        date = (row["started_at"] or "")[:10]
        sub_t = fmt_thousands(row["sub_total"]) if row.get("sub_total") else "-"
        prs = row.get("prs")
        per_pr = fmt_thousands(row["total_per_pr"]) if row.get("total_per_pr") else "-"
        print(f"{date:<11}{row['session']:<10}{row['duration_min']:>6}{row['turns']:>7}"
              f"{fmt_thousands(row['fresh_in']):>10}{fmt_thousands(row['cache_read']):>10}"
              f"{fmt_thousands(row['out']):>8}{fmt_thousands(row['total']):>9}"
              f"{sub_t:>10}{(str(prs) if prs else '-'):>5}{per_pr:>9}"
              f"{row['agents']:>8}{str(row['tool_result_kb'])+'k':>9}")
    totals = [r["total"] for r in rows]
    per_prs = [r["total_per_pr"] for r in rows if r.get("total_per_pr")]
    print("-" * len(header))
    print(f"runs={len(rows)}  median total={fmt_thousands(int(statistics.median(totals)))}  "
          f"mean={fmt_thousands(int(statistics.mean(totals)))}  "
          f"min={fmt_thousands(min(totals))}  max={fmt_thousands(max(totals))}")
    # Per-PR is the honest headline: a 4-PR batch is not four times the review a
    # 1-PR run is, so comparing raw totals across batch sizes overstates batches.
    if per_prs:
        print(f"  per PR ({len(per_prs)}/{len(rows)} rows know their PR count): "
              f"median={fmt_thousands(int(statistics.median(per_prs)))}  "
              f"mean={fmt_thousands(int(statistics.mean(per_prs)))}")
        if len(per_prs) < len(rows):
            print(f"  {len(rows) - len(per_prs)} row(s) are excluded from that: their "
                  f"invocation names no PR and none was passed, so no per-PR figure "
                  f"exists. `backfill` recovers what it can; the rest stay unset "
                  f"rather than guessed.")
    subs = [r["sub_total"] for r in rows if r.get("sub_total")]
    if subs:
        print(f"  subagent spend ({len(subs)} rows): "
              f"median={fmt_thousands(int(statistics.median(subs)))}  "
              f"total={fmt_thousands(sum(subs))}  (not included in `total`)")


def cmd_baseline(args):
    if args.all_projects:
        root = Path.home() / ".claude" / "projects"
        paths = sorted(root.glob("*/*.jsonl"))
        where = str(root)
    else:
        paths = sorted(transcript_dir(Path(args.cwd)).glob("*.jsonl"))
        where = str(transcript_dir(Path(args.cwd)))
    if not paths:
        print(f"No transcripts under {where}", file=sys.stderr)
        return 1
    sessions = collect_events(paths, args.skill)
    runs = group_runs(sessions)
    starts = run_starts_by_session(runs)
    rows = [summarise(s, e, args.skill, cwd=Path(args.cwd),
                      sibling_starts=starts.get(s))
            for s, e in runs]
    rows = [r for r in rows if r["turns"] >= args.min_turns]
    rows.sort(key=lambda r: r["started_at"] or "")
    if args.json:
        for row in rows:
            print(json.dumps(row))
        return 0
    print_table(rows, f"Baseline — /{args.skill} runs reconstructed from session transcripts")
    print(f"\n(runs = contiguous {args.skill}-attributed activity, split on a "
          f"{RUN_GAP_MINUTES}-min gap; turns < {args.min_turns} filtered out)")
    print("Subagent tokens are reported separately (subagent column); `total` is "
          "orchestrator-only so older rows stay comparable.")
    return 0


def cmd_record(args):
    cwd = Path(args.cwd)
    session_id = args.session or os.environ.get("CLAUDE_CODE_SESSION_ID")
    paths = sorted(transcript_dir(cwd).glob("*.jsonl"))
    if session_id:
        paths = [p for p in paths if p.stem == session_id]
        if not paths:
            # Never fall back to "some other session" — a metrics tool that silently
            # measures the wrong run is worse than one that refuses.
            print(f"Session {session_id} has no transcript under "
                  f"{transcript_dir(cwd)} — nothing recorded.", file=sys.stderr)
            return 1
    else:
        # Without --session (and without CLAUDE_CODE_SESSION_ID) this is a GUESS:
        # the most recently touched transcript in this project, which can belong to
        # another Claude window that happens to have written more recently. Say so
        # by name — the refusal above exists because measuring the wrong run
        # silently is worse than refusing, and the same is true of guessing it.
        paths = sorted(paths, key=lambda p: p.stat().st_mtime)[-1:]
        if paths:
            print(f"[skill-metrics] No --session given; using the most recently "
                  f"modified transcript: {paths[0].stem}. Pass --session (or set "
                  f"CLAUDE_CODE_SESSION_ID) if another window may have written since.",
                  file=sys.stderr)
    if not paths:
        print("No transcript found — nothing recorded.", file=sys.stderr)
        return 1

    sessions = collect_events(paths, args.skill)
    runs = group_runs(sessions)
    if not runs:
        print(f"No /{args.skill} activity in this session — nothing recorded.")
        return 0
    session, events = runs[-1]
    starts = run_starts_by_session(runs)
    version = args.skill_version or skill_version(
        cwd / ".claude" / "skills" / args.skill)
    row = summarise(session, events, args.skill, version, cwd=cwd,
                    keep_invocation=not args.no_invocation,
                    sibling_starts=starts.get(session))
    if args.prs:                      # explicit flag wins over the derivation
        row["prs"] = args.prs
        row["prs_source"] = "flag"
        row["total_per_pr"] = round(row["total"] / args.prs)
        if row.get("sub_total"):
            row["grand_total_per_pr"] = round(row["grand_total"] / args.prs)
    if args.mode:
        row["mode"] = args.mode
    if args.note:
        row["note"] = args.note

    store = Path(os.environ.get("SKILL_METRICS_FILE", DEFAULT_STORE))
    store.parent.mkdir(parents=True, exist_ok=True)
    with open(store, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")
    print(f"Recorded to {store}")
    print(f"  total={fmt_thousands(row['total'])} tokens  "
          f"(fresh_in={fmt_thousands(row['fresh_in'])}, "
          f"cache_read={fmt_thousands(row['cache_read'])}, "
          f"out={fmt_thousands(row['out'])})  "
          f"turns={row['turns']}  agents={row['agents']}  "
          f"tool results={row['tool_result_kb']}kB"
          + (f"  per-PR={fmt_thousands(row['total_per_pr'])}"
             f" (prs={row['prs']}, {row.get('prs_source', 'flag')})"
             if row.get("total_per_pr") else "  per-PR=n/a (no PR count)")
          + (f"  subagents={fmt_thousands(row['sub_total'])}"
             if row.get("sub_total") else ""))
    return 0


def cmd_report(args):
    store = Path(os.environ.get("SKILL_METRICS_FILE", DEFAULT_STORE))
    rows = []
    if store.exists():
        with open(store, encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if line:
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if row.get("skill") == args.skill:
                        rows.append(row)
    if not rows:
        print(f"No recorded runs for /{args.skill} in {store}.")
        print("Seed it with:  skill-metrics.py baseline --json >> " + str(store))
        return 0

    print_table(sorted(rows, key=lambda r: r.get("started_at") or ""),
                f"Recorded /{args.skill} runs — {store}")

    groups = defaultdict(list)
    for row in rows:
        groups[row.get("skill_version") or "unversioned"].append(row)
    print("\nBy skill version (the steering view):\n")
    print(f"{'version':<14}{'runs':>6}{'med total':>12}{'med/PR':>10}{'PR-cov':>8}"
          f"{'med sub':>10}{'med turns':>11}{'med agents':>12}{'med toolres':>13}")
    print("-" * 96)
    ordered = sorted(groups.items(),
                     key=lambda kv: min(r.get("started_at") or "" for r in kv[1]))
    # The delta is computed on med/PR where BOTH sides have it, and falls back to
    # raw totals otherwise — with the basis named, because a "-8%" that silently
    # compares a 2-PR batch against 1-PR runs is worse than no number at all.
    baseline_version, baseline_group = ordered[0]
    baseline_per_pr = [r["total_per_pr"] for r in baseline_group if r.get("total_per_pr")]
    baseline_med_pp = statistics.median(baseline_per_pr) if baseline_per_pr else None
    baseline_med_tot = statistics.median([r["total"] for r in baseline_group])

    for version, group in ordered:
        totals = [r["total"] for r in group]
        per_pr = [r["total_per_pr"] for r in group if r.get("total_per_pr")]
        subs = [r["sub_total"] for r in group if r.get("sub_total")]
        median_total = statistics.median(totals)
        median_pp = statistics.median(per_pr) if per_pr else None
        coverage = f"{len(per_pr)}/{len(group)}"

        delta = ""
        if version != baseline_version:
            if median_pp is not None and baseline_med_pp is not None:
                pct = (median_pp - baseline_med_pp) / baseline_med_pp * 100
                delta = f"  ({pct:+.0f}% /PR vs {baseline_version})"
            elif baseline_med_tot:
                pct = (median_total - baseline_med_tot) / baseline_med_tot * 100
                delta = f"  ({pct:+.0f}% raw vs {baseline_version} — no PR count)"

        print(f"{version:<14}{len(group):>6}{fmt_thousands(int(median_total)):>12}"
              f"{(fmt_thousands(int(median_pp)) if median_pp else '-'):>10}"
              f"{coverage:>8}"
              f"{(fmt_thousands(int(statistics.median(subs))) if subs else '-'):>10}"
              f"{int(statistics.median([r['turns'] for r in group])):>11}"
              f"{int(statistics.median([r['agents'] for r in group])):>12}"
              f"{str(round(statistics.median([r['tool_result_kb'] for r in group])))+'k':>13}"
              f"{delta}")
    return 0


def cmd_backfill(args):
    """Fill in prs / subagent spend on rows recorded before those existed.

    Rewrites the store in place (after a .bak) rather than appending, because a
    metrics row is a measurement of one run — a second row for the same run would
    double it in every median. The invocation is re-read from the ORIGINAL
    transcript when it is still on disk: the copy in the store is truncated, so
    deriving from it alone would miss every PR after the first.
    """
    store = Path(os.environ.get("SKILL_METRICS_FILE", DEFAULT_STORE))
    if not store.exists():
        print(f"No store at {store}.", file=sys.stderr)
        return 1
    rows = []
    with open(store, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    cwd = Path(args.cwd)
    tdir = transcript_dir(cwd)
    full_invocations = {}
    for path in sorted(tdir.glob("*.jsonl")):
        for session, events in collect_events([path], args.skill).items():
            text = next((e["text"] for e in events if e["kind"] == "invocation"), None)
            if text:
                full_invocations.setdefault(session[:8], text)

    # Every recorded run start per session — the sibling set the ownership rule
    # needs to hand each agent to exactly one run.
    stored_starts = defaultdict(list)
    for row in rows:
        if row.get("skill") == args.skill:
            start = parse_ts(row.get("started_at"))
            if start:
                stored_starts[row.get("session")].append(start)
    stored_starts = {k: sorted(set(v)) for k, v in stored_starts.items()}
    # The store can hold the same run twice (`record` invoked twice for one
    # session): 4ed2c02f and a630da8c each carry two byte-identical rows. Those
    # share a start, so both would match the ownership rule and claim the same
    # agents. Award the spend to the first row of each (session, start) and leave
    # the duplicates without it, so the session's rows still sum to what was
    # actually spent. The duplicate rows themselves are a separate problem — they
    # double `total` as well, which this pass does not touch.
    awarded = set()

    got_prs = got_sub = fixed_sub = 0
    for row in rows:
        if row.get("skill") != args.skill:
            continue
        if not row.get("prs"):
            text = full_invocations.get(row.get("session")) or row.get("invocation")
            derived = prs_from_text(text)
            if derived:
                row["prs"] = derived
                row["prs_source"] = "backfilled"
                row["total_per_pr"] = round(row["total"] / derived)
                got_prs += 1
        if not row.get("sub_total") or args.recompute:
            # Reconstruct the run's window from what the row already stores, so a
            # session split into several runs gets its agents divided over them
            # instead of each run claiming all of them.
            run_start = parse_ts(row.get("started_at"))
            key = (row.get("session"), run_start)
            if key in awarded:
                found = None          # a duplicate row of a run already awarded
            else:
                found = subagent_usage(
                    cwd, row.get("session"), run_start=run_start,
                    sibling_starts=stored_starts.get(row.get("session")))
                if found:
                    awarded.add(key)
            had = row.get("sub_total")
            if found:
                row.update(found)
                row["grand_total"] = row["total"] + found["sub_total"]
                if row.get("prs"):
                    row["grand_total_per_pr"] = round(row["grand_total"] / row["prs"])
                if not had:
                    got_sub += 1
                elif had != found["sub_total"]:
                    fixed_sub += 1
            elif had:
                # Recompute found nothing in this run's window: the spend belonged
                # to a sibling run. Clear it rather than leave the inflated value.
                for key in ("sub_agents", "sub_models", "sub_fresh_in",
                            "sub_cache_read", "sub_out", "sub_total",
                            "grand_total", "grand_total_per_pr"):
                    row.pop(key, None)
                fixed_sub += 1
        if row.get("prs") and row.get("grand_total") and not row.get("grand_total_per_pr"):
            row["grand_total_per_pr"] = round(row["grand_total"] / row["prs"])

    dropped = []
    if args.dedupe:
        # One run recorded twice: `record` invoked mid-run and again after it, or
        # re-run under a newer skill_version. Both rows carry the same (session,
        # started_at) and both are counted — doubling `total`, and worse, filing
        # one run under two versions, which corrupts the very comparison this
        # tool exists for. Keep the fullest record of each run: most turns wins
        # (the completed snapshot over the half one), then the larger total, then
        # the row that already carries subagent spend, then the later row.
        groups = defaultdict(list)
        for i, row in enumerate(rows):
            if row.get("skill") == args.skill:
                groups[(row.get("session"), row.get("started_at"))].append((i, row))
        keep = set(range(len(rows)))
        for (_, _), group in groups.items():
            if len(group) < 2:
                continue
            best = max(group, key=lambda ir: (ir[1].get("turns") or 0,
                                              ir[1].get("total") or 0,
                                              1 if ir[1].get("sub_total") else 0,
                                              ir[0]))
            for i, row in group:
                if i != best[0]:
                    keep.discard(i)
                    dropped.append((row.get("session"), row.get("started_at"),
                                    row.get("turns"), row.get("skill_version")))
        rows = [r for i, r in enumerate(rows) if i in keep]

    if args.dry_run:
        print(f"Dry run: would set prs on {got_prs} row(s), "
              f"subagent spend on {got_sub} row(s)"
              + (f", correct subagent spend on {fixed_sub} row(s)" if fixed_sub else "")
              + (f", drop {len(dropped)} duplicate row(s)" if dropped else "")
              + ". Nothing written.")
        for sess, start, turns, ver in dropped:
            print(f"    drop {sess} @ {(start or '')[:19]} turns={turns} version={ver}")
        return 0

    backup = store.with_suffix(store.suffix + ".bak")
    backup.write_text(store.read_text(encoding="utf-8"), encoding="utf-8")
    with open(store, "w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    print(f"Backfilled {store}  (backup: {backup})")
    print(f"  prs set on {got_prs} row(s); subagent spend on {got_sub} row(s)"
          + (f"; corrected on {fixed_sub} row(s)" if fixed_sub else "") + ".")
    for sess, start, turns, ver in dropped:
        print(f"  dropped duplicate {sess} @ {(start or '')[:19]} "
              f"turns={turns} version={ver}")
    still = sum(1 for r in rows if r.get("skill") == args.skill and not r.get("prs"))
    if still:
        print(f"  {still} row(s) still have no PR count — their transcript is gone "
              f"or the invocation names no PR. Left unset rather than guessed.")
    return 0


def cmd_footprint(args):
    skill_dir = Path(args.skill_dir)
    body = skill_dir / "SKILL.md"
    if not body.exists():
        print(f"No SKILL.md at {body}", file=sys.stderr)
        return 1

    def size(path):
        return path.stat().st_size if path.exists() else 0

    body_bytes = size(body)
    refs = {p.name: size(p) for p in sorted((skill_dir / "references").glob("*.md"))}
    # SKILL.md's ladder is explicit about which of these is read when: the index
    # every session, the archive "on demand, never at session start". Printing the
    # archive's 30k under a heading that says "always loaded" put the run's largest
    # number against the one file this skill just stopped loading.
    ALWAYS = ("learnings-index.md",)
    ON_DEMAND = ("learnings-archive.md", "learning-candidates.md", "learnings.md")
    always = {name: size(skill_dir / name)
              for name in ALWAYS if (skill_dir / name).exists()}
    on_demand = {name: size(skill_dir / name)
                 for name in ON_DEMAND if (skill_dir / name).exists()}

    print(f"Static instruction footprint — {skill_dir}")
    print(f"(tokens ≈ bytes/{BYTES_PER_TOKEN}; a relative measure, compare runs not absolutes)\n")
    print(f"{'component':<34}{'bytes':>10}{'≈tokens':>10}")
    print("-" * 54)
    print(f"{'SKILL.md (always loaded)':<34}{body_bytes:>10}{body_bytes//BYTES_PER_TOKEN:>10}")
    for name, count in always.items():
        print(f"{name:<34}{count:>10}{count//BYTES_PER_TOKEN:>10}")
    if on_demand:
        print(f"{'-- on demand, NOT at session start --':<34}")
        for name, count in on_demand.items():
            print(f"{name:<34}{count:>10}{count//BYTES_PER_TOKEN:>10}")
    all_refs = sum(refs.values())
    print(f"{'references/ (all files)':<34}{all_refs:>10}{all_refs//BYTES_PER_TOKEN:>10}")

    # A lane total that omits the always-loaded files is not what a session costs.
    # learnings-index.md is read every session by SKILL.md's own instruction, so it
    # belongs inside the figure, not in a separate block above it.
    always_bytes = sum(always.values())
    print(f"\n{'lane':<20}{'files':>7}{'bytes':>10}{'≈tokens':>10}   (SKILL.md + always-loaded + that lane's references)")
    print("-" * 84)
    for lane, names in LANES.items():
        missing = [n for n in names if n not in refs]
        lane_bytes = body_bytes + always_bytes + sum(refs.get(n, 0) for n in names)
        flag = f"   ⚠ missing: {', '.join(missing)}" if missing else ""
        print(f"{lane:<20}{len(names)+1+len(always):>7}{lane_bytes:>10}{lane_bytes//BYTES_PER_TOKEN:>10}{flag}")

    if args.json:
        print("\n" + json.dumps({
            "skill_md": body_bytes,
            "always": always,
            "references_total": sum(refs.values()),
            "on_demand": on_demand,
            "lanes": {lane: body_bytes + always_bytes + sum(refs.get(n, 0) for n in names)
                      for lane, names in LANES.items()},
        }, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    base = sub.add_parser("baseline", help="reconstruct past runs from transcripts")
    base.add_argument("--skill", default="review-pr")
    base.add_argument("--cwd", default=os.getcwd())
    base.add_argument("--min-turns", type=int, default=5)
    base.add_argument("--all-projects", action="store_true",
                      help="scan every project's transcripts, not just --cwd's")
    base.add_argument("--json", action="store_true")
    base.set_defaults(func=cmd_baseline)

    rec = sub.add_parser("record", help="append this session's run to the metrics store")
    rec.add_argument("--skill", default="review-pr")
    rec.add_argument("--cwd", default=os.getcwd())
    rec.add_argument("--session")
    rec.add_argument("--prs", type=int, help="how many PRs this run covered")
    rec.add_argument("--mode", help="strictness mode / lane")
    rec.add_argument("--note")
    rec.add_argument("--skill-version")
    rec.add_argument("--no-invocation", action="store_true",
                     help="store no prompt text at all (the `invocation` field is the "
                          "only one carrying what the user typed; URLs in it are "
                          "redacted either way)")
    rec.set_defaults(func=cmd_record)

    bf = sub.add_parser("backfill",
                        help="derive prs + subagent spend for already-recorded runs")
    bf.add_argument("--skill", default="review-pr")
    bf.add_argument("--cwd", default=os.getcwd())
    bf.add_argument("--dry-run", action="store_true")
    bf.add_argument("--dedupe", action="store_true",
                    help="drop rows that record a run already recorded — same "
                         "(session, started_at); the fullest record is kept")
    bf.add_argument("--recompute", action="store_true",
                    help="recompute subagent spend even where it is already set — "
                         "needed once, to correct rows written before the spend was "
                         "attributed per run instead of per session")
    bf.set_defaults(func=cmd_backfill)

    rep = sub.add_parser("report", help="compare recorded runs by skill version")
    rep.add_argument("--skill", default="review-pr")
    rep.set_defaults(func=cmd_report)

    foot = sub.add_parser("footprint", help="static instruction-surface measurement")
    foot.add_argument("--skill-dir", default=".claude/skills/review-pr")
    foot.add_argument("--json", action="store_true")
    foot.set_defaults(func=cmd_footprint)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
