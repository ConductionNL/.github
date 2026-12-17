#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# role: tool
"""
renumber_steps.py — renumber a skill's `## Step N` headings to 1..N and remap
every reference in the skill folder in ONE substitution pass.

What it does, in order:

  1. Reads the `## Step <id>` headings of SKILL.md in DOCUMENT order and maps
     them to 1, 2, 3 … (flat — letters are dropped; the rule allows `7a` but
     nothing in the fleet has a genuine sub-step that survives a re-read).
     Document order is execution order. If a step runs out of order, MOVE the
     section first, then run this tool; it never reorders text.
  2. Refuses when the mapping is ambiguous: a duplicate heading id
     (report-out had `Step 8.5` twice) or a numbering that restarts at 1
     (test-scenario-run). Those need a human to split the sections first.
  3. Rewrites, with a single regex whose alternation is sorted longest-first,
     every `Step <old>`, `Step-<old>` and `Steps <old>–<old>` in: SKILL.md,
     references/**, scripts/**, evals/**, *.md at the skill root. A single pass
     over an old→new map is what makes this safe — applying the pairs one at
     a time re-maps numbers that were already moved (2→4, then 4→9 …).
  4. Leaves two things alone and LISTS them for a human, because the hydra#681
     renumbering got exactly these wrong:
       - references inside a doc that has its own `## Step N` headings
         (codeberg-thread-resolve.md, post-inline-comments.md): a bare
         "Step 3" there may be the doc's own step or SKILL.md's;
       - references that point into another named doc
         ("…codeberg-thread-resolve.md) Step 1").
  5. Prints suspects the regex cannot decide: bare old ids in prose ("from 5b
     onward"), lowercase "step N", "section N", "Stap N", "Steps N–M" ranges it
     did remap (both ends independently — re-read the sentence), and
     dependency direction (a step that reads a value from a HIGHER step).
  6. Prints a verification table — every remapped reference next to the
     title of the step it now names — and runs check_step_numbering.py.

Nothing is written without --apply. Default is a dry run.

Usage:
  renumber_steps.py <skill-dir>                # dry run: map + suspects + table
  renumber_steps.py --apply <skill-dir>        # write the changes
  renumber_steps.py --map 6.5b=20 <skill-dir>  # pin one old id to a new number
  renumber_steps.py --self-test
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ID = r"\d+(?:\.\d+)*[a-z]?(?:\.\d+)?"
HEADING_RE = re.compile(rf"^(#{{2,3}}\s+Step\s+)({ID})(?=[\s:.—–-]|$)", re.M)
# SKILL.md excluded on purpose: "→ SKILL.md Step 8" is a reference into the
# skill's own numbering and must be remapped, not protected.
OTHER_DOC_RE = re.compile(rf"(?<![\w./-])(?!SKILL\.md)[\w./-]+\.md\)?\s*(?:§\s*)?Steps?[\s-]{ID}")
TEXT_SUFFIXES = {".md", ".txt", ".py", ".sh", ".json", ".yaml", ".yml"}


def heading_ids(text: str) -> list[str]:
    return [m.group(2) for m in HEADING_RE.finditer(text)]


def heading_titles(text: str) -> dict[str, str]:
    titles: dict[str, str] = {}
    for m in re.finditer(rf"^#{{2,3}}\s+Step\s+({ID})[\s:.—–-]*(.*)$", text, re.M):
        titles[m.group(1)] = m.group(2).strip()
    return titles


def build_map(ids: list[str], pins: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    problems: list[str] = []
    seen: set[str] = set()
    for i in ids:
        if i in seen:
            problems.append(f"duplicate heading 'Step {i}' — split or merge the sections by hand first")
        seen.add(i)
    if ids.count("1") > 1:
        problems.append("numbering restarts at 'Step 1' — two sequences in one file; decide which is the skill's before renumbering")
    mapping = {old: str(n) for n, old in enumerate(ids, 1)}
    for old, new in pins.items():
        if old not in mapping:
            problems.append(f"--map {old}={new}: 'Step {old}' is not a heading")
        mapping[old] = new
    return mapping, problems


def iter_text_files(skill_dir: Path):
    for path in sorted(skill_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES and "__pycache__" not in path.parts:
            yield path


def make_ref_regex(mapping: dict[str, str]) -> re.Pattern[str]:
    alt = "|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True))
    # Group 1: "Step " / "Step-" / "Steps A–" prefix; group 2: the old id.
    return re.compile(rf"(\bSteps?[\s-](?:(?:{alt})\s*(?:–|-|—|to)\s*)?)({alt})\b")


def remap_text(text: str, mapping: dict[str, str], rx: re.Pattern[str]) -> tuple[str, list[tuple[str, str]]]:
    """Remap every reference in text. Returns (new_text, [(old,new), …]).
    Lines that point into another named .md doc are protected first."""
    changes: list[tuple[str, str]] = []
    out_lines: list[str] = []
    for line in text.splitlines(keepends=True):
        protected: list[str] = []

        def shelve(m: re.Match[str]) -> str:
            protected.append(m.group(0))
            return f"\x00{len(protected) - 1}\x00"

        work = OTHER_DOC_RE.sub(shelve, line)

        def sub_range_or_single(m: re.Match[str]) -> str:
            prefix, old = m.group(1), m.group(2)
            # The prefix itself may contain the first end of a range → remap it too.
            def sub_prefix(pm: re.Match[str]) -> str:
                changes.append((pm.group(0), mapping[pm.group(0)]))
                return mapping[pm.group(0)]
            alt_first = re.compile(r"(?<=[\s-])(" + "|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True)) + r")(?=\s*(?:–|-|—|to)\s*$)")
            prefix = alt_first.sub(sub_prefix, prefix)
            changes.append((old, mapping[old]))
            return prefix + mapping[old]

        work = rx.sub(sub_range_or_single, work)
        work = re.sub("\x00(\\d+)\x00", lambda m: protected[int(m.group(1))], work)
        out_lines.append(work)
    return "".join(out_lines), changes


def find_suspects(text: str, mapping: dict[str, str], rel: str) -> list[str]:
    out: list[str] = []
    lettered = [k for k in mapping if not k.isdigit()]
    for n, line in enumerate(text.splitlines(), 1):
        for old in lettered:
            if re.search(rf"(^|[^\w./§-]){re.escape(old)}(?![\w/-])", line) and not re.search(rf"Step[\s-]{re.escape(old)}\b", line):
                out.append(f"{rel}:{n}: bare '{old}' without 'Step ' — was this a step reference?  | {line.strip()[:110]}")
        if re.search(r"\b(step|stap)\s+\d", line):
            out.append(f"{rel}:{n}: lowercase 'step N' / 'Stap N' not remapped  | {line.strip()[:110]}")
        if re.search(r"\bsection\s+\d+[a-z]?\b", line, re.I):
            out.append(f"{rel}:{n}: 'section N' — a reference doc's own numbering may need the same treatment  | {line.strip()[:110]}")
        if OTHER_DOC_RE.search(line):
            out.append(f"{rel}:{n}: points into another doc's numbering — left alone  | {line.strip()[:110]}")
    return out


def dependency_direction(text: str, titles_new: dict[str, str]) -> list[str]:
    """A step that says 'from Step N' / 'Step N already fetched' with N > itself
    reads a value that does not exist yet: the section order is wrong."""
    out: list[str] = []
    cur: int | None = None
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^#{2,3}\s+Step\s+(\d+)", line)
        if m:
            cur = int(m.group(1))
            continue
        if cur is None:
            continue
        for ref in re.finditer(r"(from|in|by|per|built in|already fetched in|reuse the)\s+Step\s+(\d+)", line, re.I):
            target = int(ref.group(2))
            if target > cur and re.search(r"from|already|reuse|built", ref.group(1), re.I):
                out.append(f"SKILL.md:{n}: Step {cur} reads something 'from Step {target}' which runs LATER — move the section, do not just renumber  | {line.strip()[:100]}")
    return out


def run(skill_dir: Path, apply: bool, pins: dict[str, str]) -> int:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        print(f"error: {skill_md} not found", file=sys.stderr)
        return 2
    text = skill_md.read_text(encoding="utf-8")
    ids = heading_ids(text)
    if not ids:
        print("no '## Step N' headings — nothing to renumber")
        return 0
    mapping, problems = build_map(ids, pins)
    if problems:
        print("REFUSING — the mapping is ambiguous:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1

    print("Mapping (document order → 1..N):")
    titles_old = heading_titles(text)
    for old in ids:
        mark = "" if old == mapping[old] else "  ←"
        print(f"  Step {old:>6} → Step {mapping[old]:<3} {titles_old[old][:60]}{mark}")

    # Docs with their own Step headings are never remapped — listed instead.
    own: dict[Path, list[str]] = {}
    for path in iter_text_files(skill_dir):
        if path != skill_md and path.suffix.lower() == ".md":
            h = heading_ids(path.read_text(encoding="utf-8", errors="replace"))
            if h:
                own[path] = h

    rx = make_ref_regex(mapping)
    new_texts: dict[Path, str] = {}
    all_changes: dict[Path, list[tuple[str, str]]] = {}
    suspects: list[str] = []
    for path in iter_text_files(skill_dir):
        rel = str(path.relative_to(skill_dir))
        body = path.read_text(encoding="utf-8", errors="replace")
        if path in own:
            refs = [f"{rel}:{n}: {l.strip()[:110]}" for n, l in enumerate(body.splitlines(), 1) if re.search(r"\bSteps?[\s-]\d", l)]
            suspects.extend(f"{r}   [doc has its own Step {', '.join(own[path])} — remap BY HAND]" for r in refs)
            continue
        if path == skill_md:
            # Renumber headings via the same map, then refs in the rest.
            body = HEADING_RE.sub(lambda m: m.group(1) + mapping[m.group(2)], body)
            # Protect the freshly renumbered heading lines from the reference pass.
            head_lines = [l for l in body.splitlines(keepends=True) if HEADING_RE.match(l)]
            body_wo = HEADING_RE.sub(lambda m: m.group(1) + "\x01" + m.group(2), body)
            new_body, changes = remap_text(body_wo, mapping, rx)
            new_body = new_body.replace("\x01", "")
            _ = head_lines
        else:
            new_body, changes = remap_text(body, mapping, rx)
        suspects.extend(find_suspects(body, mapping, rel))
        if new_body != body:
            new_texts[path] = new_body
            all_changes[path] = changes

    titles_new = {mapping[k]: v for k, v in titles_old.items()}
    print("\nReferences remapped (old → new  = title of the step now named):")
    total = 0
    for path, changes in all_changes.items():
        for old, new in changes:
            total += 1
            print(f"  {str(path.relative_to(skill_dir)):<48} Step {old:>5} → Step {new:<3} = {titles_new.get(new, '??')[:50]}")
    print(f"  ({total} reference(s) in {len(all_changes)} file(s))")

    if suspects:
        print("\nSUSPECTS — the regex cannot decide these; read every line:")
        for s in suspects:
            print(f"  ! {s}")
    deps = dependency_direction(new_texts.get(skill_md, text), titles_new)
    if deps:
        print("\nORDER — renumbering preserved a backwards dependency; move the section instead:")
        for d in deps:
            print(f"  ! {d}")

    if not apply:
        print("\nDry run — nothing written. Re-run with --apply.")
        return 0
    for path, body in new_texts.items():
        path.write_text(body, encoding="utf-8")
    print(f"\nWrote {len(new_texts)} file(s).")
    check = HERE / "check_step_numbering.py"
    if check.exists():
        print("\nRunning check_step_numbering.py --strict --verbose:")
        return subprocess.call([sys.executable, str(check), "--strict", "--verbose", str(skill_dir)])
    return 0


# ---------------------------------------------------------------- self-test

def self_test() -> int:
    failures: list[str] = []

    def expect(cond: bool, label: str) -> None:
        if not cond:
            failures.append(label)
        print(("  ok    " if cond else "  FAIL  ") + label)

    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "s"
        (d / "references").mkdir(parents=True)
        (d / "SKILL.md").write_text(
            "---\nname: s\ndescription: d\n---\n"
            "## Step 0: Model\nPass it to Step 6.\n"
            "## Step 1: Parse\n## Step 0.5: Platform\nresolve once in Step 0.5\n"
            "## Step 2: Fetch\nSee Steps 2–6 and post-Step-6 and Step 5c.5.\n"
            "## Step 5c.5: Delta\n## Step 6: Analyse\nUses {X} from Step 0.\n", encoding="utf-8")
        (d / "references" / "plain.md").write_text("Full protocol for Step 5c.5. Step 1 parsed it.\n", encoding="utf-8")
        (d / "references" / "own.md").write_text("## Step 1 — list\n## Step 2 — resolve\nSee Step 1 and SKILL Step 6.\n", encoding="utf-8")
        (d / "learnings.md").write_text("Rule → SKILL.md Step 2. Also [own](references/own.md) Step 2 stays.\n", encoding="utf-8")

        rc = run(d, apply=True, pins={})
        skill = (d / "SKILL.md").read_text()
        expect(heading_ids(skill) == ["1", "2", "3", "4", "5", "6"], "headings 0,1,0.5,2,5c.5,6 → 1..6")
        expect("Pass it to Step 6." in skill, "'Step 6' (old 6) → 'Step 6' (new 6) — same number, no double-mapping")
        expect("resolve once in Step 3" in skill, "'Step 0.5' → 'Step 3' (longest-first alternation, not 'Step 3.5')")
        expect("Steps 4–6" in skill, "range 'Steps 2–6' → 'Steps 4–6' (both ends)")
        expect("post-Step-6" in skill, "'post-Step-6' hyphen form remapped (old 6 → new 6)")
        expect("Step 5." in skill and "5c.5" not in skill, "'Step 5c.5' → 'Step 5' (dot-letter id handled)")
        expect("from Step 1." in skill, "'from Step 0' → 'from Step 1'")
        plain = (d / "references" / "plain.md").read_text()
        expect("Step 5." in plain and "Step 2 parsed" in plain, "plain reference doc remapped (5c.5→5, 1→2)")
        own = (d / "references" / "own.md").read_text()
        expect("See Step 1 and SKILL Step 6." in own, "doc with its own Step headings is NOT touched")
        learn = (d / "learnings.md").read_text()
        expect("SKILL.md Step 4." in learn and "own.md) Step 2 stays" in learn, "learnings: SKILL ref remapped, other-doc ref protected")
        expect(rc == 0, "post-apply check_step_numbering --strict passes")

        # Ambiguity refusal.
        d2 = Path(tmp) / "dup"
        d2.mkdir()
        (d2 / "SKILL.md").write_text("---\nname: s\ndescription: d\n---\n## Step 1: A\n## Step 3.5: B\n## Step 3.5: C\n", encoding="utf-8")
        expect(run(d2, apply=False, pins={}) == 1, "duplicate heading id → refuses (exit 1)")

    if failures:
        print(f"\nself-test: {len(failures)} assertion(s) failed", file=sys.stderr)
        return 1
    print("\nself-test: all assertions passed")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("skill_dir", nargs="?", help="skill directory holding SKILL.md")
    ap.add_argument("--apply", action="store_true", help="write changes (default: dry run)")
    ap.add_argument("--map", action="append", default=[], metavar="OLD=NEW", help="pin an old id to a new number")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.skill_dir:
        ap.print_usage(sys.stderr)
        return 2
    pins = dict(p.split("=", 1) for p in args.map)
    return run(Path(args.skill_dir).resolve(), args.apply, pins)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
