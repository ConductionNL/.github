#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""
Gate 147: vue-hex-colour.

ADR-137 Decision 1: components use Nextcloud CSS variables and the semantic
tokens, never a hard-coded colour, so dark mode and every NL Design theme flow
through. A hex literal in a `.vue` file pins one colour for every theme.

WHAT IS READ. Tracked `.vue` files under src/:

- `<style>`: a hex colour in a declaration value or a preprocessor variable
  (`color: #0082c9`, `$accent: #fff`). Selector lines are skipped, so an id
  selector such as `#add {` is not a colour.
- `<script>`: a hex colour inside a string literal (`'#0082c9'`,
  `'1px solid #ccc'`).
- Comments in either block are skipped.

THE FOUR ALLOWED PLACES OF ADR-137 DECISION 3.

1. Brand: the cobalt `#21468B`, and any file whose path names a brand
   component (`Brand` in the path).
2. Fixed-theme surfaces: a comment `fixed-theme: <reason>` exempts its own line
   and the next one, the CSS rule it sits in, or, at the top of a `<style>`
   block, the whole block. A bare `fixed-theme:` with no reason exempts nothing.
3. Syntax highlighting: a rule whose selector names `.hljs`, `.token`, `.cm-`,
   `.shiki` or `.prism`, and any file with `highlight` or `syntax` in its path.
4. The fallback of `var(--nc-token, #fallback)`, nested functions included.

