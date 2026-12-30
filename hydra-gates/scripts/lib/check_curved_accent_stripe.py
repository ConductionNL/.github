#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 153: curved-accent-stripe (hydra ADR-100).

A coloured edge on one side of a rounded element curls round the corner and
tapers, which reads as generated rather than designed. This checker finds a
rule block that draws such an edge:

  - a one-side border (`border-left`, `border-inline-start`, `border-top`,
    and their siblings) wider than 1px in a colour that is not a neutral
    divider (`--color-border*`, `transparent`), or
  - an inset `box-shadow` offset on one axis only, with no blur and no
    spread (`inset 3px 0 0 0 var(--color-error)`),

where the corners on that side carry a radius larger than the edge, either
in the same block or in the block of its BEM base class (`.x__card` for
`.x__card--overdue`). A `var()` or percentage radius counts as large.

The ADR-100 recipe (a `::before` bar that stops where the corner starts), a
square tab underline, a 1px neutral divider and a stripe at least as wide as
the radius all pass, because none of them meets every condition above.

With `--base REF` a finding is NEW when its stripe line or the radius line of
its own block was added or changed since REF, and INHERITED otherwise; only
NEW findings fail (ADR-020). Without `--base` every finding is NEW.

Usage: check_curved_accent_stripe.py [--base REF] FILE...
Exit:  0 no NEW finding, 1 at least one NEW finding, 2 a file or the diff
       could not be read.
