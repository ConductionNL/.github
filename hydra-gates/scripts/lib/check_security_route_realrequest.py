#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 148 security-route-has-realrequest-test: a state-changing route non-admins
can reach is exercised through the real router.

hydra ADR-139, Decision 6: a method reachable by non-admins that changes state
needs at least one test through the real router and middleware, which is
Newman against a running instance or an end-to-end test. A PHPUnit test that
instantiates the controller does not count: it skips routing, the auth
middleware, CSRF and the request parsing, which is where these routes break.
Decision 7 adds that every new route gets a Newman case that reaches its URL.

WHAT IS CHECKED
===============
1. Every route in ``appinfo/routes.php`` (``routes`` and ``ocs``) with verb
   POST, PUT, PATCH or DELETE whose controller method carries ``#[PublicPage]``
   or ``#[NoAdminRequired]`` (attribute or docblock tag) must be reached by a
   committed Postman request with the same method and a matching URL, or by an
   e2e spec (``*.spec.*`` / ``*.test.*`` outside tests/Unit) whose code holds a
   matching URL.
2. With ``--base <ref>``, every route that is in ``routes.php`` now and was not
   at the base (same verb and url) must have a Postman request with the same
   method and a matching URL.

A route URL matches when every literal segment is there and each ``{param}``
is filled by one segment (``{{id}}``, ``${id}``, ``:id`` or a value), anchored
on the app base (``/apps/<id>``) or the start of a string.

The helper prints a count and never a verdict word; the runner chooses the
verdict. Exit codes: 0 no finding, 1 findings, 2 error, 4 not applicable (no
routes.php, or no state-changing non-admin route and no new route).

Usage: check_security_route_realrequest.py [app-dir] [--base REF]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_contract_coverage import (  # noqa: E402
    _ROUTE_NAME_RE, _app_id, _entry_span, _method_is_public_endpoint, _top_level_only,
)
from check_newman_reach import _iter_collections  # noqa: E402
from controller_resolver import route_names_by_file  # noqa: E402
from source_scope import js_comment_mask, php_mask  # noqa: E402

TAG = "[gate-148] security-route-has-realrequest-test"

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_ERROR = 2
EXIT_NOT_APPLICABLE = 4

STATE_CHANGING = {"POST", "PUT", "PATCH", "DELETE"}
SPEC_SUFFIXES = (".spec.ts", ".spec.js", ".spec.mjs", ".spec.cjs", ".test.ts", ".test.js", ".test.mjs")
SKIP_DIRS = {"node_modules", "vendor", ".git", "dist", "build", "coverage", "playwright-report", "test-results"}

_URL_RE = re.compile(r"'url'\s*=>\s*'([^']+)'")
_VERB_RE = re.compile(r"'verb'\s*=>\s*'([A-Za-z]+)'")
_OCS_RE = re.compile(r"'ocs'\s*=>\s*\[")
_PUBLIC_METHOD_RE = re.compile(
    r"^\s*(?:final\s+|abstract\s+|static\s+)*public\s+(?:static\s+)?function\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*\(")
_PLACEHOLDER_RE = re.compile(r"\{[^{}/]*\}")
_SEGMENT = r"[^/\"'`\s?#]+"


def parse_routes(text: str) -> list[dict]:
    """Every named route entry: {name, url, verb, ocs}."""
    try:
        struct = php_mask(text, blank_strings=True)
    except Exception:  # pragma: no cover - wiring
        struct = text
    if len(struct) != len(text):  # pragma: no cover - wiring
        struct = text
    ocs_span = None
    m = _OCS_RE.search(text)
    if m:
        ocs_span = _entry_span(struct, m.end())
    out: list[dict] = []
    for nm in _ROUTE_NAME_RE.finditer(text):
        span = _entry_span(struct, nm.start())
        if span is None:
            continue
        top = _top_level_only(text, struct, span[0] + 1, span[1])
        url = _URL_RE.search(top)
        if url is None:
            continue
        verb = _VERB_RE.search(top)
        out.append({
            "name": nm.group(1),
            "url": url.group(1),
            "verb": (verb.group(1) if verb else "GET").upper(),
            "ocs": bool(ocs_span and ocs_span[0] < nm.start() < ocs_span[1]),
        })
    return out


