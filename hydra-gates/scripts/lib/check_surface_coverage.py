#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 150 surface-coverage: every UI surface is reached by an e2e spec, as a ratchet.

hydra ADR-139, Decision 8: the e2e coverage unit is the UI surface, and the
stock of uncovered surfaces closes through a ratchet against the base ref:
coverage may not fall, and a new surface arrives covered. Gate-19 covers
changed spec scenarios; this gate covers what a user can open.

THE DENOMINATOR
===============
    page      every page with a route in the effective manifest, built by
              build_effective_manifest.js (base manifest + manifest.d
              fragments + menu-layout + page templates), fragments included
    settings  every admin or personal settings section the app registers in
              appinfo/info.xml, by the id its class returns
    widget    every dashboard widget class under lib/, by its getId()
    public    every GET route whose method is #[PublicPage] and returns a
              TemplateResponse or PublicTemplateResponse

THE NUMERATOR
=============
A surface is reached when a string literal in the code of an e2e spec (comments
blanked, `${CONST}` filled from a plain `const` in the same file) holds its
address:

    page      the route, `:param` filled by one segment, after `/apps/<id>`,
              a `#`, a quote or a `}`; the root route as `/apps/<id>` itself
    settings  `/settings/admin/<id>` or `/settings/user/<id>`
    widget    the widget id as a whole literal or word
    public    the route url, `{param}` filled by one segment

A nav click that reaches a page without its URL appearing in the spec is not
seen; that page counts as unreached until a spec names where it lands.

THE RATCHET
===========
With ``--base <ref>`` the same census runs over the base tree (``git archive``)
and each of these is a finding:

    lost      a surface reached at the base, still present, and unreached now
    new       a surface absent at the base and unreached now

Without a base there is nothing to ratchet against: the stock is printed and
the gate is not applicable (exit 4), as every delta gate is on a run without a
base (ADR-139, Decision 1).

The helper prints a count and never a verdict word; the runner chooses the
verdict. Exit codes: 0 no finding, 1 findings, 2 error, 4 not applicable.

Usage: check_surface_coverage.py [app-dir] [--base REF]
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_contract_coverage import _decl_preamble, parse_route_urls  # noqa: E402
from controller_resolver import route_names_by_file  # noqa: E402
from source_scope import js_comment_mask  # noqa: E402

TAG = "[gate-150] surface-coverage"
HERE = Path(__file__).resolve().parent

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_ERROR = 2
EXIT_NOT_APPLICABLE = 4

KINDS = ("page", "settings", "widget", "public")
SPEC_SUFFIXES = (".spec.ts", ".spec.js", ".spec.mjs", ".spec.cjs", ".test.ts", ".test.js", ".test.mjs")
SKIP_DIRS = {"node_modules", "vendor", ".git", "dist", "build", "coverage", "playwright-report", "test-results"}

_APP_ID = re.compile(r"<id>\s*([A-Za-z0-9_-]+)\s*</id>")
_SETTINGS_BLOCK = re.compile(r"<settings>(.*?)</settings>", re.S)
_SETTING_CLASS = re.compile(r"<(admin|personal)(-section)?>\s*([A-Za-z0-9_\\]+)\s*</\1(?:-section)?>")
_RETURN_LITERAL = r"function\s+{name}\s*\([^)]*\)[^{{]*\{{\s*return\s+['\"]([^'\"]+)['\"]"
_WIDGET_IMPL = re.compile(r"\bimplements\b[^{]*\bI(?:API|Reloadable|Conditional|Button|Option|IconUrl)?Widget\b")
_PUBLIC_METHOD = re.compile(
    r"^\s*(?:final\s+|abstract\s+|static\s+)*public\s+(?:static\s+)?function\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)\s*\(")
_TEMPLATE_RETURN = re.compile(r"\b(?:Public)?TemplateResponse\b")
_PUBLIC_ATTR = re.compile(r"#\[PublicPage\b|@PublicPage\b")
_STRING_LITERAL = re.compile(r"'[^'\n]*'|\"[^\"\n]*\"|`[^`]*`")
_CONST = re.compile(r"\b(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(['\"`])([^'\"`\n]*)\2")
_PARAM = re.compile(r"^:[A-Za-z_][A-Za-z0-9_]*\??$|^\{[^{}/]*\}$")
_SEG = r"[^/\"'`\s?#]+"


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


# ---------------------------------------------------------------------------
# The denominator
# ---------------------------------------------------------------------------


def manifest_pages(app_dir: Path) -> tuple[list[tuple[str, str]], str | None]:
    """[(page id, route)] from the effective manifest, and an error or None."""
    if not (app_dir / "src" / "manifest.json").is_file():
        return [], None
    fd, out = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    try:
        proc = subprocess.run(["node", str(HERE / "build_effective_manifest.js"), "--app-dir", str(app_dir), "--out", out],
                              capture_output=True, text=True, timeout=120)
        if proc.returncode != 0:
            tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-1:] or ["<no output>"]
            return [], f"build_effective_manifest.js exited {proc.returncode} ({tail[0]})"
        manifest = json.loads(_read(Path(out)) or "{}")
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return [], f"build_effective_manifest.js could not be run ({exc})"
    finally:
        os.unlink(out)
    pages = []
    for page in manifest.get("pages") or []:
        if isinstance(page, dict) and isinstance(page.get("route"), str) and page.get("id"):
            pages.append((str(page["id"]), page["route"]))
    return pages, None


