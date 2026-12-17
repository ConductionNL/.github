#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""List the routes an app declares with routing attributes on its controllers.

Usage::

    python3 attribute_routes.py <app-root>

``appinfo/routes.php`` is not the only route table. Since Nextcloud 29 a
controller method can carry ``#[FrontpageRoute(verb: 'GET', url: '/x')]``
(served under ``/index.php/apps/<app>``), ``#[ApiRoute(...)]`` (served under
``/ocs/v2.php/apps/<app>``) or the generic ``#[Route(Route::TYPE_..., ...)]``,
and the router registers those next to routes.php. A gate that greps only
routes.php sees ZERO routes for a method routed this way: it neither judges
its auth posture nor counts it as reachable, and prints PASS. That is a dead
gate, which is why every route-reading gate reads this table too.

Discovery follows ``OC\\Route\\Router::getAttributeRoutes()`` (stable32)
exactly, because a route Nextcloud does not register must not be counted:

* only files DIRECTLY in ``lib/Controller/`` (a non-recursive
  DirectoryIterator) whose name ends in ``Controller.php``; a controller in a
  component directory (``lib/<Component>/Controller/``) or a subdirectory is
  never scanned, so its attributes register nothing and are reported on
  stderr as ``# unregistered <file>:<line> <method>``;