def url_pattern(url: str, app_id: str):
    """A regex that finds this route's path in a request URL or a code string, or None."""
    segs = [s for s in url.split("?")[0].split("/") if s]
    if not segs or all(_PLACEHOLDER_RE.sub("", s) == "" for s in segs):
        return None

    def seg(s: str) -> str:
        out, last = [], 0
        for m in _PLACEHOLDER_RE.finditer(s):
            out.append(re.escape(s[last:m.start()]))
            out.append(_SEGMENT)
            last = m.end()
        out.append(re.escape(s[last:]))
        return "".join(out)

    left = r"(?:^|(?<=[}\"'`\s])"
    if app_id:
        left += r"|(?<=/apps/" + re.escape(app_id) + r")"
    left += r")"
    return re.compile(left + "/" + "/".join(seg(s) for s in segs) + r"(?=[\"'`\s?#]|$)")


def _request_url(url) -> str:
    if isinstance(url, str):
        return url
    if isinstance(url, dict):
        if isinstance(url.get("raw"), str):
            return url["raw"]
        path = url.get("path")
        if isinstance(path, list):
            return "/" + "/".join(str(p) for p in path)
        if isinstance(path, str):
            return path
    return ""


def newman_requests(app_dir: Path) -> list[tuple[str, str]]:
    """(METHOD, url) of every request in every committed Postman collection."""
    out: list[tuple[str, str]] = []

    def walk(node):
        if isinstance(node, dict):
            req = node.get("request")
            if isinstance(req, dict):
                out.append((str(req.get("method") or "GET").upper(), _request_url(req.get("url"))))
            elif isinstance(req, str):
                out.append(("GET", req))
            for key in ("item", "items"):
                if key in node:
                    walk(node[key])
        elif isinstance(node, list):
            for child in node:
                walk(child)

    for path in _iter_collections(app_dir):
        try:
            walk(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, RecursionError):
            continue
    return out


_STRING_LITERAL = re.compile(r"'[^'\n]*'|\"[^\"\n]*\"|`[^`]*`")


_CONST = re.compile(r"\b(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(['\"`])([^'\"`\n]*)\2")


def inline_constants(code: str) -> str:
    """Substitute `${NAME}` by the value of a plain `const NAME = '…'` in the same file.

    Specs build URLs from a base constant (`${API_BASE}/preferences/${key}`), and
    the route path only appears once the constant is in place.
    """
    consts = {m.group(1): m.group(3) for m in _CONST.finditer(code) if "${" not in m.group(3)}
    if not consts:
        return code
    return re.sub(r"\$\{\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\}",
                  lambda m: consts.get(m.group(1), m.group(0)), code)