"""

import argparse
import math
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diff_lines  # noqa: E402

TAG = "[gate-153] curved-accent-stripe"
LARGE = math.inf

SIDE_OF = {
    "border-left": "left",
    "border-right": "right",
    "border-top": "top",
    "border-bottom": "bottom",
    "border-inline-start": "left",
    "border-inline-end": "right",
    "border-block-start": "top",
    "border-block-end": "bottom",
}
CORNERS = {
    "left": ("tl", "bl"),
    "right": ("tr", "br"),
    "top": ("tl", "tr"),
    "bottom": ("bl", "br"),
}
CORNER_PROPS = {
    "border-top-left-radius": "tl",
    "border-start-start-radius": "tl",
    "border-top-right-radius": "tr",
    "border-start-end-radius": "tr",
    "border-bottom-right-radius": "br",
    "border-end-end-radius": "br",
    "border-bottom-left-radius": "bl",
    "border-end-start-radius": "bl",
}
STYLES = {"solid", "dashed", "dotted", "double", "groove", "ridge", "inset", "outset"}
PSEUDO_ELEMENT = re.compile(r"::?(before|after|marker|first-line|first-letter)\b")
LENGTH = re.compile(r"^(-?\d*\.?\d+)(px|rem|em)?$")


def mask_comments(text):
    """Blank /* */ comments, keeping every newline so line numbers hold."""
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)


def style_sources(path, text):
    """Yield (css, first_line) for every stylesheet in a file."""
    if path.endswith(".vue"):
        for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, flags=re.S | re.I):
            yield m.group(1), text.count("\n", 0, m.start(1)) + 1
    else:
        yield text, 1


def length_px(token):
    """A length token in px, or None when it is not a plain length."""
    m = LENGTH.match(token.strip())
    if not m:
        return None
    value = float(m.group(1))
    unit = m.group(2) or "px"
    if unit in ("rem", "em"):
        value *= 16
    if value != 0 and not m.group(2):
        return None
    return value


def radius_px(token):
    token = token.strip()
    if not token:
        return 0.0
    if "var(" in token or token.endswith("%") or "calc(" in token:
        return LARGE
    value = length_px(token)
    return value if value is not None else 0.0


def split_top(value, sep):
    """Split on `sep` outside parentheses."""
    parts, depth, cur = [], 0, ""
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 and (ch == sep if sep != " " else ch.isspace()):
            if cur.strip():
                parts.append(cur.strip())
            cur = ""
            continue
        cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def is_neutral(colour):
    colour = colour.strip().lower()
    return (not colour) or colour in ("transparent", "none", "inherit", "initial", "unset") or "--color-border" in colour


def corner_radii(decls):
    """Map corner -> radius in px from the radius declarations of a block."""
    radii = {}
    line = None
    for prop, value, ln in decls:
        if prop == "border-radius":
            first = value.split("/")[0]
            vals = [radius_px(v) for v in split_top(first, " ")][:4] or [0.0]
            if len(vals) == 1:
                vals = vals * 4
            elif len(vals) == 2:
                vals = [vals[0], vals[1], vals[0], vals[1]]
            elif len(vals) == 3:
                vals = [vals[0], vals[1], vals[2], vals[1]]
            radii.update(dict(zip(("tl", "tr", "br", "bl"), vals)))
            line = ln
        elif prop in CORNER_PROPS:
            radii[CORNER_PROPS[prop]] = radius_px(split_top(value, " ")[0] if value.strip() else "0")
            line = ln
    return radii, line


def stripes(decls):
    """Yield (side, width, prop, line) for every one-side coloured edge."""
    by_prop = {p: v for p, v, _ in decls}
    for prop, value, ln in decls:
        if prop in SIDE_OF:
            tokens = split_top(value, " ")
            if len(tokens) == 3 and tokens[0].startswith("var("):
                continue  # the width is a variable: unknown, so not flagged
            width, colour, style = None, [], None
            for tok in tokens:
                low = tok.lower()
                if low in STYLES or low in ("none", "hidden"):
                    style = low
                elif length_px(tok) is not None:
                    width = length_px(tok)
                elif low in ("thin", "medium", "thick"):
                    width = {"thin": 1.0, "medium": 3.0, "thick": 5.0}[low]
                else:
                    colour.append(tok)
            if style in (None, "none", "hidden"):
                continue
            if width is None:
                width = 3.0  # the initial border width, medium
            colour_text = " ".join(c for c in colour if c) or by_prop.get(prop + "-color", "")
            if width > 1 and not is_neutral(colour_text):
                yield SIDE_OF[prop], width, prop, ln
        elif prop == "box-shadow":
            for shadow in split_top(value, ","):
                tokens = split_top(shadow, " ")
                if not any(t.lower() == "inset" for t in tokens):
                    continue
                lengths, colour = [], []
                for tok in tokens:
                    if tok.lower() == "inset":
                        continue
                    px = length_px(tok)
                    if px is not None and len(lengths) < 4 and not colour:
                        lengths.append(px)
                    else:
                        colour.append(tok)
                if len(lengths) < 2:
                    continue
                x, y = lengths[0], lengths[1]
                blur = lengths[2] if len(lengths) > 2 else 0
                spread = lengths[3] if len(lengths) > 3 else 0
                if blur or spread or (x and y) or not (x or y):
                    continue
                if is_neutral(" ".join(colour)) and colour:
                    continue
                if x:
                    side, width = ("left" if x > 0 else "right"), abs(x)
                else:
                    side, width = ("top" if y > 0 else "bottom"), abs(y)
                if width > 1:
                    yield side, width, "box-shadow", ln


def parse_blocks(css, first_line):
    """Return [(selector, [(prop, value, line)], first_line_of_block)]."""
    blocks = []
    stack = []  # (selector, decls) for open rule blocks; None for at-rules
    buf, buf_line = "", None
    line = first_line
    for ch in css:
        if ch == "{":
            head = " ".join(buf.split())
            parent = next((s for s in reversed(stack) if s is not None), None)
            if head.startswith("@"):
                stack.append(None)
            else:
                sel = resolve_selector(head, parent[0] if parent else None)
                entry = (sel, [], buf_line or line)
                blocks.append(entry)
                stack.append(entry)
            buf, buf_line = "", None
        elif ch == "}":
            flush_decl(buf, buf_line, stack)
            if stack:
                stack.pop()
            buf, buf_line = "", None
        elif ch == ";":
            flush_decl(buf, buf_line, stack)
            buf, buf_line = "", None
        else:
            if buf_line is None and not ch.isspace():
                buf_line = line
            buf += ch
        if ch == "\n":
            line += 1
    return blocks


def flush_decl(buf, ln, stack):
    current = next((s for s in reversed(stack) if s is not None), None)
    if current is None or ":" not in buf:
        return
    prop, value = buf.split(":", 1)
    prop = prop.strip().lower()
    if not re.match(r"^[a-z-]+$", prop):
        return
    value = re.sub(r"!important", "", value).strip()
    current[1].append((prop, value, ln))


def resolve_selector(head, parent):
    if not parent:
        return head
    out = []
    for item in head.split(","):
        item = item.strip()
        for pitem in parent.split(","):
            pitem = pitem.strip()
            out.append(item.replace("&", pitem) if "&" in item else pitem + " " + item)
    return ", ".join(out)


def last_compound_classes(selector_item):
    compound = re.split(r"[\s>+~]+", selector_item.strip())[-1]
    compound = re.split(r"::?", compound)[0]
    return re.findall(r"\.([A-Za-z0-9_-]+)", compound), compound


def check_text(path, text):
    """Return [(line, selector, message, touch_lines)] for one file."""
    findings = []
    for css, first in style_sources(path, mask_comments(text)):
        blocks = parse_blocks(css, first)
        base_radius = {}
        for sel, decls, _ in blocks:
            radii, rline = corner_radii(decls)
            if not radii:
                continue
            for item in sel.split(","):
                classes, compound = last_compound_classes(item)
                if len(classes) == 1 and compound == "." + classes[0]:
                    base_radius[classes[0]] = (radii, rline)
        for sel, decls, _ in blocks:
            radii, rline = corner_radii(decls)
            if not radii:
                for item in sel.split(","):
                    classes, _ = last_compound_classes(item)
                    if PSEUDO_ELEMENT.search(re.split(r"[\s>+~]+", item.strip())[-1]):
                        continue  # a pseudo-element is its own box, without the base's radius
                    for cls in classes:
                        base = cls.split("--")[0]
                        if base != cls and base in base_radius:
                            radii, rline = base_radius[base]
                            break
                    if radii:
                        break
            if not radii:
                continue
            for side, width, prop, ln in stripes(decls):
                radius = max(radii.get(c, 0.0) for c in CORNERS[side])
                if radius > width:
                    shown = "a variable" if radius == LARGE else "%gpx" % radius
                    findings.append((ln, sel, "%s %gpx on the %s side, under a corner radius of %s" % (prop, width, side, shown), {ln, rline}))
    return findings


def added_lines(base):
    for spec in (base + "...HEAD", base):
        p = subprocess.run(["git", "diff", "-U0", "--no-color", "--diff-filter=ACMR", spec], capture_output=True, text=True)
        if p.returncode == 0:
            return diff_lines.hunks_added_lines(p.stdout)
    raise RuntimeError("git diff against %s failed: %s" % (base, p.stderr.strip()[:300]))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    added = None
    if a.base:
        try:
            added = added_lines(a.base)
        except RuntimeError as exc:
            print("%s: could not read the diff: %s" % (TAG, exc))
            return 2
    new, inherited = [], []
    for path in a.files:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            print("%s: could not read %s: %s" % (TAG, path, exc))
            return 2
        for ln, sel, msg, touch in check_text(path, text):
            line = "  %s:%d: %s: %s" % (path, ln, sel, msg)
            touched = added is None or any(t is not None and t in added.get(path, set()) for t in touch)
            (new if touched else inherited).append(line)
    for line in new:
        print(line + " (NEW)")
    for line in inherited:
        print(line + " (INHERITED, does not count)")
    print("%s: checked %d file(s), %d curved stripe(s): %d new, %d inherited" % (TAG, len(a.files), len(new) + len(inherited), len(new), len(inherited)))
    if new:
        print("%s: FAIL: %d finding(s) draw a coloured edge on one side of a rounded element; use a straight bar that stops where the corner starts (ADR-100)" % (TAG, len(new)))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