* the route name is the class short name minus ``Controller``, ``#``, the
  method name (``ObjectsController::index`` -> ``Objects#index``). The
  ``--lcfirst`` flag prints the controller part lower-first, the spelling
  routes.php uses (``objects#index``), so a fixed-string lookup written for
  routes.php matches both.

Output: one ``<name>\\t<type>\\t<verb>\\t<url>\\t<file>:<line>`` per attribute
(type ``routes`` for FrontpageRoute, ``ocs`` for ApiRoute), then
``# attribute routes <n> in <m> controller file(s)``. A run without that last
line did not finish. ``--pairs`` prints only the unique names.

Comments are blanked before matching: an attribute quoted in a docblock or a
``//`` line is documentation, not a route.
"""
from __future__ import annotations

import os
import re
import sys

ATTR_NAMES = {
    "FrontpageRoute": "routes",
    "ApiRoute": "ocs",
    "Route": None,  # type comes from the first argument
}

# `#[` ... `]` groups may hold several attributes and nest brackets (arrays).
FUNC_RE = re.compile(
    r"\bfunction\s+&?\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(",
)


def blank_comments(src: str) -> str:
    """Replace PHP comments with spaces, keeping offsets and newlines.

    Strings are respected so a `//` inside a URL literal survives. `#[` starts
    an attribute, not a `#` comment.
    """
    out = list(src)
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c in ("'", '"'):
            q = c
            i += 1
            while i < n and src[i] != q:
                i += 2 if src[i] == "\\" else 1
            i += 1
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            for k in range(i, j):
                if out[k] != "\n":
                    out[k] = " "
            i = j
            continue
        if src.startswith("//", i) or (c == "#" and not src.startswith("#[", i)):
            j = src.find("\n", i)
            j = n if j < 0 else j
            for k in range(i, j):
                out[k] = " "
            i = j
            continue
        i += 1
    return "".join(out)


def _matching(src: str, start: int, open_c: str, close_c: str) -> int:
    """Index just past the bracket closing the one at `start`."""
    depth = 0
    i, n = start, len(src)
    while i < n:
        c = src[i]
        if c in ("'", '"'):
            q = c
            i += 1
            while i < n and src[i] != q:
                i += 2 if src[i] == "\\" else 1
        elif c == open_c:
            depth += 1
        elif c == close_c:
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


def _split_top(args: str) -> list[str]:
    """Split an argument list on top-level commas."""
    parts, depth, cur, i = [], 0, [], 0
    while i < len(args):
        c = args[i]
        if c in ("'", '"'):
            q = c
            j = i + 1
            while j < len(args) and args[j] != q:
                j += 2 if args[j] == "\\" else 1
            cur.append(args[i:j + 1])
            i = j + 1
            continue
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        if c == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    if "".join(cur).strip():
        parts.append("".join(cur).strip())
    return parts


def _literal(expr: str) -> str | None:
    m = re.fullmatch(r"\s*(['\"])(.*)\1\s*", expr, re.S)
    return m.group(2) if m else None


def parse_attribute(name: str, args: str) -> tuple[str, str, str] | None:
    """(type, verb, url) of one routing attribute, None when unreadable."""
    positional, named = [], {}
    for part in _split_top(args):
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:(?!:)\s*(.*)$", part, re.S)
        if m:
            named[m.group(1)] = m.group(2)
        else:
            positional.append(part)
    kind = ATTR_NAMES[name]
    if kind is None:  # Route(type, verb, url, ...)
        t = named.get("type", positional.pop(0) if positional else "")
        if "TYPE_API" in t or _literal(t) == "ocs":
            kind = "ocs"
        elif "TYPE_FRONTPAGE" in t or _literal(t) == "routes":
            kind = "routes"
        else:
            return None
    verb = named.get("verb", positional[0] if len(positional) > 0 else None)
    url = named.get("url", positional[1] if len(positional) > 1 else None)
    verb = _literal(verb) if verb is not None else None
    url = _literal(url) if url is not None else None
    if not verb or url is None:
        return None
    return kind, verb.upper(), url


def routes_in_source(src: str):
    """Yield (method, line, type, verb, url) for every routing attribute."""
    code = blank_comments(src)
    i = 0
    pending = []  # attributes seen since the last function
    while True:
        a = code.find("#[", i)
        f = FUNC_RE.search(code, i)
        if a < 0 and not f:
            return
        if a >= 0 and (not f or a < f.start()):
            end = _matching(code, a + 1, "[", "]")
            body = code[a + 2:end - 1]
            for attr in _split_top(body):
                m = re.match(r"^\\?(?:[A-Za-z0-9_]+\\)*([A-Za-z0-9_]+)\s*(?:\((.*)\))?\s*$", attr, re.S)
                if m and m.group(1) in ATTR_NAMES:
                    pending.append((m.group(1), m.group(2) or "", code.count("\n", 0, a) + 1))
            i = end
            continue
        for name, args, line in pending:
            parsed = parse_attribute(name, args)
            if parsed:
                yield (f.group(1), line) + parsed
        pending = []
        i = f.end()


def collect(root: str, lcfirst: bool = False) -> tuple[list[tuple[str, str, str, str, str]], int]:
    """([(name, type, verb, url, file:line)], controller files read) for an app.

    The library entry point for checkers that read routes.php themselves:
    ``collect(app_root, lcfirst=True)`` gives names in routes.php spelling.
    """
    ctrl_dir = os.path.join(root, "lib", "Controller")
    rows, files = [], 0
    if os.path.isdir(ctrl_dir):
        for fname in sorted(os.listdir(ctrl_dir)):
            path = os.path.join(ctrl_dir, fname)
            if not fname.endswith("Controller.php") or not os.path.isfile(path):
                continue
            files += 1
            short = fname[: -len(".php")][: -len("Controller")]
            if lcfirst and short:
                short = short[0].lower() + short[1:]
            with open(path, encoding="utf-8", errors="replace") as fh:
                for method, line, kind, verb, url in routes_in_source(fh.read()):
                    rel = os.path.relpath(path, root)
                    rows.append((f"{short}#{method}", kind, verb, url, f"{rel}:{line}"))
    return rows, files


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    flags = {a for a in argv[1:] if a.startswith("--")}
    root = args[0] if args else "."
    ctrl_dir = os.path.join(root, "lib", "Controller")
    rows, files = collect(root, lcfirst="--lcfirst" in flags)
    # Attributes Nextcloud never reads: report, never count.
    lib = os.path.join(root, "lib")
    for dirpath, _dirs, fnames in os.walk(lib):
        if os.path.abspath(dirpath) == os.path.abspath(ctrl_dir):
            continue
        for fname in fnames:
            if not fname.endswith(".php"):
                continue
            path = os.path.join(dirpath, fname)
            with open(path, encoding="utf-8", errors="replace") as fh:
                src = fh.read()
            if "Route" not in src:
                continue
            for method, line, _k, _v, _u in routes_in_source(src):
                print(f"# unregistered {os.path.relpath(path, root)}:{line} {method}", file=sys.stderr)
    if "--pairs" in flags:
        for name in sorted({r[0] for r in rows}):
            print(name)
    else:
        for r in rows:
            print("\t".join(r))
    print(f"# attribute routes {len(rows)} in {files} controller file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