def e2e_strings(app_dir: Path) -> list[str]:
    """Every string literal, quotes kept, in the code of the e2e specs outside unit-test dirs.

    Comments are blanked first, so a URL in a TODO is not a request.
    """
    found: set[str] = set()
    for root, dirs, files in os.walk(app_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        rel_root = Path(root).relative_to(app_dir).as_posix()
        if rel_root.split("/")[0] in ("lib", "appinfo", "vendor") or "/Unit" in "/" + rel_root or "/unit" in "/" + rel_root:
            continue
        for name in sorted(files):
            if not name.endswith(SPEC_SUFFIXES):
                continue
            try:
                code = js_comment_mask((Path(root) / name).read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
            code = inline_constants(code)
            found.update(m.group(0) for m in _STRING_LITERAL.finditer(code) if "/" in m.group(0))
    return sorted(found)


def longest_literal(url: str) -> str:
    """The longest placeholder-free piece of a route url, used to pre-filter candidates."""
    pieces = [p for s in url.split("/") for p in _PLACEHOLDER_RE.split(s) if p]
    return max(pieces, key=len) if pieces else ""


def conventional_controller(ctrl: str) -> str:
    """lib/Controller/<Name>Controller.php for a route controller name, as Nextcloud spells it."""
    parts = ctrl.replace("\\", "/").split("/")
    last = "".join(p[:1].upper() + p[1:] for p in parts[-1].split("_"))
    return "/".join(["lib", "Controller", *parts[:-1], last + "Controller.php"])


def method_is_non_admin(app_dir: Path, rel: str, method: str) -> bool | None:
    """True/False for the method's own auth posture, None when the method is not in the file."""
    try:
        lines = (app_dir / rel).read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for idx, line in enumerate(lines):
        m = _PUBLIC_METHOD_RE.match(line)
        if m and m.group("name") == method:
            return _method_is_public_endpoint(lines, idx)
    return None


def base_routes(app_dir: Path, base: str) -> list[dict] | None:
    try:
        proc = subprocess.run(["git", "-c", "safe.directory=*", "show", f"{base}:./appinfo/routes.php"],
                              cwd=str(app_dir), capture_output=True, text=True, check=False)
    except OSError:
        return None
    if proc.returncode != 0:
        probe = subprocess.run(["git", "-c", "safe.directory=*", "rev-parse", "--verify", "-q", f"{base}^{{tree}}"],
                               cwd=str(app_dir), capture_output=True, text=True, check=False)
        return [] if probe.returncode == 0 else None
    return parse_routes(proc.stdout)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("app_dir", nargs="?", default=".")
    ap.add_argument("--base", default="")
    args = ap.parse_args(argv[1:])
    app_dir = Path(args.app_dir).resolve()
    routes_php = app_dir / "appinfo" / "routes.php"
    if not routes_php.is_file():
        print(f"{TAG}: no appinfo/routes.php, so this app registers no route a request could reach.")
        return EXIT_NOT_APPLICABLE
    routes = parse_routes(routes_php.read_text(encoding="utf-8", errors="replace"))
    app_id = _app_id(app_dir)
    by_file = route_names_by_file(str(app_dir), {r["name"].split("#", 1)[0] for r in routes})
    controller_file = {name: path for path, names in by_file.items() for name in names}
    for route in routes:
        ctrl = route["name"].split("#", 1)[0]
        if ctrl not in controller_file:
            conventional = conventional_controller(ctrl)
            if (app_dir / conventional).is_file():
                controller_file[ctrl] = conventional

    newman = newman_requests(app_dir)
    e2e = e2e_strings(app_dir)

    def newman_reaches(route: dict) -> bool:
        pat = url_pattern(route["url"], app_id)
        key = longest_literal(route["url"])
        return bool(pat) and any(m == route["verb"] and key in u and pat.search(u) for m, u in newman)

    def e2e_reaches(route: dict) -> bool:
        pat = url_pattern(route["url"], app_id)
        key = longest_literal(route["url"])
        return bool(pat) and any(key in lit and pat.search(lit) for lit in e2e)

    findings: list[str] = []
    checked = 0
    unresolved = 0
    for route in routes:
        if route["verb"] not in STATE_CHANGING:
            continue
        ctrl, method = route["name"].split("#", 1)
        rel = controller_file.get(ctrl)
        posture = method_is_non_admin(app_dir, rel, method) if rel else None
        if posture is None:
            unresolved += 1
            continue
        if not posture:
            continue
        checked += 1
        if not (newman_reaches(route) or e2e_reaches(route)):
            findings.append(f"  appinfo/routes.php: {route['verb']} {route['url']} ({route['name']}, non-admin) "
                            f"has no test through the router: no Postman request and no e2e spec reaches it.")

    new_checked = 0
    if args.base:
        before = base_routes(app_dir, args.base)
        if before is None:
            print(f"{TAG}: the base {args.base} could not be read, so the new-route check did not run.")
            return EXIT_ERROR
        old = {(r["verb"], r["url"]) for r in before}
        for route in routes:
            if (route["verb"], route["url"]) in old:
                continue
            new_checked += 1
            if not newman_reaches(route):
                findings.append(f"  appinfo/routes.php: new route {route['verb']} {route['url']} ({route['name']}) "
                                f"has no Postman request that reaches it.")

    if checked == 0 and new_checked == 0:
        extra = f" ({unresolved} state-changing route(s) point at a method this repo does not declare)" if unresolved else ""
        print(f"{TAG}: no state-changing route that non-admins can reach and no new route{extra}, so nothing needs a real-request test.")
        return EXIT_NOT_APPLICABLE
    for line in findings:
        print(line)
    base_part = f" and {new_checked} new route(s) since {args.base}" if args.base else ""
    print(f"{TAG}: checked {checked} state-changing non-admin route(s){base_part}; {len(findings)} finding(s).")
    return EXIT_FAIL if findings else EXIT_PASS


if __name__ == "__main__":
    sys.exit(main(sys.argv))
