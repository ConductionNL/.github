#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# role: tool
"""
check_step_numbering.py — lint the step numbering of one or more skills.

The rule (ConductionNL/.github docs/claude/writing-skills.md → "Step Numbering"):

  1. `## Step N` headings in SKILL.md are whole numbers from 1 upward, in
     document order, ascending by one, no gaps, no duplicates. No `Step 0`.
  2. A single trailing letter (`Step 7a`) is allowed only directly after `Step 7`
     (or `7a` → `7b`); letters run a, b, c without gaps. Nothing after the letter.
  3. Every `Step N` / `Steps N–M` / `Step-N` reference anywhere in the skill
     folder (SKILL.md, references/, scripts/, evals/, learnings) must name a
     heading that exists.

Why this is a CI gate and not a paragraph in a doc: review-pr drifted to 27
steps numbered `0, 1, 0.5, 2, 1a, 2a, 2b, 3, 4, 4a, 4b, 5, 5a … 5c.5 … 6.5b …
8b` and the renumbering (hydra#681) needed three passes because a regex over
"Step N" cannot see `5b` in prose, `post-Step-9`, `Steps 4–9`, or a reference
doc's own internal `Step 1`. The lint catches the drift on the PR that
introduces it, when the fix is one heading instead of 28 files.

Reference docs that carry their OWN `## Step N` headings (a sub-procedure such
as codeberg-thread-resolve.md) are checked against the union of their own
headings and SKILL.md's, because a bare "Step 3" inside them cannot be
attributed mechanically. Those references are listed under --verbose so a
renumbering can review them by hand — that ambiguity is the single biggest
source of wrong references.

Fenced code blocks ARE scanned, deliberately. Skills cite real headings from
inside command blocks and code comments — review-pr's local-testing.md and
re-review-context.md both do — and exempting fences would let exactly those
references rot unseen, since nobody re-reads a code block when renumbering.
The cost is that illustrative output containing a literal `Step 99` fails the
lint. Write such text without digits (`Step <N>`, `Step N`) when the number is
not a real reference; the ID pattern requires a digit, so a placeholder never
matches. Pinned by self-test controls in both directions.

Debt allowlist: skills named in step-numbering-debt.txt (next to this script)
get WARN instead of FAIL, so pre-existing debt cannot block an unrelated PR
while the debt is worked off (ratchet: fix a skill → remove it from the list;
--strict ignores the list). A skill that is NOT on the list must pass fully.

Usage:
  check_step_numbering.py <skill-dir> [<skill-dir> …]
  check_step_numbering.py --strict <skill-dir>       # ignore the debt allowlist
  check_step_numbering.py --verbose <skill-dir>      # also print ambiguous refs
  check_step_numbering.py --self-test                # positive + negative controls
  check_step_numbering.py --audit-allowlist [<root>] # allowlist vs. the whole corpus

Exit: 0 = every skill ok (WARNs allowed), 1 = at least one FAIL, 2 = usage.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_ALLOWLIST = HERE / "step-numbering-debt.txt"

# A heading id as it may appear in the wild: 1, 7a, 0.5, 5c.5, 6.5b, 3.4 …
ID = r"\d+(?:\.\d+)*[a-z]?(?:\.\d+)?"
HEADING_RE = re.compile(rf"^#{{2,3}}\s+Step\s+({ID})(?=[\s:.—–-]|$)", re.M)
# References: "Step 7", "Step-7", "Steps 4–9", "Steps 4-9", "Steps 4 to 9".
# The leading S is case-insensitive: "go back to step 99" is a reference too, and
# renumber_steps.py already flags lowercase ids for human review — a CI gate that
# is laxer than the interactive tool is the wrong way round. Measured over all 121
# skills on development and on this branch: no skill changes verdict, so this
# closes a false negative without moving the debt line.
REF_RE = re.compile(rf"\b[Ss]tep[\s-]({ID})\b")
RANGE_RE = re.compile(rf"\b[Ss]teps\s+({ID})\s*(?:–|-|—|to)\s*({ID})\b")
# "…codeberg-thread-resolve.md) Step 1" / "…post-inline-comments.md Step 3" —
# a reference into ANOTHER doc's own numbering; never checked against SKILL.md.
# SKILL.md is excluded: "→ SKILL.md Step 8" (learnings-index) IS a reference
# into the skill's own numbering and must be checked, not shelved.
OTHER_DOC_RE = re.compile(rf"(?<![\w./-])(?!SKILL\.md)([\w./-]+\.md)\)?\s*(?:§\s*)?[Ss]teps?[\s-](?:{ID})")

TEXT_SUFFIXES = {".md", ".txt", ".py", ".sh", ".json", ".yaml", ".yml"}


@dataclass
class Result:
    skill: str
    fails: list[str] = field(default_factory=list)
    warns: list[str] = field(default_factory=list)
    infos: list[str] = field(default_factory=list)


def split_id(step_id: str) -> tuple[int | None, str]:
    """'7a' → (7, 'a'); '7' → (7, ''); anything else → (None, raw)."""
    m = re.fullmatch(r"(\d+)([a-z]?)", step_id)
    if not m:
        return None, step_id
    return int(m.group(1)), m.group(2)


def check_heading_sequence(ids: list[str]) -> list[str]:
    """Return one message per violation of rules 1 and 2. Empty = clean."""
    problems: list[str] = []
    seen: set[str] = set()
    expected_num = 1
    prev_num: int | None = None
    prev_letter = ""
    for raw in ids:
        if raw in seen:
            problems.append(f"duplicate heading 'Step {raw}'")
        seen.add(raw)
        num, letter = split_id(raw)
        if num is None:
            problems.append(
                f"'Step {raw}' is not 'Step N' or 'Step Na' (no fractions, nothing after the letter)"
            )
            continue
        if num == 0:
            problems.append("'Step 0' is not allowed — steps start at 1")
            continue
        if letter:
            # 7a must follow 7 (or 7<prev letter>) with consecutive letters.
            if prev_num != num:
                problems.append(f"'Step {raw}' has no preceding 'Step {num}'")
            else:
                want = "a" if prev_letter == "" else chr(ord(prev_letter) + 1)
                if letter != want:
                    problems.append(f"'Step {raw}' should be 'Step {num}{want}' (letters run a, b, c without gaps)")
            prev_letter = letter
            continue
        # Plain whole number.
        if num != expected_num:
            problems.append(f"'Step {raw}' follows 'Step {prev_num if prev_num is not None else '(start)'}' — expected 'Step {expected_num}'")
        expected_num = num + 1
        prev_num = num
        prev_letter = ""
    return problems


def heading_ids(text: str) -> list[str]:
    return [m.group(1) for m in HEADING_RE.finditer(text)]


def iter_text_files(skill_dir: Path):
    for path in sorted(skill_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if "__pycache__" in path.parts or "node_modules" in path.parts:
            continue
        yield path


def collect_refs(text: str) -> list[tuple[int, str, str]]:
    """Return (line_no, step_id, kind) for every reference in text."""
    refs: list[tuple[int, str, str]] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        # Strip references that point into another named doc.
        stripped = OTHER_DOC_RE.sub(" ", line)
        for m in RANGE_RE.finditer(stripped):
            refs.append((line_no, m.group(1), "range"))
            refs.append((line_no, m.group(2), "range"))
        # Remove ranges before scanning single refs so "Steps 4–9" is not read as "Step 4".
        singles = RANGE_RE.sub(" ", stripped)
        for m in REF_RE.finditer(singles):
            refs.append((line_no, m.group(1), "ref"))
    return refs


def check_skill(skill_dir: Path, allowlist: set[str], strict: bool, verbose: bool) -> Result:
    res = Result(skill=skill_dir.name)
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        res.fails.append("SKILL.md not found")
        return res

    text = skill_md.read_text(encoding="utf-8", errors="replace")
    ids = heading_ids(text)
    if not ids:
        res.infos.append("no '## Step N' headings — numbering rules do not apply")
        return res

    problems = [f"SKILL.md: {p}" for p in check_heading_sequence(ids)]
    known = set(ids)

    # Reference docs with their own Step headings: refs inside them are ambiguous.
    own_headings: dict[Path, set[str]] = {}
    for path in iter_text_files(skill_dir):
        if path == skill_md or path.suffix.lower() != ".md":
            continue
        local = heading_ids(path.read_text(encoding="utf-8", errors="replace"))
        if local:
            own_headings[path] = set(local)

    for path in iter_text_files(skill_dir):
        body = path.read_text(encoding="utf-8", errors="replace")
        # Heading lines are definitions, not references — in SKILL.md and in a
        # reference doc that numbers its own sub-procedure alike.
        body = HEADING_RE.sub("", body)
        rel = path.relative_to(skill_dir)
        local = own_headings.get(path, set())
        for line_no, step_id, kind in collect_refs(body):
            if step_id in known:
                if local:
                    res.infos.append(f"{rel}:{line_no}: 'Step {step_id}' also exists in this doc's own numbering — ambiguous, review by hand on renumber")
                continue
            if step_id in local:
                res.infos.append(f"{rel}:{line_no}: 'Step {step_id}' resolves to this doc's own heading only")
                continue
            if step_id == "0":
                problems.append(f"{rel}:{line_no}: reference to 'Step 0' — there is no step 0")
                continue
            problems.append(f"{rel}:{line_no}: 'Step {step_id}' names no heading in SKILL.md (headings: {', '.join(ids)})")

    if problems:
        if skill_dir.name in allowlist and not strict:
            res.warns.extend(problems)
        else:
            res.fails.extend(problems)
    if not verbose:
        res.infos = [i for i in res.infos if "do not apply" in i]
    return res


def load_allowlist(path: Path) -> set[str]:
    if not path.exists():
        return set()
    names: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            names.add(line)
    return names


def audit_allowlist(skills_root: Path, allowlist_path: Path) -> int:
    """Report every way the debt allowlist and the corpus can disagree.

    Three drift shapes, all silent until now — the first snapshot shipped with
    one skill missing (opsx-plan-to-issues), which would have turned the CI gate
    red on the next PR to touch that skill, for debt from 2026-08-22:

      - listed, but the skill no longer exists   → the line is dead;
      - listed, but the skill now passes --strict → the ratchet must tighten;
      - fails --strict, but is not listed        → an unrelated PR will go red.

    Whole-corpus by nature, so it is NOT part of the diff-scoped PR gate
    (ADR-020); the workflow runs it on manual dispatch alongside --all.
    """
    listed = load_allowlist(allowlist_path)
    dirs = sorted(p.parent for p in skills_root.glob("*/SKILL.md"))
    if not dirs:
        print(f"  FAIL  no */SKILL.md under {skills_root} — wrong root?", file=sys.stderr)
        return 1
    present = {d.name for d in dirs}
    failing = {d.name for d in dirs if check_skill(d, set(), strict=True, verbose=False).fails}

    problems: list[str] = []
    for name in sorted(listed - present):
        problems.append(f"'{name}' is listed but {skills_root}/{name}/SKILL.md does not exist — delete the line")
    for name in sorted((listed & present) - failing):
        problems.append(f"'{name}' is listed but passes --strict — delete the line, the ratchet only tightens")
    for name in sorted(failing - listed):
        problems.append(f"'{name}' fails --strict but is not listed — the next PR touching it goes red on old debt")

    print(f"  corpus: {len(present)} skills, {len(failing)} failing --strict; allowlist: {len(listed)} entries")
    if problems:
        print(f"  FAIL  allowlist audit ({allowlist_path.name})", file=sys.stderr)
        for pr in problems:
            print(f"        - {pr}", file=sys.stderr)
        return 1
    print("  ok    allowlist audit — every entry earns its place, nothing missing")
    return 0


def report(results: list[Result]) -> int:
    exit_code = 0
    for r in results:
        if r.fails:
            exit_code = 1
            print(f"  FAIL  {r.skill} (step numbering)", file=sys.stderr)
            for f in r.fails:
                print(f"        - {f}", file=sys.stderr)
        elif r.warns:
            print(f"  WARN  {r.skill} (step numbering — on the debt allowlist, not blocking)")
            for w in r.warns:
                print(f"        - {w}")
        else:
            print(f"  ok    {r.skill} (step numbering)")
        for i in r.infos:
            print(f"        · {i}")
    return exit_code


# ---------------------------------------------------------------- self-test

def _fixture(root: Path, name: str, skill_md: str, extra: dict[str, str] | None = None) -> Path:
    d = root / name
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text("---\nname: x\ndescription: y\n---\n" + skill_md, encoding="utf-8")
    for rel, body in (extra or {}).items():
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    return d


def self_test() -> int:
    """Positive controls name the assertion they exercise (a green run that
    proves nothing is worse than no run — hydra CLAUDE.md, gate self-tests)."""
    failures: list[str] = []

    def expect(cond: bool, label: str) -> None:
        if not cond:
            failures.append(label)
        print(("  ok    " if cond else "  FAIL  ") + label)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        clean = _fixture(root, "clean", "## Step 1: A\n## Step 2: B\n## Step 2a: B-sub\n## Step 2b: B-sub2\n## Step 3: C\nSee Step 2a and Steps 1–3.\n",
                         {"references/r.md": "Full protocol for Step 3."})
        r = check_skill(clean, set(), strict=True, verbose=False)
        expect(not r.fails and not r.warns, "clean 1,2,2a,2b,3 with valid refs → ok")

        gap = _fixture(root, "gap", "## Step 1: A\n## Step 3: C\n")
        r = check_skill(gap, set(), strict=True, verbose=False)
        expect(any("expected 'Step 2'" in f for f in r.fails), "gap 1,3 → FAIL names 'expected Step 2'")

        zero = _fixture(root, "zero", "## Step 0: Model\n## Step 1: A\n")
        r = check_skill(zero, set(), strict=True, verbose=False)
        expect(any("Step 0" in f for f in r.fails), "Step 0 heading → FAIL names Step 0")

        frac = _fixture(root, "frac", "## Step 1: A\n## Step 1.5: A-and-a-half\n## Step 2: B\n")
        r = check_skill(frac, set(), strict=True, verbose=False)
        expect(any("not 'Step N' or 'Step Na'" in f for f in r.fails), "1.5 heading → FAIL names the N/Na form")

        orphan = _fixture(root, "orphan", "## Step 1: A\n## Step 2: B\n## Step 2b: B2\n## Step 3: C\n")
        r = check_skill(orphan, set(), strict=True, verbose=False)
        expect(any("should be 'Step 2a'" in f for f in r.fails), "2b without 2a → FAIL names 'should be Step 2a'")

        dup = _fixture(root, "dup", "## Step 1: A\n## Step 2: B\n## Step 2: B again\n")
        r = check_skill(dup, set(), strict=True, verbose=False)
        expect(any("duplicate heading" in f for f in r.fails), "duplicate 2 → FAIL names duplicate")

        dangling = _fixture(root, "dangling", "## Step 1: A\n## Step 2: B\nThen go to Step 9.\n",
                            {"references/r.md": "Runs after Steps 4–5 and post-Step-7."})
        r = check_skill(dangling, set(), strict=True, verbose=False)
        expect(any("'Step 9' names no heading" in f for f in r.fails), "dangling 'Step 9' in SKILL.md → FAIL")
        expect(any("'Step 4' names no heading" in f for f in r.fails), "dangling range 'Steps 4–5' in reference → FAIL")
        expect(any("'Step 7' names no heading" in f for f in r.fails), "dangling hyphenated 'post-Step-7' → FAIL")

        other = _fixture(root, "other", "## Step 1: A\n## Step 2: B\nSee [x](references/x.md) Step 6.\n",
                         {"references/x.md": "## Step 6 — internal\n"})
        r = check_skill(other, set(), strict=True, verbose=False)
        expect(not r.fails, "'x.md) Step 6' points into another doc's numbering → not checked against SKILL.md")

        selfref = _fixture(root, "selfref", "## Step 1: A\n## Step 2: B\n",
                           {"learnings-index.md": "- rule → SKILL.md Step 8\n"})
        r = check_skill(selfref, set(), strict=True, verbose=False)
        expect(any("'Step 8' names no heading" in f for f in r.fails), "'SKILL.md Step 8' in learnings IS a self-reference → dangling → FAIL")

        r = check_skill(gap, {"gap"}, strict=False, verbose=False)
        expect(r.warns and not r.fails, "allowlisted skill with a gap → WARN, exit 0")
        r = check_skill(gap, {"gap"}, strict=True, verbose=False)
        expect(r.fails, "--strict ignores the allowlist → FAIL")

        none = _fixture(root, "none", "# Title\nNo numbered steps here.\n")
        r = check_skill(none, set(), strict=True, verbose=False)
        expect(not r.fails and not r.warns, "skill without Step headings → ok (rules do not apply)")

        # Lowercase references — a false negative until 2026-09-21, both directions pinned.
        lower_bad = _fixture(root, "lower_bad", "## Step 1: A\n## Step 2: B\nGo back to step 99 if this fails.\n")
        r = check_skill(lower_bad, set(), strict=True, verbose=False)
        expect(any("'Step 99' names no heading" in f for f in r.fails), "dangling lowercase 'step 99' → FAIL")

        lower_ok = _fixture(root, "lower_ok", "## Step 1: A\n## Step 2: B\nGo back to step 2 if this fails.\n")
        r = check_skill(lower_ok, set(), strict=True, verbose=False)
        expect(not r.fails, "lowercase 'step 2' naming a real heading → ok (no new false positive)")

        # Fenced code blocks are scanned on purpose — pin the trade-off and its escape.
        fenced_ok = _fixture(root, "fenced_ok", "## Step 1: A\n## Step 2: B\n\n```bash\n# see Step 2 for the flags\necho hi\n```\n")
        r = check_skill(fenced_ok, set(), strict=True, verbose=False)
        expect(not r.fails, "ref inside a fence naming a real heading → ok")

        fenced_bad = _fixture(root, "fenced_bad", "## Step 1: A\n## Step 2: B\n\n```bash\necho \"Reached Step 99 of the build\"\n```\n")
        r = check_skill(fenced_bad, set(), strict=True, verbose=False)
        expect(any("'Step 99' names no heading" in f for f in r.fails), "dangling ref inside a fence → FAIL (fences are scanned deliberately)")

        placeholder = _fixture(root, "placeholder", "## Step 1: A\n## Step 2: B\n\n```bash\necho \"Reached Step <N> of the build\"\n```\n")
        r = check_skill(placeholder, set(), strict=True, verbose=False)
        expect(not r.fails, "digit-free 'Step <N>' placeholder → ok (documented escape for illustrative text)")

        # --audit-allowlist: one fixture corpus, every drift shape it must catch.
        corpus = root / "corpus"
        _fixture(corpus, "passes", "## Step 1: A\n## Step 2: B\n")
        _fixture(corpus, "fails_listed", "## Step 1: A\n## Step 3: C\n")
        _fixture(corpus, "fails_unlisted", "## Step 1: A\n## Step 3: C\n")
        allow_file = root / "allow.txt"

        allow_file.write_text("# comment\nfails_listed\nfails_unlisted\n", encoding="utf-8")
        expect(audit_allowlist(corpus, allow_file) == 0, "allowlist naming exactly the failing skills → audit ok")

        allow_file.write_text("fails_listed\n", encoding="utf-8")
        expect(audit_allowlist(corpus, allow_file) == 1, "failing skill absent from the allowlist → audit FAIL (the #686 blocker)")

        allow_file.write_text("fails_listed\nfails_unlisted\npasses\n", encoding="utf-8")
        expect(audit_allowlist(corpus, allow_file) == 1, "skill that now passes still listed → audit FAIL (stale entry)")

        allow_file.write_text("fails_listed\nfails_unlisted\nghost\n", encoding="utf-8")
        expect(audit_allowlist(corpus, allow_file) == 1, "listed skill that no longer exists → audit FAIL (dead line)")

        expect(audit_allowlist(root / "no-such-root", allow_file) == 1, "corpus root with no SKILL.md → audit FAIL, never a silent pass")

    if failures:
        print(f"\nself-test: {len(failures)} assertion(s) failed", file=sys.stderr)
        return 1
    print("\nself-test: all assertions passed")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("skill_dirs", nargs="*", help="skill directories (each holding a SKILL.md)")
    ap.add_argument("--strict", action="store_true", help="ignore the debt allowlist")
    ap.add_argument("--verbose", action="store_true", help="print ambiguous / informational references")
    ap.add_argument("--allowlist", type=Path, default=DEFAULT_ALLOWLIST, help=f"debt allowlist (default {DEFAULT_ALLOWLIST.name})")
    ap.add_argument("--self-test", action="store_true", help="run the positive + negative controls and exit")
    ap.add_argument("--audit-allowlist", action="store_true",
                    help="audit the debt allowlist against a whole skills corpus (default: the corpus this script lives in)")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.audit_allowlist:
        root = Path(args.skill_dirs[0]).resolve() if args.skill_dirs else HERE.parent.parent
        return audit_allowlist(root, args.allowlist)
    if not args.skill_dirs:
        ap.print_usage(sys.stderr)
        return 2

    allow = load_allowlist(args.allowlist)
    results = [check_skill(Path(d).resolve(), allow, args.strict, args.verbose) for d in args.skill_dirs]
    return report(results)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
