#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 143 portal-no-react: no React in portaliq (hydra ADR-133 Decisions 9 and 11).

The public portal runs the shared Vue manifest runtime of
``@conduction/nextcloud-vue``. NL Design System enters through design tokens and
component CSS, never through a React component library. So portaliq ships:

- no ``.jsx`` or ``.tsx`` file under ``src/``;
- no React package in any dependency section of ``package.json``: ``react``,
  ``react-dom``, or a scoped ``@<scope>/<name>-react`` component package.

A CSS-only package of a design system that also publishes React components
(``@gemeente-denhaag/card`` imports as ``index.css``) is not a finding: the
rule is about what runs, and its name says nothing about React.

Applies only to the app whose ``appinfo/info.xml`` id is ``portaliq``. Every
other app reports NOT APPLICABLE.

Exit codes: 0 pass, 1 findings, 2 error, 4 not applicable.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

GATE = "[gate-143] portal-no-react"

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_ERROR = 2
EXIT_NOT_APPLICABLE = 4

PORTAL_APP_ID = "portaliq"
REACT_SUFFIXES = (".jsx", ".tsx")
DEP_SECTIONS = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
SKIP_DIRS = {"node_modules", "vendor", ".git", "dist", "build", "coverage"}
_REACT_PACKAGE = re.compile(r"^(react|react-dom|@[^/]+/[^/]*-react)$")
_APP_ID = re.compile(r"<id>\s*([^<\s]+)\s*</id>")


def app_id(app_dir: Path) -> str | None:
    """The `<id>` of appinfo/info.xml, or None when the file is absent."""
    info = app_dir / "appinfo" / "info.xml"
    if not info.is_file():
        return None
    match = _APP_ID.search(info.read_text(encoding="utf-8", errors="replace"))
    return match.group(1) if match else None


def is_react_package(name: str) -> bool:
    return bool(_REACT_PACKAGE.match(name))


def source_files(src: Path) -> list[Path]:
    """Every file under src/, outside build and dependency directories."""
    files = []
    for path in sorted(src.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(src).parts):
            continue
        files.append(path)
    return files


def check(app_dir: Path) -> int:
    found_id = app_id(app_dir)
    if found_id != PORTAL_APP_ID:
        print(f"{GATE}: not applicable: this rule governs the portal app ({PORTAL_APP_ID}), "
              f"and appinfo/info.xml names {found_id or 'no app'}.")
        return EXIT_NOT_APPLICABLE

    findings: list[str] = []

    src = app_dir / "src"
    files = source_files(src) if src.is_dir() else []
    for path in files:
        if path.suffix in REACT_SUFFIXES:
            findings.append(f"{path.relative_to(app_dir).as_posix()}: a {path.suffix} file under src/ (React component source)")

    packages = 0
    manifest = app_dir / "package.json"
    if manifest.is_file():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except ValueError as exc:
            print(f"{GATE}: error: package.json is not valid JSON: {exc}", file=sys.stderr)
            return EXIT_ERROR
        for section in DEP_SECTIONS:
            deps = data.get(section) or {}
            if not isinstance(deps, dict):
                continue
            for name in sorted(deps):
                packages += 1
                if is_react_package(name):
                    findings.append(f"package.json: {section}.{name} is a React package")

    if not files and packages == 0:
        print(f"{GATE}: not applicable: the portal app has no file under src/ and no package in package.json.")
        return EXIT_NOT_APPLICABLE
    print(f"{GATE}: checked {len(files)} file(s) under src/ and {packages} package(s) in package.json")
    if findings:
        for finding in findings:
            print(f"  {finding}")
        print(f"{GATE}: FAIL: {len(findings)} finding(s): React in the portal (ADR-133 Decision 11)")
        return EXIT_FAIL
    return EXIT_PASS


def main(argv: list[str]) -> int:
    app_dir = Path(argv[0]) if argv else Path(".")
    try:
        return check(app_dir)
    except OSError as exc:
        print(f"{GATE}: error: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
