#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 149 status-implemented-file-exists: `Implemented` resolves to code.

hydra ADR-139, Decision 6: a spec requirement marked `Implemented` or `done`
whose key source files or named symbols do not exist is a defect. The status
is a claim about the tree, and nothing else re-reads it once it is written, so
a renamed or deleted file leaves the requirement reading as built.

WHAT IS A MARKED REQUIREMENT
============================
Every ``Requirement:`` / ``REQ-…`` heading block in ``openspec/specs/**/spec.md``
whose own status line (``**Status:** Implemented``, ``**Status**: done``,
``Status: done``) says implemented or done. A requirement without a status line
of its own takes the spec's status, from its frontmatter ``status:`` or its
``**Status**:`` header line. The ``## Purpose`` text and scenarios belong to
the requirement they sit under.

WHAT IS A CLAIM
===============
Only inline code spans (`` `…` ``) outside fenced code blocks, and not on an
``@e2e``/``@spec``/``@contract``/``@visual`` tag line (gates 46 and 113 own
those):

    lib/Service/FooService.php      a path under one of this repo's top-level
                                    source roots, with a file extension and no
                                    wildcard or placeholder, must exist.
    FooService::bar()               when ``FooService`` is declared in this
                                    repo's lib/, a ``function bar`` must exist
                                    in lib/ (a trait or parent may hold it).
    OCA\\<ThisApp>\\…\\Foo           a class in this app's own namespace must
                                    be declared in lib/.

A class name that is declared nowhere in this repo is NOT a finding: the
fleet's specs cite OpenRegister and Nextcloud classes by short name
(``ObjectService::saveObject()``), and this gate cannot see sibling repos.
Those are counted as unverifiable in the census line.

The helper prints a count and never a verdict word; the runner chooses the
verdict. Exit codes: 0 no finding, 1 findings, 2 error, 4 not applicable (no
marked requirement names a checkable claim).

Usage: check_status_implemented_file_exists.py [app-dir]
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

TAG = "[gate-149] status-implemented-file-exists"

EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_ERROR = 2
EXIT_NOT_APPLICABLE = 4

IMPLEMENTED = {"implemented", "done"}
# js/ is left out on purpose: it holds build output, which is not committed.
SOURCE_ROOTS = ("lib", "src", "appinfo", "templates", "tests", "css", "img", "l10n", "scripts")
_EXTENSIONS = ("php", "js", "mjs", "cjs", "ts", "vue", "json", "xml", "css", "scss", "sh", "py", "yml", "yaml", "md", "svg", "html")

_REQ_HEADING = re.compile(r"^(#{2,4})\s+(?:Requirement\b|REQ-[\w-]+)")
_HEADING = re.compile(r"^(#{1,6})\s")
_STATUS_LINE = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*Status:?\*\*:?|Status:)\s*([A-Za-z-]+)", re.IGNORECASE)
_FRONT_STATUS = re.compile(r"^status:\s*['\"]?([A-Za-z-]+)", re.IGNORECASE)
_FENCE = re.compile(r"^\s*(```|~~~)")
_TAG_LINE = re.compile(r"^\s*(?:[-*]\s+)?@(?:e2e|spec|contract|visual)\b")
_CODE_SPAN = re.compile(r"`([^`\n]+)`")
_PATH = re.compile(
    r"^(?:\./)?(?P<path>(?:" + "|".join(SOURCE_ROOTS) + r")/[A-Za-z0-9_.@/+-]+\.(?:" + "|".join(_EXTENSIONS) + r"))$")
