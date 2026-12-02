#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate 132 — unbounded-object-search (ADR-128 Decision 8).

Object queries are bounded. A ``findAll(``, ``searchObjects(`` or
``searchObjectsAsArrays(`` call in ``lib/`` passes a limit, or says it really
needs every row with a ``// unbounded: <reason>`` comment. OpenRegister's PHP
methods apply no default today: ``findAll()`` without a limit reads every row,
and ``searchObjects()`` without ``_limit`` runs with no SQL ``LIMIT``.

A call is judged on its arguments, and on the code of its own method before
the call when an argument is a variable (``$query['_limit'] = 50;`` and then
``searchObjects($query)``):

  bounded      a ``limit`` / ``_limit`` key, a ``limit:`` named argument, a
               ``$limit`` variable, or a positive integer as findAll's first
               argument
  unlimited    an explicit unlimited value (``'_limit' => false|0|null|'all'|
               'unlimited'|'none'``, ``limit: null``, ``ListQuery::UNBOUNDED``,
               ``findAll(null``): a finding unless the comment says why
  unbounded    no limit at all: a finding unless the comment says why

The comment sits on the call's own lines or on the comment lines directly
above the statement. ``// unbounded:`` with no reason after it is a finding.

Diff-scoped per ADR-020: a call is in scope when the change added or edited
one of its lines. ``--all`` judges every call, for the fleet work-list.

Exit codes:
  0  calls in scope, none unbounded
  1  findings
  2  the diff base does not resolve
  3  no call in scope (the change touched none, or the tree has none)
  4  no PHP under lib/

Usage:
    check_unbounded_object_search.py <repo-root> [--base REF] [--all]
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from source_scope import php_mask  # noqa: E402

GATE = '[gate-132] unbounded-object-search'

EXIT_FINDINGS = 1
EXIT_NO_BASE = 2
EXIT_EMPTY_SCOPE = 3
EXIT_NOT_APPLICABLE = 4

CALL_RE = re.compile(r'(?:->|::)\s*(findAll|searchObjects|searchObjectsAsArrays)\s*\(')
UNLIMITED_RE = re.compile(
    r"""['"]_?limit['"]\s*\]?\s*=>?\s*(?:false|0|null|['"](?:all|unlimited|none)['"])(?![\w.])"""
    r"""|\blimit\s*:\s*null\b"""
    r"""|ListQuery::UNBOUNDED\b""",
    re.IGNORECASE,
)
LIMIT_RE = re.compile(r"""['"]_?limit['"]|\blimit\s*:|\$\w*limit\w*|->\s*setLimit\s*\(""", re.IGNORECASE)
VAR_RE = re.compile(r'\$([A-Za-z_]\w*)')
FUNCTION_RE = re.compile(r'\bfunction\b')
MARKER_RE = re.compile(r'\bunbounded\s*:\s*(.*)', re.IGNORECASE)
COMMENT_LINE_RE = re.compile(r'^\s*(//|#(?!\[)|/\*|\*)')


def _git(args: list[str], cwd: Path) -> tuple[int, str]:
    try:
        out = subprocess.run(['git', '-c', 'safe.directory=*', *args], cwd=str(cwd),
                             capture_output=True, text=True, check=False)
    except OSError:
        return 127, ''
    return out.returncode, out.stdout


def changed_lines(base: str, repo: Path) -> dict[str, set[int]]:
    """{path: added or edited line numbers} of ``base...HEAD``, else of ``base`` vs the work tree."""
    _, diff = _git(['diff', '-U0', '--diff-filter=ACMR', f'{base}...HEAD'], repo)
    if not diff.strip():
        _, diff = _git(['diff', '-U0', '--diff-filter=ACMR', base], repo)
    result: dict[str, set[int]] = {}
    current = None
    hunk = re.compile(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@')
    for line in diff.splitlines():
        if line.startswith('+++ b/'):
            current = line[6:]
            result.setdefault(current, set())
        elif line.startswith('+++ '):
            current = None
        elif line.startswith('@@') and current is not None:
            m = hunk.match(line)
            if m:
                start = int(m.group(1))
                count = int(m.group(2)) if m.group(2) is not None else 1
                result[current].update(range(start, start + count))
    return result


def _close_paren(code: str, open_idx: int) -> int:
    """Index of the ')' closing the '(' at ``open_idx``; quote-aware. -1 if unclosed."""
    depth = 0
    quote = None
    i = open_idx
    while i < len(code):
        c = code[i]
        if quote:
            if c == '\\':
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in '\'"':
            quote = c
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1


def _first_arg(args: str) -> str:
    depth = 0
    for i, c in enumerate(args):
        if c in '([{':
            depth += 1
        elif c in ')]}':
            depth -= 1
        elif c == ',' and depth == 0:
            return args[:i].strip()
    return args.strip()


def classify(method: str, args: str, before: str) -> str:
    """'bounded', 'unlimited' or 'unbounded' for one call."""
    evidence = args
    statements = before.split(';')
    for var in set(VAR_RE.findall(args)):
        mention = re.compile(r'\$' + re.escape(var) + r'\b')
        evidence += '\n' + '\n'.join(st for st in statements if mention.search(st))
    if UNLIMITED_RE.search(evidence):
        return 'unlimited'
    first = _first_arg(args)
    if method == 'findAll' and first.lower() == 'null':
        return 'unlimited'
    if LIMIT_RE.search(evidence):
        return 'bounded'
    if method == 'findAll' and re.fullmatch(r'[1-9]\d*', first):
        return 'bounded'
    return 'unbounded'


def _marker(lines: list[str], start: int, end: int) -> str | None:
    """The text after ``unbounded:`` on the call's lines or the comment lines above it.

    ``start``/``end`` are 0-based line indexes. Returns None when there is no marker.
    """
    idx = list(range(start, end + 1))
    j = start - 1
    while j >= 0 and COMMENT_LINE_RE.match(lines[j]):
        idx.append(j)
        j -= 1
    for k in idx:
        m = MARKER_RE.search(lines[k])
        if m:
            return m.group(1).replace('*/', '').strip()
    return None


def scan_file(path: Path, rel: str) -> list[dict]:
    """Every object-search call in one PHP file, judged."""
    try:
        raw = path.read_text(encoding='utf-8', errors='replace')
    except OSError:
        return []
    code = php_mask(raw)
    lines = raw.splitlines()
    calls = []
    for m in CALL_RE.finditer(code):
        open_idx = m.end() - 1
        close = _close_paren(code, open_idx)
        if close < 0:
            continue
        args = code[open_idx + 1:close]
        start = code.count('\n', 0, m.start())
        end = code.count('\n', 0, close)
        fn = None
        for fm in FUNCTION_RE.finditer(code, 0, m.start()):
            fn = fm
        before = code[fn.start() if fn else 0:m.start()]
        verdict = classify(m.group(1), args, before)
        reason = _marker(lines, start, end) if verdict != 'bounded' else None
        calls.append({'file': rel, 'line': start + 1, 'end': end + 1, 'method': m.group(1),
                      'verdict': verdict, 'reason': reason})
    return calls


def php_files(repo: Path) -> list[Path]:
    lib = repo / 'lib'
    if not lib.is_dir():
        return []
    return sorted(p for p in lib.rglob('*.php') if p.is_file())


def finding(call: dict) -> str | None:
    if call['verdict'] == 'bounded':
        return None
    where = f"{call['file']}:{call['line']} ->{call['method']}()"
    if call['reason'] is None:
        if call['verdict'] == 'unlimited':
            return f'{where} asks for every row and carries no `// unbounded: <reason>` comment'
        return f'{where} passes no limit and carries no `// unbounded: <reason>` comment'
    if not call['reason']:
        return f'{where} has a bare `// unbounded:` with no reason after it'
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Gate 132: unbounded-object-search')
    parser.add_argument('repo', nargs='?', default='.')
    parser.add_argument('--base', default=os.environ.get('HYDRA_GATE_BASE_REF', ''))
    parser.add_argument('--all', action='store_true', help='judge every call, ignoring the diff')
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    files = php_files(repo)
    if not files:
        print(f'{GATE}: checked 0 call(s): there is no PHP under lib/, so there is no object query to bound.')
        return EXIT_NOT_APPLICABLE

    touched: dict[str, set[int]] | None = None
    scope = 'all'
    if not args.all:
        rc, _ = _git(['rev-parse', '--verify', '--quiet', f'{args.base}^{{commit}}'], repo)
        if not args.base or rc != 0:
            print(f'{GATE}: diff base "{args.base}" does not resolve, so no call can be scoped. '
                  f'Pass --base <ref> or --all.')
            return EXIT_NO_BASE
        touched = changed_lines(args.base, repo)
        scope = f'diff vs {args.base}'

    checked: list[dict] = []
    for path in files:
        rel = path.relative_to(repo).as_posix()
        if touched is not None and rel not in touched:
            continue
        for call in scan_file(path, rel):
            if touched is not None and not any(
                    n in touched[rel] for n in range(call['line'], call['end'] + 1)):
                continue
            checked.append(call)

    found = [f for f in (finding(c) for c in checked) if f]
    justified = [c for c in checked if c['verdict'] != 'bounded' and c['reason']]
    for f in found:
        print(f'  {f}')
    for c in justified:
        print(f"  unbounded on purpose: {c['file']}:{c['line']} ->{c['method']}(): {c['reason']}")
    n_files = len({c['file'] for c in checked})
    print(f'{GATE}: checked {len(checked)} call(s) in {n_files} file(s) [{scope}], '
          f'{len(found)} finding(s), {len(justified)} unbounded on purpose')
    if found:
        print(f'{GATE}: FAIL: {len(found)} finding(s)')
        return EXIT_FINDINGS
    if not checked:
        return EXIT_EMPTY_SCOPE
    return 0


if __name__ == '__main__':
    sys.exit(main())
