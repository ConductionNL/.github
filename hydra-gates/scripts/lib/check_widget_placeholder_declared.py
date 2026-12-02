#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 131 helper: widget-placeholder-declared (ADR-127 Decision 7).

A widget is drawn before its content arrives, by launchpad's first paint and by
``CnWidgetWrapper`` while it loads. Both draw the shape the widget declares. A
Nextcloud dashboard widget class in ``lib/Dashboard`` declares that shape as
``getPlaceholder(): string|array``. A class that declares nothing draws
``rows``, which is right for a list and wrong for a counter or a tile grid.

What counts as a widget class
-----------------------------
A concrete (not abstract) class in a ``lib/Dashboard/**.php`` file that
implements one of Nextcloud's dashboard interfaces (``OCP\\Dashboard\\I*Widget``)
directly, or through a parent class anywhere in ``lib/``. Abstract classes are
not judged: they are not registered, and a ``getPlaceholder()`` they declare is
inherited by every subclass. A method from a trait the class or one of its
parents uses counts as well.

Resolution is by file, not by autoloading: an interface name is resolved
through the file's ``use`` imports and namespace, and a parent class or trait
``OCA\\<App>\\<Path>`` is read from ``lib/<Path>.php`` (the PSR-4 layout every
fleet app uses). A parent that is not there (a vendor base class) cannot be
read, so such a class is judged on its own methods only and the census says how
many parents went unresolved.

Output contract (read by run-hydra-gates.sh):
  * ``[gate-131] widget-placeholder-declared: checked <N> widget class(es) ...``
    on every run that inspected something;
  * one indented line per finding;
  * ``[gate-131] widget-placeholder-declared: FAIL: <N> finding(s)`` and exit 1
    when a widget class declares no placeholder;
  * exit 4 with a reason when there is no ``lib/Dashboard`` or it holds no
    widget class, so the runner reports NOT APPLICABLE, never PASS.

Usage:
    check_widget_placeholder_declared.py <repo-root>
"""

from __future__ import annotations

import os
import re
import sys

PREFIX = "[gate-131] widget-placeholder-declared:"

_COMMENT_RE = re.compile(r"/\*.*?\*/|//[^\n]*|#(?!\[)[^\n]*", re.S)
_STRING_RE = re.compile(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"", re.S)
_NAMESPACE_RE = re.compile(r"^\s*namespace\s+([\w\\]+)\s*[;{]", re.M)
_USE_RE = re.compile(r"^\s*use\s+([^;{]+);", re.M)
_CLASS_RE = re.compile(
    r"(?<![:$\w])(?P<kind>class|trait)\s+(?P<name>\w+)"
    r"(?:\s+extends\s+(?P<extends>[\w\\]+))?"
    r"(?:\s+implements\s+(?P<implements>[\w\\,\s]+?))?\s*\{"
)
_BRACE_RE = re.compile(r"[{}]")
_MODS_RE = re.compile(r"((?:\b(?:abstract|final|readonly)\s+)+)$")
_PLACEHOLDER_RE = re.compile(r"\bfunction\s+getPlaceholder\s*\(", re.I)
_TRAIT_USE_RE = re.compile(r"^\s*use\s+([\w\\,\s]+?)\s*[;{]", re.M)

WIDGET_NAMESPACE = "OCP\\Dashboard\\"


def _strip(src: str) -> str:
    """Remove comments and string literals, keeping attributes (``#[...]``)."""
    src = _COMMENT_RE.sub(" ", src)
    return _STRING_RE.sub("''", src)


def _body(src: str, open_brace: int) -> tuple[str, str]:
    """Return the class body after the brace at ``open_brace``, and its top level only."""
    depth = 0
    top = []
    seg_start = open_brace + 1
    for m in _BRACE_RE.finditer(src, open_brace):
        i = m.start()
        if src[i] == "{":
            if depth == 1:
                top.append(src[seg_start:i])
            depth += 1
        else:
            depth -= 1
            if depth == 1:
                seg_start = i + 1
            elif depth == 0:
                top.append(src[seg_start:i])
                return src[open_brace + 1:i], "".join(top)
    return src[open_brace + 1:], "".join(top)


def _modifiers(src: str, start: int) -> str:
    """Return the class modifiers written directly before a declaration."""
    m = _MODS_RE.search(src[max(0, start - 40):start])
    return m.group(1) if m else ""


def _imports(src: str) -> dict[str, str]:
    """Map each alias a file imports to its fully qualified name."""
    out: dict[str, str] = {}
    head = src.split("class ", 1)[0] if "class " in src else src
    for m in _USE_RE.finditer(head):
        clause = m.group(1).strip()
        if clause.startswith(("function ", "const ")):
            continue
        for part in clause.split(","):
            part = part.strip()
            if not part:
                continue
            bits = re.split(r"\s+as\s+", part, flags=re.I)
            fq = bits[0].strip().lstrip("\\")
            alias = bits[1].strip() if len(bits) > 1 else fq.rsplit("\\", 1)[-1]
            out[alias] = fq
    return out


def _resolve(name: str, namespace: str, imports: dict[str, str]) -> str:
    """Resolve a class name as PHP does for a type in a declaration."""
    if name.startswith("\\"):
        return name[1:]
    first, _, rest = name.partition("\\")
    if first in imports:
        return imports[first] + ("\\" + rest if rest else "")
    return f"{namespace}\\{name}" if namespace else name