_STATIC_CALL = re.compile(r"^\\?(?:[A-Za-z_][A-Za-z0-9_]*\\)*(?P<cls>[A-Z][A-Za-z0-9_]*)::(?P<method>[a-z_][A-Za-z0-9_]*)(?:\(.*\))?$")
_FQCN = re.compile(r"^\\?OCA\\(?P<ns>[A-Za-z0-9_]+)\\(?:[A-Za-z0-9_]+\\)*(?P<cls>[A-Z][A-Za-z0-9_]*)$")
_DECL = re.compile(r"^\s*(?:(?:final|abstract|readonly)\s+)*(?:class|interface|trait|enum)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE)
_FUNC = re.compile(r"\bfunction\s+&?\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(")
_NAMESPACE = re.compile(r"^\s*namespace\s+OCA\\([A-Za-z0-9_]+)", re.MULTILINE)
_SKIP_DIRS = {"vendor", "node_modules", ".git"}
# A sentence that removes, forbids or retires a file names it as absent.
_NEGATION = re.compile(
    r"\b(?:no|not|never|none|removed?|delet(?:ed|es)|absent|gone|retired|legacy|deprecated|"
    r"replaced|dropped|without|instead of|no longer)\b", re.IGNORECASE)
# A sentence that places the file in another repository.
_FOREIGN_APPS = ("openregister", "nextcloud-vue", "nc-vue", "openconnector", "integriq", "opencatalogi",
                 "nextcloud server", "nextcloud core", "upstream")
_BLOCK_START = re.compile(r"^\s*(?:[-*+]\s|\d+\.\s|#|\||>)")


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


class PhpIndex:
    """The classes and function names declared under lib/."""

    def __init__(self, app_dir: Path):
        self.classes: set[str] = set()
        self.class_text: dict[str, str] = {}
        self.functions: set[str] = set()
        self.namespaces: set[str] = set()
        lib = app_dir / "lib"
        if not lib.is_dir():
            return
        for root, dirs, files in os.walk(lib):
            dirs[:] = [d for d in dirs if d not in _SKIP_DIRS]
            for name in files:
                if not name.endswith(".php"):
                    continue
                text = _read(Path(root) / name)
                for cls in _DECL.findall(text):
                    self.classes.add(cls)
                    self.class_text[cls] = self.class_text.get(cls, "") + text
                self.functions.update(_FUNC.findall(text))
                self.namespaces.update(_NAMESPACE.findall(text))


    def magic_accessor(self, cls: str, method: str) -> bool:
        """True when `method` is an Entity-style get/set/is accessor of a property `cls` declares."""
        m = re.match(r"^(?:get|set|is)([A-Z][A-Za-z0-9_]*)$", method)
        if not m:
            return False
        prop = m.group(1)[0].lower() + m.group(1)[1:]
        return re.search(r"\$" + re.escape(prop) + r"\b", self.class_text.get(cls, "")) is not None


def spec_status(lines: list[str]) -> str:
    """The spec-wide status: frontmatter `status:`, else a `**Status**:` line before the first `## `."""
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            m = _FRONT_STATUS.match(line)
            if m:
                return m.group(1).lower()
    for line in lines:
        if line.startswith("## "):
            break
        m = _STATUS_LINE.match(line)
        if m:
            return m.group(1).lower()
    return ""


def requirements(lines: list[str]):
    """Yield (title, start_line, body_lines[(lineno, text)], own_status) per requirement block."""
    i = 0
    n = len(lines)
    while i < n:
        m = _REQ_HEADING.match(lines[i])
        if not m:
            i += 1
            continue
        level = len(m.group(1))
        title = lines[i].lstrip("#").strip()
        start = i + 1
        body: list[tuple[int, str]] = []
        own = ""
        j = i + 1
        while j < n:
            h = _HEADING.match(lines[j])
            if h and len(h.group(1)) <= level:
                break
            body.append((j + 1, lines[j]))
            if not own:
                sm = _STATUS_LINE.match(lines[j])
                if sm:
                    own = sm.group(1).lower()
            j += 1
        yield title, start, body, own
        i = j


def sentences(body: list[tuple[int, str]]):
    """Yield (first_lineno, text) per paragraph or list item, outside fenced blocks."""
    in_fence = False
    cur: list[tuple[int, str]] = []
    for lineno, text in body:
        if _FENCE.match(text):
            if cur:
                yield cur
                cur = []
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not text.strip() or _BLOCK_START.match(text):
            if cur:
                yield cur
            cur = [(lineno, text)] if text.strip() else []
            continue
        cur.append((lineno, text))
    if cur:
        yield cur


def claims(body: list[tuple[int, str]], own_app: str = ""):
    """Yield (lineno, token) for every inline code span that may name this repo's source.

    A sentence that negates (the file is removed, forbidden, legacy) or that
    names another repository is skipped whole: its code spans are not a claim
    that this tree holds the file.
    """
    foreign = tuple(a for a in _FOREIGN_APPS if a != own_app.lower())
    for chunk in sentences(body):
        joined = " ".join(t for _, t in chunk)
        if _TAG_LINE.match(chunk[0][1]):
            continue
        prose = _CODE_SPAN.sub(" ", joined)
        if _NEGATION.search(prose) or any(a in prose.lower() for a in foreign):
            continue
        for lineno, text in chunk:
            for m in _CODE_SPAN.finditer(text):
                yield lineno, m.group(1).strip()


def judge(token: str, app_dir: Path, index: PhpIndex) -> tuple[str, str] | None:
    """None when the token makes no checkable claim, else (kind, problem-or-empty)."""
    pm = _PATH.match(token)
    if pm:
        path = pm.group("path")
        if any(c in path for c in "*{}<>"):
            return None
        return ("file", "" if (app_dir / path).exists() else f"`{path}` does not exist")
    sm = _STATIC_CALL.match(token)
    if sm:
        cls, method = sm.group("cls"), sm.group("method")
        if method == "class":
            return None
        if cls not in index.classes:
            return ("unverifiable", "")
        if method not in index.functions and not index.magic_accessor(cls, method):
            return ("symbol", f"`{cls}` has no `{method}` method anywhere in lib/")
        return ("symbol", "")
    fm = _FQCN.match(token)
    if fm and fm.group("ns") in index.namespaces:
        cls = fm.group("cls")
        return ("symbol", "" if cls in index.classes else f"`{token}` is declared nowhere in lib/")
    return None


def main(argv: list[str]) -> int:
    app_dir = Path(argv[1] if len(argv) > 1 else ".").resolve()
    specs_dir = app_dir / "openspec" / "specs"
    if not specs_dir.is_dir():
        print(f"{TAG}: no openspec/specs, so no requirement claims to be implemented.")
        return EXIT_NOT_APPLICABLE
    index = PhpIndex(app_dir)
    m = re.search(r"<id>\s*([A-Za-z0-9_-]+)\s*</id>", _read(app_dir / "appinfo" / "info.xml"))
    own_app = m.group(1) if m else ""
    marked = 0
    checked = 0
    unverifiable = 0
    findings: list[str] = []
    for spec in sorted(specs_dir.rglob("spec.md")):
        rel = spec.relative_to(app_dir)
        lines = _read(spec).splitlines()
        default = spec_status(lines)
        for title, start, body, own in requirements(lines):
            status = own or default
            if status not in IMPLEMENTED:
                continue
            marked += 1
            seen: set[str] = set()
            for lineno, token in claims(body, own_app):
                if token in seen:
                    continue
                seen.add(token)
                verdict = judge(token, app_dir, index)
                if verdict is None:
                    continue
                kind, problem = verdict
                if kind == "unverifiable":
                    unverifiable += 1
                    continue
                checked += 1
                if problem:
                    findings.append(f"  {rel}:{lineno}: \"{title[:80]}\" is marked {status}, but {problem}.")
    if checked == 0:
        print(f"{TAG}: {marked} requirement(s) marked implemented or done, none naming a file or symbol this repo "
              f"can check ({unverifiable} cite a class declared outside it), so no claim was judged.")
        return EXIT_NOT_APPLICABLE
    for line in findings:
        print(line)
    print(f"{TAG}: checked {checked} claim(s) in {marked} requirement(s) marked implemented or done "
          f"({unverifiable} cite a class declared outside this repo and were not judged); {len(findings)} finding(s).")
    return EXIT_FAIL if findings else EXIT_PASS


if __name__ == "__main__":
    sys.exit(main(sys.argv))
