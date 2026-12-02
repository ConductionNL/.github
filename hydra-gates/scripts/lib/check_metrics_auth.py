#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""gate-133 metrics-auth: an exposed /api/metrics method asks MetricsAccessGuard first.

ADR-129 decision 3. `/api/metrics` is admin-only by default. An admin may let
one scraper in with the app's scraper token or an allowed address range, and
that decision lives in OpenRegister's `MetricsAccessGuard`. So the route may
carry `#[PublicPage]` (a scraper has no Nextcloud session), but only when the
guard decides before anything else happens.

A method routed under `/api/metrics` FAILS when it is exposed:

    #[PublicPage]  or  @PublicPage
    #[NoAdminRequired]  or  @NoAdminRequired

and its first act is not a call on `MetricsAccessGuard`. The first act is the
first call in the method body (a method call, a static call, a function call
or a `new`); plain assignments of literals and constants before it, and a
null check on the guard, are not acts. The call counts as the guard's when
its statement names `MetricsAccessGuard` or a property or variable the class
types as `MetricsAccessGuard`.

A method with neither marker is admin-only by Nextcloud's default, which is
the ADR's default posture, so it is inspected and passes.

A route whose controller is not in this repository (an app aliasing
OpenRegister's AppHost `GenericMetricsController`) is reported as NOT JUDGED:
its posture lives in openregister, where this gate judges it.

Not diff-scoped: whether metrics are reachable without the guard is a
property of the tree, like gate-82.

Exit codes:

    0   every exposed metrics method asks the guard first (>= 1 inspected)
    1   findings, one ``FAIL`` line each
    4   no appinfo/routes.php, or no route under /api/metrics
    5   metrics routes exist but none of their methods is in this repository

Every run ends with a ``checked N metrics route(s)`` line. A run that stops
before it crashed and inspected nothing.
"""

from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from controller_resolver import Resolver, app_namespace  # noqa: E402

_ENTRY_KEY = re.compile(r"""['"]name['"]\s*=>\s*['"]([^'"]+)['"]""")
_URL = re.compile(r"""['"]url['"]\s*=>\s*['"]([^'"]*)['"]""")
_METRICS_URL = re.compile(r'^/api/metrics(?:/|$)')

_FUNC_TMPL = r'^\s*(?:final\s+|static\s+)*public\s+(?:static\s+)?function\s+%s\s*\('

# A marker is an attribute or a tag on its own docblock line, never prose.
_EXPOSURE = (
    ('#[PublicPage]', re.compile(r'^\s*#\[.*\bPublicPage\b')),
    ('@PublicPage', re.compile(r'^\s*\*\s*@PublicPage\b')),
    ('#[NoAdminRequired]', re.compile(r'^\s*#\[.*\bNoAdminRequired\b')),
    ('@NoAdminRequired', re.compile(r'^\s*\*\s*@NoAdminRequired\b')),
)
_ATTACHED = re.compile(r'^\s*(?:/\*|\*|\*/|#\[|//|\])')

_GUARD_TYPED = re.compile(r'\??\\?(?:[A-Za-z0-9_]+\\)*MetricsAccessGuard\s+\$([A-Za-z0-9_]+)')
_GUARD_CLASS = 'MetricsAccessGuard'

# Language constructs that look like `name(` but do nothing on their own.
_CONSTRUCTS = {
    'if', 'elseif', 'while', 'for', 'foreach', 'switch', 'match', 'isset',
    'empty', 'array', 'list', 'return', 'fn', 'function', 'catch', 'and',
    'or', 'not', 'unset', 'declare', 'use', 'static', 'self', 'parent',
}
_CALL = re.compile(
    r'(?P<new>\bnew\s+\\?[A-Za-z_][A-Za-z0-9_\\]*)'
    r'|(?P<member>(?:->|\?->|::)\s*[A-Za-z_][A-Za-z0-9_]*\s*\()'
    r'|(?P<func>(?<![A-Za-z0-9_$>:\\])\\?[A-Za-z_][A-Za-z0-9_\\]*\s*\()'
)


def _read(path: str) -> str:
    try:
        with open(path, encoding='utf-8', errors='replace') as fh:
            return fh.read()
    except OSError:
        return ''


def metrics_routes(routes_src: str) -> list:
    """[(controller, method, url)] for every route whose url is under /api/metrics."""
    out = []
    keys = list(_ENTRY_KEY.finditer(routes_src))
    for i, m in enumerate(keys):
        end = keys[i + 1].start() if i + 1 < len(keys) else len(routes_src)
        # A route entry is one array; its url sits before the next entry's name.
        start = routes_src.rfind('[', 0, m.start())
        chunk = routes_src[start if start >= 0 else m.start():end]
        url = _URL.search(chunk)
        name = m.group(1)
        if not url or '#' not in name or not _METRICS_URL.match(url.group(1)):
            continue
        ctrl, method = name.replace('\\\\', '\\').split('#', 1)
        out.append((ctrl, method, url.group(1)))
    return out


def _attached_block(lines: list, idx: int) -> list:
    """The docblock and attribute lines directly above ``lines[idx]``."""
    out = []
    i = idx - 1
    while i >= 0:
        line = lines[i]
        if line.strip() == '':
            if i > 0 and _ATTACHED.match(lines[i - 1]):
                i -= 1
                continue
            break
        if not _ATTACHED.match(line):
            break
        out.append(line)
        i -= 1
    out.reverse()
    return out


def _strip_comments(src: str) -> str:
    """Blank out comments and string contents, keeping offsets and newlines."""
    out = []
    i, n = 0, len(src)
    while i < n:
        two = src[i:i + 2]
        c = src[i]
        if two == '/*':
            j = src.find('*/', i + 2)
            j = n if j < 0 else j + 2
            out.append(re.sub(r'[^\n]', ' ', src[i:j]))
            i = j
        elif two == '//' or c == '#' and src[i:i + 2] != '#[':
            j = src.find('\n', i)
            j = n if j < 0 else j
            out.append(' ' * (j - i))
            i = j
        elif c in ('"', "'"):
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == '\\' else 1
            j = min(j + 1, n)
            out.append(c + re.sub(r'[^\n]', ' ', src[i + 1:j - 1]) + (c if j - 1 > i else ''))
            i = j
        else:
            out.append(c)
            i += 1
    return ''.join(out)


def method_body(src: str, method: str):
    """(line number, attached block, body text) of ``public function method``, or None."""
    lines = src.split('\n')
    rx = re.compile(_FUNC_TMPL % re.escape(method))
    for idx, line in enumerate(lines):
        if not rx.match(line):
            continue
        block = _attached_block(lines, idx)
        code = _strip_comments(src)
        offset = sum(len(x) + 1 for x in lines[:idx])
        open_at = code.find('{', offset)
        if open_at < 0:
            return idx + 1, block, ''
        depth, j = 0, open_at
        while j < len(code):
            if code[j] == '{':
                depth += 1
            elif code[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        return idx + 1, block, code[open_at + 1:j]
    return None


def exposure(block: list) -> list:
    return [label for label, rx in _EXPOSURE if any(rx.match(b) for b in block)]


def guard_names(src: str) -> set:
    """Property and variable names the class types as MetricsAccessGuard."""
    return set(_GUARD_TYPED.findall(_strip_comments(src)))


def first_act(body: str):
    """(call text, statement text) of the first call in ``body``, or None."""
    for m in _CALL.finditer(body):
        if m.group('func'):
            word = m.group('func').rstrip('( \t\n').lstrip('\\')
            if word.lower() in _CONSTRUCTS:
                continue
        start = max(body.rfind(';', 0, m.start()), body.rfind('{', 0, m.start()),
                    body.rfind('}', 0, m.start())) + 1
        end = body.find(';', m.end())
        stmt = body[start:end if end >= 0 else len(body)]
        return m.group(0).strip(), ' '.join(stmt.split())
    return None


def guard_first(body: str, names: set):
    """(ok, what the first act was)."""
    act = first_act(body)
    if act is None:
        return False, 'nothing: the body makes no call at all'
    call, stmt = act
    if _GUARD_CLASS in stmt:
        return True, stmt
    for name in names:
        if re.search(r'(?:\$this->|\$)%s\b' % re.escape(name), stmt):
            return True, stmt
    return False, '`%s` in `%s`' % (call, stmt[:120])


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', default='.')
    args = parser.parse_args(argv[1:])
    root = args.root

    routes_path = os.path.join(root, 'appinfo', 'routes.php')
    if not os.path.isfile(routes_path):
        print('no appinfo/routes.php, so there is no routed metrics endpoint to judge.')
        print('checked 0 metrics route(s)')
        return 4
    routes = metrics_routes(_read(routes_path))
    if not routes:
        print('appinfo/routes.php routes nothing under /api/metrics.')
        print('checked 0 metrics route(s)')
        return 4

    resolver = Resolver(root, app_namespace(root))
    findings, notes = [], []
    inspected = 0
    for ctrl, method, url in routes:
        route = '%s#%s' % (ctrl, method)
        rel = resolver.resolve(ctrl)
        if not rel:
            notes.append('NOTE %s (%s): its controller is not in this repository (an '
                         'AppHost generic served by openregister, where this gate judges '
                         'it). NOT JUDGED.' % (route, url))
            continue
        src = _read(os.path.join(root, rel))
        found = method_body(src, method)
        if found is None:
            notes.append('NOTE %s (%s): %s has no public function %s(); NOT JUDGED '
                         '(gate-14 owns that).' % (route, url, rel, method))
            continue
        inspected += 1
        line, block, body = found
        markers = exposure(block)
        if not markers:
            notes.append('OK   %s:%d %s is admin-only (no exposure marker).' % (rel, line, route))
            continue
        ok, what = guard_first(body, guard_names(src))
        if ok:
            notes.append('OK   %s:%d %s is %s and asks MetricsAccessGuard first.'
                         % (rel, line, route, ', '.join(markers)))
            continue
        findings.append(
            'FAIL %s:%d method=%s route=%s url=%s is %s, and its first act is %s, '
            'not MetricsAccessGuard. Make the guard decide before anything else, or '
            'drop the marker so the route stays admin-only (ADR-129 decision 3).'
            % (rel, line, method, route, url, ', '.join(markers), what))

    for line in notes + findings:
        print(line)
    print('%d metrics route(s), %d inspected, %d finding(s), %d not judged'
          % (len(routes), inspected, len(findings), len(routes) - inspected))
    print('checked %d metrics route(s)' % inspected)
    if findings:
        return 1
    return 0 if inspected else 5


if __name__ == '__main__':
    sys.exit(main(sys.argv))