def _class_file(app_dir: Path, fqcn: str) -> Path | None:
    parts = fqcn.strip("\\").split("\\")
    if len(parts) < 3 or parts[0] != "OCA":
        return None
    path = app_dir / "lib" / Path(*parts[2:-1]) / f"{parts[-1]}.php"
    return path if path.is_file() else None


def _returned(text: str, method: str) -> str | None:
    m = re.search(_RETURN_LITERAL.format(name=method), text, re.S)
    return m.group(1) if m else None


def settings_sections(app_dir: Path) -> list[tuple[str, str]]:
    """[(scope, section id)] for every settings section the app registers or targets."""
    info = _read(app_dir / "appinfo" / "info.xml")
    found: set[tuple[str, str]] = set()
    for block in _SETTINGS_BLOCK.findall(info):
        for scope, section, fqcn in _SETTING_CLASS.findall(block):
            path = _class_file(app_dir, fqcn)
            if path is None:
                continue
            ident = _returned(_read(path), "getID" if section else "getSection")
            if ident:
                found.add(("admin" if scope == "admin" else "user", ident))
    return sorted(found)


def dashboard_widgets(app_dir: Path) -> list[str]:
    out: set[str] = set()
    lib = app_dir / "lib"
    if not lib.is_dir():
        return []
    for path in lib.rglob("*.php"):
        text = _read(path)
        if "getId" not in text:
            continue
        if not (_WIDGET_IMPL.search(text) or "Dashboard" in path.parts):
            continue
        ident = _returned(text, "getId")
        if ident and re.search(r"\bclass\s", text) and not re.search(r"\babstract\s+class\b", text):
            out.add(ident)
    return sorted(out)


def public_pages(app_dir: Path) -> list[tuple[str, str]]:
    """[(route name, url)] for every #[PublicPage] method that renders a template."""
    routes_php = app_dir / "appinfo" / "routes.php"
    if not routes_php.is_file():
        return []
    routes = parse_route_urls(routes_php)
    by_file = route_names_by_file(str(app_dir), {name.split("#", 1)[0] for name in routes})
    out: list[tuple[str, str]] = []
    for rel, names in by_file.items():
        lines = _read(app_dir / rel).splitlines()
        for idx, line in enumerate(lines):
            m = _PUBLIC_METHOD.match(line)
            if not m:
                continue
            refs = [f"{n}#{m.group('name')}" for n in names if f"{n}#{m.group('name')}" in routes]
            if not refs or not _PUBLIC_ATTR.search("\n".join(_decl_preamble(lines, idx) + [line])):
                continue
            if not _TEMPLATE_RETURN.search(" ".join(lines[idx:idx + 3])):
                continue
            for ref in refs:
                for url in routes[ref][:1]:
                    out.append((ref, url))
    return sorted(set(out))


# ---------------------------------------------------------------------------
# The numerator
# ---------------------------------------------------------------------------


def inline_constants(code: str) -> str:
    consts = {m.group(1): m.group(3) for m in _CONST.finditer(code) if "${" not in m.group(3)}
    if not consts:
        return code
    return re.sub(r"\$\{\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\}", lambda m: consts.get(m.group(1), m.group(0)), code)


