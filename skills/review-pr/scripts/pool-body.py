#!/usr/bin/env python3
"""Render the pool-mode verdict body from what the session measured (review-pr, references/pool-mode.md §6-7).

  pool-body.py --ref <owner/repo#n> --head <sha> --facts <facts.json> --out <dir> --version <skill version>
               [--fixed <sha> ...] [--promo-check <file>]

The session records what it did in facts.json; this script reads the PR's file list and its required checks from the
GitHub REST API itself, works out what was left unread, derives the verdict, and writes body.md and result.json.
A body therefore says only what the session did and what the API answered. Free text that claims more than that
("the whole diff", "all good", "base unchanged") is refused, exit 2, with the reason.

facts.json:
  {"summary": "What the PR does, one or two sentences.",
   "strictness": "Quick|Standard|Thorough|Strict",
   "gates": "ci|ran|skipped", "gates_note": "ran locally: 0 failed",
   "spec": "openspec/changes/<name> or the story it closes, or null",
   "files": [{"path": "lib/A.php", "read": "full"},
             {"path": "lib/B.php", "read": "partial", "hunks": ["@@ -10,7 +10,9 @@"], "reason": "..."},
             {"path": "lib/C.php", "read": "searched", "reason": "grep for X only"}],
   "other_reads": [{"what": "release notes of foo 1.2.3 to 1.2.4", "source": "<url>"}],
   "base_facts": [{"text": "src/x.js is identical on main", "source": "gh api repos/o/r/compare/main...<sha>"}],
   "findings": [{"severity": "🔴|🟡|🟢", "text": "...", "inline": "path:line", "fixed_by": "<sha>"}]}

Exit codes: 0 rendered (the verdict is printed), 2 facts refused, 3 the API could not be read.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

EXCLUDED = re.compile(
    r"(^|/)(composer\.lock|package-lock\.json|yarn\.lock|pnpm-lock\.yaml)$"
    r"|(^|/)sigrid[^/]*\.ya?ml$|^tools/sig/deptrac/areas\.yaml$|(^|/)l10n/"
    r"|baseline[^/]*\.(xml|neon|json|txt)$|(^|/)\.phpcs-baseline"
    r"|(^|/)__snapshots__/|\.snap$|-snapshots/"
    r"|^js/|^dist/|(^|/)dist/"
    # Generated from the code: the OpenAPI description and its TypeScript types (openapi-extractor), and the Newman
    # collection built by tests/postman/build-collection.mjs (Ruben, 2 Jan 2027: counting them forced split requests on
    # Tables PRs whose hand-written part was small).
    r"|(^|/)openapi(-[a-z]+)?\.json$|(^|/)src/types/openapi/|\.postman_collection\.json$")
GREEN = {"success", "skipped", "neutral"}
RED = {"failure", "timed_out", "cancelled", "action_required", "startup_failure", "error"}
SPLIT_LINES = 1000
ACROSS_RUNS_BEFORE = "2026-12-30T20:00:00Z"
PROMOTION_HEAD = re.compile(r"^(development|beta|feature/(test-coverage|performance|refactoring))$")
STABLE_BASE = re.compile(r"^(main|stable\d*|stable/.+|release/.+)$")

# Claims a session cannot back by what it read: they describe the whole PR, the whole base or the future.
GLOBAL_CLAIMS = [
    (r"\b(the )?(whole|entire|full|complete) (diff|pr|change ?set|patch)\b", "says the whole diff was read"),
    (r"\b(read|reviewed|checked|opened|went through) (every|all)( the)?( changed)? files?\b", "says every file was read"),
    (r"\breviewed (everything|it all|all of it)\b", "says everything was reviewed"),
    (r"\ball (good|fine|clear|green)\b|\blgtm\b|\blooks good\b", "a blanket approval instead of findings"),
    (r"\ball (the )?(required )?checks( are| were)? (green|passing|passed)\b", "states the checks; the Checks section does that"),
    (r"\bnothing else\b|\bno other (changes|problems|issues)\b", "says nothing else is wrong"),
    (r"\b(fully|thoroughly|exhaustively) (reviewed|read|checked|tested)\b", "claims a full review"),
    (r"\bno regressions?\b|\bbreaks nothing\b|\bsafe to merge\b", "predicts the merge outcome"),
]
BASE_CLAIMS = re.compile(
    r"\b(base|main|development|upstream)( branch)? (is |was )?(unchanged|already|has already|already has|carries)\b"
    r"|\balready (on|in) (main|development|the base)\b|\bduplicates? (main|the base|development)\b"
    r"|\b(merged|landed) (into|on) (main|development)\b", re.I)
SEVERITIES = ("🔴", "🟡", "🟢")
READS = ("full", "partial", "searched")


def gh(path):
    """GET a REST path with gh, paginated, as parsed JSON."""
    out = subprocess.run(["gh", "api", "--paginate", "--slurp", path], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh api {path}: {out.stderr.strip()[:300]}")
    pages = json.loads(out.stdout or "[]")
    if pages and isinstance(pages[0], list):
        return [x for page in pages for x in page]
    if len(pages) == 1:
        return pages[0]
    merged = {}
    for page in pages:
        for k, v in page.items():
            merged[k] = merged.get(k, []) + v if isinstance(v, list) else v
    return merged


def lint(facts):
    """Reasons the free text of facts.json claims more than a session can measure; empty when it may go out."""
    texts = [("summary", facts.get("summary", "")), ("gates_note", facts.get("gates_note", ""))]
    texts += [(f"findings[{i}]", f.get("text", "")) for i, f in enumerate(facts.get("findings", []))]
    texts += [(f"files[{i}].reason", f.get("reason", "")) for i, f in enumerate(facts.get("files", []))]
    problems = []
    for where, text in texts:
        for pattern, why in GLOBAL_CLAIMS:
            m = re.search(pattern, text or "", re.I)
            if m:
                problems.append(f"{where}: '{m.group(0)}' {why}; name what was read instead")
        m = BASE_CLAIMS.search(text or "")
        if m:
            problems.append(f"{where}: '{m.group(0)}' is a claim about the base; put it in base_facts with the call "
                            "that measured it")
    for i, b in enumerate(facts.get("base_facts", [])):
        if not (b.get("text") and b.get("source")):
            problems.append(f"base_facts[{i}]: needs both text and the source call that measured it")
    for i, o in enumerate(facts.get("other_reads", [])):
        if not (o.get("what") and o.get("source")):
            problems.append(f"other_reads[{i}]: needs both what and source")
    for i, f in enumerate(facts.get("findings", [])):
        if f.get("severity") not in SEVERITIES:
            problems.append(f"findings[{i}]: severity must be one of {' '.join(SEVERITIES)}")
    for i, f in enumerate(facts.get("files", [])):
        if f.get("read") not in READS:
            problems.append(f"files[{i}]: read must be one of {', '.join(READS)}")
        elif f["read"] != "full" and not f.get("reason"):
            problems.append(f"files[{i}] ({f.get('path')}): a {f['read']} read needs its reason")
    if facts.get("strictness") not in ("Quick", "Standard", "Thorough", "Strict"):
        problems.append("strictness must be Quick, Standard, Thorough or Strict")
    if facts.get("gates") not in ("ci", "ran", "skipped"):
        problems.append("gates must be ci, ran or skipped")
    return problems


def states_on(o, r, sha, names):
    """{name: (green|red|pending|missing, conclusion)} for the named checks on exactly this commit."""
    runs = gh(f"repos/{o}/{r}/commits/{sha}/check-runs?per_page=100")
    runs = runs.get("check_runs", []) if isinstance(runs, dict) else runs
    latest = {}
    for run in runs:
        key = run.get("started_at") or ""
        if run["name"] not in latest or key > (latest[run["name"]].get("started_at") or ""):
            latest[run["name"]] = run
    statuses = gh(f"repos/{o}/{r}/commits/{sha}/status").get("statuses", [])
    state = {}
    for name in names:
        run = latest.get(name)
        if run:
            c = run.get("conclusion")
            state[name] = ("pending" if run.get("status") != "completed" else "green" if c in GREEN else "red",
                           c or run.get("status"))
            continue
        st = next((s for s in statuses if s.get("context") == name), None)
        state[name] = (("missing", "none") if not st else ("green" if st["state"] == "success" else "pending"
                       if st["state"] == "pending" else "red", st["state"]))
    return state


def check_state(o, r, base, head):
    """{name: green|red|pending|missing} for the base branch's required checks on exactly this head."""
    rules = gh(f"repos/{o}/{r}/rules/branches/{base}")
    required = sorted({c["context"] for rule in rules if rule.get("type") == "required_status_checks"
                       for c in rule.get("parameters", {}).get("required_status_checks", [])})
    return {n: s for n, (s, _) in states_on(o, r, head, required).items()}


