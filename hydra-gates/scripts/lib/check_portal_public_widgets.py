#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 144 portal-public-widgets: a portal renders only public-safe widgets (hydra ADR-133 Decision 11).

The communal widget registry (``dashboardWidgetRegistry`` in
``@conduction/nextcloud-vue``) is the portal's catalog. An entry carries
``public: boolean``, default ``false``, and the portal mounts only entries where
``isPublicWidgetType()`` is true. This gate is the security boundary of that
flag: every ``widgetKey`` a portal page or a portal contribution places must be
registered with ``public: true``.

Placements read (``'widgetKey' => '<key>'`` in PHP, ``"widgetKey": "<key>"`` in
JSON):

- in portaliq (``appinfo/info.xml`` id): every PHP and JSON file under ``lib/``,
  which holds the seeded sites, the example sets and the provisioned pages;
- in any other app: every PHP and JSON file under ``lib/Portal/``, where its
  ``PortalContributionProvider`` lives.

A register file whose ``x-openregister.type`` is ``mock`` is sample data and is
not read. A key written in a variable, or built at runtime, is not seen.

Registrations read (``registerDashboardWidget('<key>', { ... })`` with
``public: true`` among the entry's own properties):

- the library source, ``node_modules/@conduction/nextcloud-vue/src`` in the app
  or one level up, which is where CI installs it;
- the app's own ``src/``, as host overrides. A host registration replaces the
  library's entry for that key (last registration wins), so a host override
  without ``public: true`` makes the key non-public.

Exit codes: 0 pass, 1 findings, 2 error, 3 the library source was not found and
a key could not be judged, 4 not applicable.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

GATE = "[gate-144] portal-public-widgets"

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_ERROR = 2
EXIT_WIRING = 3
EXIT_NOT_APPLICABLE = 4

PORTAL_APP_ID = "portaliq"
LIBRARY = Path("@conduction") / "nextcloud-vue" / "src"
SKIP_DIRS = {"node_modules", "vendor", ".git", "dist", "build", "coverage"}
SOURCE_SUFFIXES = (".js", ".mjs", ".cjs", ".ts", ".vue")

_APP_ID = re.compile(r"<id>\s*([^<\s]+)\s*</id>")
_PHP_PLACEMENT = re.compile(r"""['"]widgetKey['"]\s*=>\s*['"]([^'"\\]+)['"]""")
_JSON_PLACEMENT = re.compile(r'"widgetKey"\s*:\s*"([^"\\]+)"')
_REGISTRATION = re.compile(r"""\bregisterDashboardWidget\s*\(\s*['"]([^'"\\]+)['"]\s*,\s*\{""")
_PUBLIC = re.compile(r"(?<![\w$.])public\s*:\s*(true|false)\b")


def app_id(app_dir: Path) -> str | None:
    info = app_dir / "appinfo" / "info.xml"
    if not info.is_file():
        return None
    match = _APP_ID.search(info.read_text(encoding="utf-8", errors="replace"))
    return match.group(1) if match else None


def _walk(root: Path, suffixes: tuple[str, ...]) -> list[Path]:
    if not root.is_dir():
        return []
    files = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix in suffixes \
                and not any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            files.append(path)
    return files


def _is_mock(text: str) -> bool:
    try:
        data = json.loads(text)
    except ValueError:
        return False
    meta = data.get("x-openregister") if isinstance(data, dict) else None
    return isinstance(meta, dict) and meta.get("type") == "mock"


def placement_files(app_dir: Path, is_portal: bool) -> list[Path]:
    root = app_dir / "lib" if is_portal else app_dir / "lib" / "Portal"
    return _walk(root, (".php", ".json"))


def placements(path: Path, text: str) -> list[tuple[int, str]]:
    """(line, key) for every literal widgetKey placement in one file."""
    pattern = _PHP_PLACEMENT if path.suffix == ".php" else _JSON_PLACEMENT
    return [(text.count("\n", 0, m.start()) + 1, m.group(1)) for m in pattern.finditer(text)]


def _entry_body(text: str, start: int) -> str:
    """The text of the object literal opening at text[start] == '{', outer braces excluded.

    Nested braces are kept, so the caller can tell the entry's own properties
    from those of a nested object. Quotes are honoured so a brace in a string
    does not end the entry.
    """
    depth = 0
    quote = None
    i = start
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in "'\"`":
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i]
        i += 1
    return text[start + 1:]