def e2e_strings(app_dir: Path) -> list[str]:
    """Every string literal, quotes kept, in the code of the e2e specs outside unit-test dirs."""
    found: set[str] = set()
    for root, dirs, files in os.walk(app_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        rel_root = Path(root).relative_to(app_dir).as_posix()
        top = rel_root.split("/")[0]
        if top in ("lib", "appinfo", "vendor", "src") or "/Unit" in "/" + rel_root or "/unit" in "/" + rel_root:
            continue
        for name in sorted(files):
            if name.endswith(SPEC_SUFFIXES):
                code = inline_constants(js_comment_mask(_read(Path(root) / name)))
                found.update(m.group(0) for m in _STRING_LITERAL.finditer(code))
    return sorted(found)


def _path_regex(path: str, app_id: str, hash_ok: bool) -> re.Pattern | None:
    segs = [s for s in path.split("?")[0].split("/") if s]
    base = r"/apps/" + re.escape(app_id) if app_id else None
    end = r"(?=[\"'`\s?#]|$)"
    if not segs:
        if not base:
            return None
        return re.compile(r"(?:/index\.php)?" + base + r"/?(?:#/?)?" + end)
    body = "/" + "/".join(_SEG if _PARAM.match(s) else re.escape(s) for s in segs)
    left = r"(?:(?<=[}\"'`\s])"
    if hash_ok:
        left += r"|(?<=#)"
    if base:
        left += r"|(?<=" + base + r")"
    left += r")"
    return re.compile(left + body + end)


def reached(kind: str, key: str, app_id: str, literals: list[str]) -> bool:
    if kind == "page":
        rx = _path_regex(key, app_id, hash_ok=True)
    elif kind == "public":
        rx = _path_regex(key, app_id, hash_ok=False)
    elif kind == "settings":
        rx = re.compile(r"/settings/" + re.escape(key) + r"(?=[\"'`\s?#/]|$)")
    else:
        rx = re.compile(r"(?<![\w-])" + re.escape(key) + r"(?![\w-])")
    if rx is None:
        return False
    return any(rx.search(lit) for lit in literals)


def census(app_dir: Path) -> tuple[dict[str, tuple[str, str]], set[str], str | None]:
    """({surface id: (kind, address)}, {reached surface ids}, error)."""
    app_id = (_APP_ID.search(_read(app_dir / "appinfo" / "info.xml")) or [None, ""])[1]
    pages, error = manifest_pages(app_dir)
    surfaces: dict[str, tuple[str, str]] = {}
    for pid, route in pages:
        surfaces[f"page:{pid}"] = ("page", route)
    for scope, sid in settings_sections(app_dir):
        surfaces[f"settings:{scope}/{sid}"] = ("settings", f"{scope}/{sid}")
    for wid in dashboard_widgets(app_dir):
        surfaces[f"widget:{wid}"] = ("widget", wid)
    for ref, url in public_pages(app_dir):
        surfaces[f"public:{ref}"] = ("public", url)
    literals = e2e_strings(app_dir) if surfaces else []
    hit = {sid for sid, (kind, key) in surfaces.items() if reached(kind, key, app_id, literals)}
    return surfaces, hit, error


def _summary(surfaces: dict, hit: set) -> str:
    parts = []
    for kind in KINDS:
        ids = [s for s, (k, _) in surfaces.items() if k == kind]
        if ids:
            parts.append(f"{kind} {sum(1 for s in ids if s in hit)}/{len(ids)}")
    return ", ".join(parts) or "none"


def base_tree(app_dir: Path, base: str) -> Path | None:
    """The app as it was at `base`, unpacked into a temporary directory, or None."""
    try:
        proc = subprocess.run(["git", "-c", "safe.directory=*", "archive", "--format=tar", f"{base}:./"],
                              cwd=str(app_dir), capture_output=True, check=False)
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    dest = Path(tempfile.mkdtemp(prefix="gate150-base-"))
    with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as tar:
        if hasattr(tarfile, "data_filter"):
            tar.extractall(dest, filter="data")
        else:  # pragma: no cover - Python < 3.12 without the backport
            tar.extractall(dest)
    return dest


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("app_dir", nargs="?", default=".")
    ap.add_argument("--base", default="")
    args = ap.parse_args(argv[1:])
    app_dir = Path(args.app_dir).resolve()
    surfaces, hit, error = census(app_dir)
    if error:
        print(f"{TAG}: {error}, so the manifest pages could not be counted.")
        return EXIT_ERROR
    stock = f"{len(hit)} of {len(surfaces)} surface(s) reached by an e2e spec ({_summary(surfaces, hit)})"
    if not surfaces:
        print(f"{TAG}: no manifest page, settings section, dashboard widget or public page, so there is no surface to reach.")
        return EXIT_NOT_APPLICABLE
    for sid in sorted(set(surfaces) - hit):
        print(f"  unreached {sid} ({surfaces[sid][1]})")
    if not args.base:
        print(f"{TAG}: no delta base, so there is nothing to ratchet against; stock: {stock}.")
        return EXIT_NOT_APPLICABLE
    old_dir = base_tree(app_dir, args.base)
    if old_dir is None:
        print(f"{TAG}: the base {args.base} could not be unpacked, so the ratchet did not run.")
        return EXIT_ERROR
    try:
        old_surfaces, old_hit, old_error = census(old_dir)
    finally:
        shutil.rmtree(old_dir, ignore_errors=True)
    findings = []
    for sid in sorted(surfaces):
        if sid in hit:
            continue
        if sid not in old_surfaces:
            findings.append(f"  new {sid} ({surfaces[sid][1]}) arrives with no e2e spec that reaches it.")
        elif sid in old_hit:
            findings.append(f"  lost {sid} ({surfaces[sid][1]}) was reached by an e2e spec at {args.base} and is not now.")
    for line in findings:
        print(line)
    base_part = (f"base {len(old_hit)} of {len(old_surfaces)}" if not old_error
                 else f"base not counted ({old_error})")
    print(f"{TAG}: {stock}; {base_part}; {len(findings)} finding(s).")
    return EXIT_FAIL if findings else EXIT_PASS


if __name__ == "__main__":
    sys.exit(main(sys.argv))