def base_state(o, r, base, red):
    """How the checks red on the PR head stand on the base branch's head: {"sha", "checks": {name: (state,
    conclusion)}}, or {"error": why} when the base cannot be read. A red shared with the base head is inherited."""
    if not red:
        return {}
    try:
        sha = gh(f"repos/{o}/{r}/branches/{base}")["commit"]["sha"]
        return {"sha": sha, "checks": states_on(o, r, sha, red)}
    except (RuntimeError, KeyError, TypeError) as e:
        return {"error": str(e)[:200]}


def inherited(base):
    """Names of the checks that are red on the base head too."""
    return {n for n, (s, _) in base.get("checks", {}).items() if s == "red"}


def is_promotion(pr):
    return bool(PROMOTION_HEAD.match(pr["head"]["ref"]) and STABLE_BASE.match(pr["base"]["ref"]))


def decide(findings, strictness, checks, unread_hand, hand_lines, pr, fixed, base=None):
    """(verdict, reason). HOLD posts nothing: the worker unclaims. A red required check holds unless the same check is
    red on the base head too (read from the API); a base that is green or unreadable holds."""
    red = [n for n, s in checks.items() if s == "red" and n not in inherited(base or {})]
    blockers = [f for f in findings if f["severity"] == "🔴" and not f.get("fixed_by")]
    if strictness == "Strict":
        blockers += [f for f in findings if f["severity"] == "🟡" and not f.get("fixed_by")]
    if blockers:
        return "CHANGES", f"{len(blockers)} blocking finding(s) in the parts read"
    if unread_hand:
        if pr["created_at"] < ACROSS_RUNS_BEFORE or is_promotion(pr):
            return "PROGRESS", f"{len(unread_hand)} hand-written file(s) not read in full yet; the next run continues"
        if hand_lines > SPLIT_LINES:
            return "CHANGES", (f"{hand_lines} hand-written lines, {len(unread_hand)} file(s) not read in full in the "
                               f"time; a split into parts of at most {SPLIT_LINES} lines is asked")
        return "HOLD", f"{len(unread_hand)} hand-written file(s) not read in full; unclaim, post nothing"
    if red:
        why = "the base state could not be read" if (base or {}).get("error") else "not red on the base head"
        return "HOLD", (f"required check(s) red on this head and {why}: {', '.join(red)}; "
                        "no approval over a red check")
    tail = "; the red checks are red on the base head too" if inherited(base or {}) else ""
    if fixed:
        return "FIXED", f"every blocking finding is fixed in the listed commits, every hand-written file read{tail}"
    return "APPROVE", f"no blocking finding in the files read, every hand-written file read{tail}"