WARN, then HARD (the ADR's start level): the runner prints the findings as a
warning until HYDRA_GATE_VUE_HEX_BLOCKING=1 promotes them.

Exit codes: 0 no finding, 1 findings, 4 no `.vue` file under src/.
Every path that reaches a verdict prints `checked N .vue file(s)`.
"""

import os
import re
import subprocess
import sys

SKIP_PARTS = ("vendor", "node_modules", "dist", "build", "custom_apps")
BRAND_HEX = frozenset({"#21468b"})
HIGHLIGHT_SELECTOR = re.compile(r"\.(?:hljs|token|cm-|shiki|prism)")
HIGHLIGHT_PATH = re.compile(r"highlight|syntax", re.IGNORECASE)
BRAND_PATH = re.compile(r"brand", re.IGNORECASE)

HEX = re.compile(r"(?<![\w#&/-])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])")
FIXED_THEME = re.compile(r"fixed-theme:\s*[^\s*]")
BLOCK = re.compile(r"<(style|script)\b[^>]*>(.*?)</\1\s*>", re.DOTALL | re.IGNORECASE)
_STRING = re.compile(r"""'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`""")


def tracked_vue(root):
    """
    Tracked `.vue` files under src/, falling back to a walk.

    :param root: repository root.
    :return: sorted list of paths relative to root.
    """
    src = os.path.join(root, "src")
    if not os.path.isdir(src):
        return []
    files = []
    try:
        out = subprocess.run(
            ["git", "-c", "safe.directory=*", "-C", root, "ls-files", "-z", "--", "src"],
            capture_output=True, check=True,
        ).stdout.decode("utf-8", "replace")
        files = [f for f in out.split("\0") if f]
    except (OSError, subprocess.CalledProcessError):
        files = []
    if not files:
        for base, subdirs, names in os.walk(src):
            subdirs[:] = [s for s in subdirs if s not in SKIP_PARTS]
            files.extend(os.path.relpath(os.path.join(base, n), root) for n in names)
    return sorted(
        f for f in set(files)
        if f.endswith(".vue")
        and not any(p in SKIP_PARTS for p in f.split("/")[:-1])
        and os.path.isfile(os.path.join(root, f))
    )


def in_var_fallback(text, index):
    """
    Whether position `index` sits in the fallback argument of a `var()` call.

    :param text: the line.
    :param index: offset of the hex literal.
    :return: True when an enclosing `var(` has a comma before the literal.
    """
    depth = 0
    comma = False
    for pos in range(index - 1, -1, -1):
        char = text[pos]
        if char == ")":
            depth += 1
        elif char == "(":
            if depth > 0:
                depth -= 1
                continue
            if text[max(0, pos - 3):pos] == "var":
                if comma:
                    return True
                return False
            comma = False
        elif char == "," and depth == 0:
            comma = True
    return False


def _mask_comments(code, style):
    """
    Blank out comments, keeping offsets and newlines, and report annotations.

    :param code: block content.
    :param style: True for a `<style>` block.
    :return: (masked text, set of 0-based line indexes holding a fixed-theme note).
    """
    out = []
    notes = set()
    i = 0
    line = 0
    length = len(code)
    while i < length:
        if code.startswith("/*", i):
            end = code.find("*/", i + 2)
            end = length if end == -1 else end + 2
            chunk = code[i:end]
        elif code.startswith("//", i) and (i == 0 or code[i - 1] != ":"):
            end = code.find("\n", i)
            end = length if end == -1 else end
            chunk = code[i:end]
        elif not style and code[i] in "'\"`":
            m = _STRING.match(code, i)
            if m:
                out.append(m.group(0))
                line += m.group(0).count("\n")
                i = m.end()
                continue
            out.append(code[i])
            i += 1
            continue
        else:
            if code[i] == "\n":
                line += 1
            out.append(code[i])
            i += 1
            continue
        if FIXED_THEME.search(chunk):
            notes.add(line)
        out.append(re.sub(r"[^\n]", " ", chunk))
        line += chunk.count("\n")
        i = end
    return "".join(out), notes


_DECLARATION = re.compile(r"^\s*(?:\$|--)?[A-Za-z][\w-]*\s*:")


def _style_values(text):
    """
    The hex literals on a style line that sit in a value, not a selector.

    :param text: the line, comments masked.
    :return: list of (offset, hex).
    """
    start = 0
    if "{" in text:
        start = text.rindex("{") + 1
    elif text.rstrip().endswith(",") and not _DECLARATION.match(text):
        return []
    return [(m.start(), m.group(0)) for m in HEX.finditer(text, start)]


def scan_style(code, first_line):
    """
    Hex colours in a `<style>` block that no allowed place covers.

    :param code: block content.
    :param first_line: 1-based file line of the block's first line.
    :return: list of (line, hex).
    """
    masked, notes = _mask_comments(code, True)
    lines = masked.split("\n")
    if any(not "".join(lines[:n]).strip() for n in notes):
        return []
    findings = []
    stack = []
    exempt_depth = None
    pending_note = False
    for idx, text in enumerate(lines):
        if idx in notes:
            if stack:
                exempt_depth = len(stack) if exempt_depth is None else min(exempt_depth, len(stack))
            else:
                pending_note = True
        if exempt_depth is None and not pending_note and not HIGHLIGHT_SELECTOR.search(" ".join(stack + [text.split("{")[0] if "{" in text else ""])):
            for col, value in _style_values(text):
                if value.lower() in BRAND_HEX or in_var_fallback(text, col):
                    continue
                findings.append((first_line + idx, value))
        for char_pos, char in enumerate(text):
            if char == "{":
                stack.append(text[:char_pos].strip() or "")
                if pending_note:
                    exempt_depth = len(stack)
                    pending_note = False
            elif char == "}":
                if stack:
                    stack.pop()
                if exempt_depth is not None and len(stack) < exempt_depth:
                    exempt_depth = None
    return findings


def scan_script(code, first_line):
    """
    Hex colours inside string literals of a `<script>` block.

    :param code: block content.
    :param first_line: 1-based file line of the block's first line.
    :return: list of (line, hex).
    """
    masked, notes = _mask_comments(code, False)
    exempt = set()
    for n in notes:
        exempt.update((n, n + 1))
    findings = []
    for m in _STRING.finditer(masked):
        literal = m.group(0)
        for h in HEX.finditer(literal):
            value = h.group(0).lower()
            if value in BRAND_HEX or in_var_fallback(literal, h.start()):
                continue
            line_idx = masked.count("\n", 0, m.start() + h.start())
            if line_idx in exempt:
                continue
            findings.append((first_line + line_idx, h.group(0)))
    return findings


def scan_file(text, path):
    """
    Every hex colour a `.vue` file holds outside the allowed places.

    :param text: file content.
    :param path: path relative to the repository root.
    :return: list of (line, hex, block name).
    """
    if BRAND_PATH.search(path) or HIGHLIGHT_PATH.search(path):
        return []
    findings = []
    for m in BLOCK.finditer(text):
        kind = m.group(1).lower()
        first_line = text.count("\n", 0, m.start(2)) + 1
        scan = scan_style if kind == "style" else scan_script
        findings.extend((line, value, kind) for line, value in scan(m.group(2), first_line))
    return findings


def main(argv):
    """
    Entry point.

    :param argv: argv, where argv[1] is the repository root (default ".").
    :return: 0 clean, 1 findings, 4 no `.vue` file.
    """
    root = argv[1] if len(argv) > 1 else "."
    files = tracked_vue(root)
    total = 0
    for rel in files:
        try:
            with open(os.path.join(root, rel), "r", encoding="utf-8", errors="replace") as handle:
                text = handle.read()
        except OSError:
            continue
        for line, value, kind in scan_file(text, rel):
            total += 1
            print("FINDING %s:%d: %s in <%s>" % (rel, line, value, kind))
    if total:
        print("")
        print("Use a Nextcloud CSS variable or a semantic token (ADR-137 Decisions 1-3).")
        print("A hex is allowed only for the brand, a fixed-theme surface annotated")
        print("`/* fixed-theme: <reason> */`, syntax highlighting, or as the fallback in")
        print("`var(--token, #fallback)`.")
    print("checked %d .vue file(s)" % len(files))
    if not files:
        return 4
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