def _top_level(body: str) -> str:
    """The entry body with every nested {...} and [...] blanked out."""
    out = []
    depth = 0
    for ch in body:
        if ch in "{[":
            depth += 1
        elif ch in "}]":
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(ch)
    return "".join(out)


def registrations(text: str) -> dict[str, bool]:
    """key -> whether the entry says public: true, for each registerDashboardWidget call."""
    found: dict[str, bool] = {}
    for match in _REGISTRATION.finditer(text):
        line_start = text.rfind("\n", 0, match.start()) + 1
        prefix = text[line_start:match.start()].strip()
        if prefix.startswith(("*", "//", "/*")):
            continue
        own = _top_level(_entry_body(text, match.end() - 1))
        flag = _PUBLIC.search(own)
        found[match.group(1)] = bool(flag) and flag.group(1) == "true"
    return found


def library_root(app_dir: Path) -> Path | None:
    for base in (app_dir / "node_modules", app_dir.parent / "node_modules"):
        candidate = base / LIBRARY
        if candidate.is_dir():
            return candidate
    return None


def registry(app_dir: Path) -> tuple[dict[str, bool], Path | None]:
    entries: dict[str, bool] = {}
    library = library_root(app_dir)
    if library is not None:
        for path in _walk(library, SOURCE_SUFFIXES):
            entries.update(registrations(path.read_text(encoding="utf-8", errors="replace")))
    for path in _walk(app_dir / "src", SOURCE_SUFFIXES):
        entries.update(registrations(path.read_text(encoding="utf-8", errors="replace")))
    return entries, library


def check(app_dir: Path) -> int:
    is_portal = app_id(app_dir) == PORTAL_APP_ID
    if not is_portal and not (app_dir / "lib" / "Portal").is_dir():
        print(f"{GATE}: not applicable: this app is not the portal ({PORTAL_APP_ID}) and has no lib/Portal/ "
              "contribution, so it places no widget on a portal page.")
        return EXIT_NOT_APPLICABLE

    placed: list[tuple[str, int, str]] = []
    files_read = 0
    for path in placement_files(app_dir, is_portal):
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix == ".json" and _is_mock(text):
            continue
        files_read += 1
        rel = path.relative_to(app_dir).as_posix()
        placed.extend((rel, line, key) for line, key in placements(path, text))

    if not placed:
        print(f"{GATE}: not applicable: read {files_read} file(s) and found no literal widgetKey placement "
              "in a portal page or contribution.")
        return EXIT_NOT_APPLICABLE

    entries, library = registry(app_dir)
    keys = sorted({key for _, _, key in placed})
    public = sorted(k for k, v in entries.items() if v)
    print(f"{GATE}: checked {len(placed)} placement(s) of {len(keys)} widget key(s) in {files_read} file(s), "
          f"against {len(entries)} registered widget type(s), {len(public)} of them public")

    findings = []
    unresolved = []
    for rel, line, key in placed:
        if entries.get(key) is True:
            continue
        if key not in entries and library is None:
            unresolved.append((rel, line, key))
            continue
        why = "registered without public: true" if key in entries else "not registered"
        findings.append(f"{rel}:{line}: widgetKey '{key}' is {why}")

    if unresolved:
        print(f"{GATE}: NOTE: {len(unresolved)} placement(s) of key(s) "
              f"{', '.join(sorted({k for _, _, k in unresolved}))} could not be judged: "
              f"the library source ({LIBRARY.as_posix()}) is not in node_modules. Run npm ci first.")
    if findings:
        for finding in findings:
            print(f"  {finding}")
        bad = sorted({f.split("'")[1] for f in findings})
        print(f"{GATE}: FAIL: {len(findings)} finding(s): placements of {len(bad)} widget key(s) not registered "
              f"public: {', '.join(bad)}")
        return EXIT_FAIL
    if unresolved:
        return EXIT_WIRING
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