def render(pr, facts, files, checks, verdict, reason, hand_lines, version, inline, fixed, promo, read_at, base=None):
    head = pr["head"]["sha"]
    by_path = {f["path"]: f for f in facts.get("files", [])}
    full, partial, searched, unread, excluded = [], [], [], [], []
    for f in files:
        p = f["filename"]
        if EXCLUDED.search(p):
            excluded.append(p)
            continue
        rec = by_path.get(p, {"read": None})
        {"full": full, "partial": partial, "searched": searched}.get(rec["read"], unread).append(rec if rec["read"] else p)
    out = []
    if verdict == "PROGRESS":
        out.append(f"Review progress (head {head[:12]}): {reason}.")
    out += [facts["summary"].strip(), "", "**What I read** (this session, head " + head[:12] + ")"]
    if promo:
        out.append("- `bin/review-queue.py promo-check` output, verbatim:")
        out += ["", "```", promo.strip(), "```", ""]
    if full:
        out.append(f"- Full diff of {len(full)} file(s): " + ", ".join(f"`{x['path']}`" for x in full))
    for x in partial:
        out.append(f"- Part of `{x['path']}`: hunks {', '.join(x.get('hunks', [])) or 'named above'} only "
                   f"({x['reason']})")
    for x in searched:
        out.append(f"- Searched, not read: `{x['path']}` ({x['reason']})")
    if unread:
        out.append("- Not opened in this session: " + ", ".join(f"`{p}`" for p in unread))
    if excluded:
        out.append("- Left out by rule (lock, generated, baseline or build output): " +
                   ", ".join(f"`{p}`" for p in excluded))
    for o in facts.get("other_reads", []):
        out.append(f"- Also read: {o['what']} ({o['source']})")
    out.append(f"- Checked against: {facts.get('spec') or 'no spec or story named by the PR'}")
    for b in facts.get("base_facts", []):
        out.append(f"- Measured on the base: {b['text']} ({b['source']})")
    out += ["", f"**Checks** (required checks of `{pr['base']['ref']}` on {head[:12]}, read from the GitHub API at {read_at})"]
    if checks:
        for state in ("red", "pending", "missing", "green"):
            names = [n for n, s in checks.items() if s == state]
            if names:
                out.append(f"- {state}: " + ", ".join(f"`{n}`" for n in names))
    else:
        out.append("- the base branch names no required checks")
    base, o_r = base or {}, pr["base"].get("repo", {}).get("full_name", "<owner>/<repo>")
    if base.get("error"):
        out.append(f"- The base head of `{pr['base']['ref']}` could not be read ({base['error']})")
    elif base.get("sha"):
        for name, (state, conclusion) in base["checks"].items():
            out.append(f"- `{name}` on the base head `{pr['base']['ref']}` {base['sha'][:12]}: {state} "
                       f"(conclusion `{conclusion}`, GET repos/{o_r}/commits/{base['sha']}/check-runs)")
    gates_note = facts.get("gates_note", "").strip()
    out.append(f"- Gates: {facts['gates']}" + (f" ({gates_note})" if gates_note else ""))
    out += ["", "**Findings**"]
    findings = facts.get("findings", [])
    for f in findings:
        where = f" (inline on `{f['inline']}`)" if f.get("inline") else ""
        sha = next((s for s in fixed if s.startswith(f.get("fixed_by") or "-")), f.get("fixed_by") or "")
        done = f" Fixed in {sha[:12]}." if f.get("fixed_by") else ""
        out.append(f"- {f['severity']} {f['text'].strip()}{where}{done}")
    if not findings:
        out.append("- None in the parts listed under What I read.")
    if fixed:
        out += ["", "**Fix commits** (on this PR, read from the API): " + ", ".join(s[:12] for s in fixed)]
    out += ["", f"**Verdict**: {verdict}, because {reason}. {hand_lines} hand-written lines in the PR."]
    if verdict != "PROGRESS":
        out += ["", f"review-pr {version}: strictness {facts['strictness']}, {inline} findings inline, gates {facts['gates']}"]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--fixed", nargs="*", default=[])
    ap.add_argument("--promo-check")
    a = ap.parse_args(argv)
    m = re.match(r"^([\w.-]+)/([\w.-]+)#(\d+)$", a.ref)
    if not m:
        sys.exit("ref must be owner/repo#n")
    o, r, n = m.groups()
    with open(a.facts) as fh:
        facts = json.load(fh)
    problems = lint(facts)
    try:
        pr = gh(f"repos/{o}/{r}/pulls/{n}")
        if not pr["head"]["sha"].startswith(a.head):
            print(f"stale: the PR head is {pr['head']['sha'][:12]}, you reviewed {a.head[:12]}")
            return 4
        files = gh(f"repos/{o}/{r}/pulls/{n}/files?per_page=100")
        checks = check_state(o, r, pr["base"]["ref"], pr["head"]["sha"])
        base = base_state(o, r, pr["base"]["ref"], [c for c, s in checks.items() if s == "red"])
        commits = {c["sha"] for c in gh(f"repos/{o}/{r}/pulls/{n}/commits?per_page=100")} if a.fixed else set()
    except RuntimeError as e:
        print(f"api: {e}", file=sys.stderr)
        return 3
    fixed = []
    for s in a.fixed:
        full = next((c for c in commits if c.startswith(s)), None)
        if not full:
            problems.append(f"--fixed {s}: not a commit of this PR")
        else:
            fixed.append(full)
    for i, f in enumerate(facts.get("findings", [])):
        if f.get("fixed_by") and not any(x.startswith(f["fixed_by"]) for x in fixed):
            problems.append(f"findings[{i}]: fixed_by {f['fixed_by']} is not among --fixed")
    paths = {f["filename"] for f in files}
    for i, f in enumerate(facts.get("files", [])):
        if f.get("path") not in paths:
            problems.append(f"files[{i}]: {f.get('path')} is not a file this PR changes")
    not_green = [c for c, s in checks.items() if s != "green"]
    if facts.get("gates") == "ci" and not_green:
        problems.append(f"gates ci needs every required check green on this head; not green: {', '.join(not_green)}")
    promo = ""
    if a.promo_check:
        with open(a.promo_check) as fh:
            promo = fh.read()
    if promo and not is_promotion(pr):
        problems.append("--promo-check is for promotion PRs only")
    if problems:
        print("refused, fix facts.json and run again:\n- " + "\n- ".join(problems))
        return 2
    hand = [f for f in files if not EXCLUDED.search(f["filename"])]
    hand_lines = sum(f.get("additions", 0) + f.get("deletions", 0) for f in hand)
    full_paths = {f["path"] for f in facts.get("files", []) if f["read"] == "full"}
    unread_hand = [] if promo else [f["filename"] for f in hand if f["filename"] not in full_paths]
    os.makedirs(a.out, exist_ok=True)
    comments_path = os.path.join(a.out, "comments.json")
    inline = 0
    if os.path.exists(comments_path):
        with open(comments_path) as fh:
            inline = len(json.load(fh))
    verdict, reason = decide(facts.get("findings", []), facts["strictness"], checks, unread_hand, hand_lines, pr, fixed,
                             base)
    read_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    body = render(pr, facts, files, checks, verdict, reason, hand_lines, a.version, inline, fixed, promo, read_at,
                  base)
    body_path = os.path.join(a.out, "body.md")
    hold_path = os.path.join(a.out, "hold.md")
    for p in (body_path, hold_path):
        if os.path.exists(p):
            os.remove(p)
    with open(hold_path if verdict == "HOLD" else body_path, "w") as fh:
        fh.write(body)
    result = {"ref": a.ref, "head": pr["head"]["sha"], "verdict": verdict, "reason": reason,
              "strictness": facts["strictness"], "hand_lines": hand_lines, "gates": facts["gates"],
              "findings_inline": inline, "checks": checks,
              "base_head": base.get("sha", ""), "inherited_red": sorted(inherited(base)),
              "unread": unread_hand, "fixed": fixed,
              "post": verdict in ("APPROVE", "CHANGES", "FIXED"), "ignored": []}
    with open(os.path.join(a.out, "result.json"), "w") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    print(f"review-pr pool: {verdict}, {inline} inline, gates {facts['gates']} -> {a.out} ({reason})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
