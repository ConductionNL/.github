#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 24 presence precondition: a render-surface leaf ships its `leaves` bundle.

OpenRegister's LeafScriptListener loads a providing app's leaf client half on
other apps' pages from one webpack entry: the entry named `leaves`, built as
`js/<app>-leaves.js`. An app that ships no such bundle is skipped without a
word, because enqueuing a missing script would 404 on someone else's page. So
a leaf whose server descriptor declares a render surface, and whose app builds
no `leaves` entry, renders nothing on every consuming page while the parity
check (which reads the source of both halves) stays green (hydra ADR-139,
Decision 12).

A leaf declares a render surface when its `new LeafDescriptor(` file names
`KIND_RENDER_SURFACE`, constructs a `LeafRendering`, or sets a `renderMode`.

The bundle is present when the app's webpack config declares a `leaves` entry
or an output named `<something>-leaves.js`, or when `js/<app>-leaves.js` is
committed.

The helper prints a count and never a verdict word; the runner chooses the
verdict. Exit codes: 0 no finding, 1 findings, 2 error, 4 not applicable (no
leaf in lib/ declares a render surface).

Usage: check_leaf_bundle_entry.py [app-dir]
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from source_scope import js_comment_mask, php_mask  # noqa: E402

TAG = "[gate-24] leaf-bundle-entry"

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_ERROR = 2
EXIT_NOT_APPLICABLE = 4

_DESCRIPTOR = re.compile(r"\bnew\s+\\?(?:[A-Za-z_][A-Za-z0-9_]*\\)*LeafDescriptor\s*\(")
_RENDER_SURFACE = re.compile(r"\bKIND_RENDER_SURFACE\b|\bnew\s+\\?(?:[A-Za-z_][A-Za-z0-9_]*\\)*LeafRendering\s*\(|\brenderMode\b")
# `leaves: {`, `'leaves': '...'` or `"leaves":` as an object key.
_LEAVES_KEY = re.compile(r"(?:^|[{,\s])['\"]?leaves['\"]?\s*:")
# An output file named `…-leaves.js`, as a literal or `appId + '-leaves.js'`.
_LEAVES_FILE = re.compile(r"-leaves(?:\.js)?['\"`]")
_APP_ID = re.compile(r"<id>\s*([A-Za-z0-9_-]+)\s*</id>")
_WEBPACK_CONFIGS = ("webpack.config.js", "webpack.config.cjs", "webpack.config.mjs", "webpack.config.ts")
_SKIP_DIRS = {"vendor", "node_modules", ".git"}


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def render_surface_leaves(app_dir: Path) -> list[str]:
    """Relative paths of the lib/ files that build a render-surface leaf descriptor."""
    lib = app_dir / "lib"
    out: list[str] = []
    if not lib.is_dir():
        return out
    for root, dirs, files in os.walk(lib):
        dirs[:] = sorted(d for d in dirs if d not in _SKIP_DIRS)
        for name in sorted(files):
            if not name.endswith(".php"):
                continue
            path = Path(root) / name
            raw = _read(path)
            if "LeafDescriptor" not in raw:
                continue
            code = php_mask(raw)
            if _DESCRIPTOR.search(code) and _RENDER_SURFACE.search(code):
                out.append(str(path.relative_to(app_dir)))
    return out


def app_id(app_dir: Path) -> str:
    m = _APP_ID.search(_read(app_dir / "appinfo" / "info.xml"))
    return m.group(1) if m else ""


def bundle_evidence(app_dir: Path) -> str | None:
    """Where the `leaves` bundle is declared, or None when nothing declares it."""
    for name in _WEBPACK_CONFIGS:
        path = app_dir / name
        if not path.is_file():
            continue
        code = js_comment_mask(_read(path))
        if _LEAVES_KEY.search(code) or _LEAVES_FILE.search(code):
            return name
    ident = app_id(app_dir)
    if ident and (app_dir / "js" / f"{ident}-leaves.js").is_file():
        return f"js/{ident}-leaves.js"
    return None


def main(argv: list[str]) -> int:
    app_dir = Path(argv[1] if len(argv) > 1 else ".").resolve()
    if not app_dir.is_dir():
        print(f"{TAG}: {app_dir} is not a directory.")
        return EXIT_ERROR
    leaves = render_surface_leaves(app_dir)
    if not leaves:
        print(f"{TAG}: no LeafDescriptor in lib/ declares a render surface, so no leaf bundle is required.")
        return EXIT_NOT_APPLICABLE
    evidence = bundle_evidence(app_dir)
    if evidence is not None:
        print(f"{TAG}: checked {len(leaves)} render-surface leaf file(s); 0 finding(s): the leaves bundle is declared in {evidence}.")
        return EXIT_PASS
    ident = app_id(app_dir) or "<app>"
    for rel in leaves:
        print(f"  {rel}: declares a render surface, but the app builds no `leaves` webpack entry "
              f"(js/{ident}-leaves.js), so OpenRegister's LeafScriptListener never loads its client half.")
    print(f"{TAG}: checked {len(leaves)} render-surface leaf file(s); {len(leaves)} finding(s).")
    return EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main(sys.argv))