def parse_file(path: str, rel: str) -> list[dict]:
    """Return one record per class or trait declared in a PHP file."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            src = _strip(fh.read())
    except OSError:
        return []
    ns_m = _NAMESPACE_RE.search(src)
    namespace = ns_m.group(1) if ns_m else ""
    imports = _imports(src)
    records = []
    for m in _CLASS_RE.finditer(src):
        # Trait imports live at the body's top level, never inside a method.
        body, top = _body(src, m.end() - 1)
        traits = []
        for tm in _TRAIT_USE_RE.finditer(top):
            for t in tm.group(1).split(","):
                if t.strip():
                    traits.append(_resolve(t.strip(), namespace, imports))
        implements = []
        if m.group("implements"):
            implements = [
                _resolve(i.strip(), namespace, imports)
                for i in m.group("implements").split(",") if i.strip()
            ]
        records.append({
            "fq": f"{namespace}\\{m.group('name')}" if namespace else m.group("name"),
            "kind": m.group("kind"),
            "abstract": "abstract" in _modifiers(src, m.start()),
            "extends": _resolve(m.group("extends"), namespace, imports) if m.group("extends") else None,
            "implements": implements,
            "traits": traits,
            "declares": bool(_PLACEHOLDER_RE.search(body)),
            "file": rel,
        })
    return records


def _php_files(root: str, sub: str):
    """Yield (absolute, relative) paths of the .php files under root/sub."""
    base = os.path.join(root, sub)
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in ("vendor", "node_modules"))
        for fn in sorted(filenames):
            if fn.endswith(".php"):
                full = os.path.join(dirpath, fn)
                yield full, os.path.relpath(full, root)


def check(root: str) -> tuple[int, list[str], str]:
    """Judge a repository. Returns (exit code, finding lines, census line)."""
    dashboard = os.path.join(root, "lib", "Dashboard")
    if not os.path.isdir(dashboard):
        return 4, [], "no lib/Dashboard directory, so this app ships no Nextcloud dashboard widget class to judge."

    index: dict[str, dict] = {}
    for full, rel in _php_files(root, os.path.join("lib", "Dashboard")):
        for rec in parse_file(full, rel):
            index.setdefault(rec["fq"], rec)
    tried: set[str] = set()

    def lookup(fq: str) -> dict | None:
        """Find a class or trait by name, reading its PSR-4 file under lib/ on demand."""
        if fq in index:
            return index[fq]
        if fq in tried:
            return None
        tried.add(fq)
        parts = fq.split("\\")
        if len(parts) > 2 and parts[0] == "OCA":
            rel = os.path.join("lib", *parts[2:]) + ".php"
            full = os.path.join(root, rel)
            if os.path.isfile(full):
                for rec in parse_file(full, rel):
                    index.setdefault(rec["fq"], rec)
        return index.get(fq)

    def is_widget(rec: dict, seen: set[str]) -> bool:
        if any(i.startswith(WIDGET_NAMESPACE) for i in rec["implements"]):
            return True
        parent = rec["extends"]
        if parent and parent not in seen and lookup(parent):
            seen.add(parent)
            return is_widget(index[parent], seen)
        return False

    def declares(rec: dict, seen: set[str]) -> bool:
        if rec["declares"]:
            return True
        for t in rec["traits"]:
            if t not in seen and lookup(t):
                seen.add(t)
                if declares(index[t], seen):
                    return True
        parent = rec["extends"]
        if parent and parent not in seen and lookup(parent):
            seen.add(parent)
            return declares(index[parent], seen)
        return False

    judged = 0
    unresolved = 0
    findings = []
    dash_prefix = os.path.join("lib", "Dashboard") + os.sep
    for fq, rec in sorted(list(index.items())):
        if rec["kind"] != "class" or rec["abstract"] or not rec["file"].startswith(dash_prefix):
            continue
        if not is_widget(rec, {fq}):
            continue
        judged += 1
        if rec["extends"] and lookup(rec["extends"]) is None:
            unresolved += 1
        if not declares(rec, {fq}):
            findings.append(
                f"  {rec['file']}: {fq} is a Nextcloud dashboard widget and declares no "
                f"getPlaceholder(), so its first paint draws the default `rows` shape. "
                f"Return one of rows, lines, block, tiles, counter or heading "
                f"(or ['shape' => ..., 'count' => 1..24]) (ADR-127 Decision 7)."
            )

    if judged == 0:
        return 4, [], "lib/Dashboard holds no concrete class implementing an OCP\\Dashboard widget interface, so there is no widget class to judge."

    census = (
        f"{PREFIX} checked {judged} widget class(es) in lib/Dashboard, "
        f"{judged - len(findings)} declare a placeholder, {len(findings)} do not"
        + (f", {unresolved} with a parent outside lib/ that could not be read" if unresolved else "")
    )
    return (1 if findings else 0), findings, census


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check_widget_placeholder_declared.py <repo-root>", file=sys.stderr)
        return 2
    rc, findings, census = check(argv[1])
    if rc == 4:
        print(f"{PREFIX} {census}")
        return 4
    print(census)
    for line in findings:
        print(line)
    if findings:
        print(f"{PREFIX} FAIL: {len(findings)} finding(s)")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
