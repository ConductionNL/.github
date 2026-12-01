#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Controller methods with their posture, their HTTP verbs and their bodies.

Shared by the ADR-132 write-path gates (gate-9's missing action gate,
csrf-on-writes, foreign-actor-create, write-path-symmetry). Each of them asks
the same three questions about a routed controller method:

* which HTTP verbs reach it (``appinfo/routes.php``, ``appinfo/routes/*.php``,
  ``resources``, and the ``#[ApiRoute]`` / ``#[FrontpageRoute]`` / ``#[Route]``
  attributes);
* which posture its head declares (``#[NoAdminRequired]``, ``@PublicPage``,
  ``#[NoCSRFRequired]``, ``#[AuthorizedAdminSetting(...)]``, in attribute or
  docblock form);
* what its body, and the bodies of the same-class helpers it calls one frame
  down, contain as CODE (comments blanked, strings kept).

A write is a method reached by POST, PUT, PATCH or DELETE. A method no route
names is not judged: gate-14 (route-reachability) owns unrouted methods.
"""
from __future__ import annotations

import glob
import os
import re
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from source_scope import php_mask  # noqa: E402

WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

# Nextcloud's implicit verbs for a `resources` entry.
_RESOURCE_VERBS = {
    "index": "GET", "show": "GET", "create": "POST", "update": "PUT", "destroy": "DELETE",
}

_ROUTE_NAME_RE = re.compile(r"""['"]name['"]\s*=>\s*['"](?P<ctrl>[\w.]+)#(?P<action>\w+)['"]""")
_ROUTE_VERB_RE = re.compile(r"""['"]verb['"]\s*=>\s*['"](?P<verb>[A-Za-z]+)['"]""")
_RESOURCES_RE = re.compile(r"""['"]resources['"]\s*=>\s*\[""")
_RESOURCE_KEY_RE = re.compile(r"""['"](?P<name>[\w.]+)['"]\s*=>\s*\[""")

_CLASS_RE = re.compile(r"^\s*(?:(?:final|abstract|readonly)\s+)*class\s+(?P<name>\w+)", re.M)
_FUNC_RE = re.compile(
    r"^(?P<indent>[ \t]*)(?P<mods>(?:(?:public|protected|private|static|final|abstract)\s+)*)"
    r"function\s+&?\s*(?P<name>\w+)\s*\(",
    re.M,
)
_ATTR_ROUTE_VERB_RE = re.compile(
    r"#\[\s*(?:\\?[\w\\]*\\)?(?:ApiRoute|FrontpageRoute|Route)\s*\((?P<args>[^\]]*)\)",
)
_ATTR_VERB_ARG_RE = re.compile(r"""verb\s*:\s*['"](?P<verb>[A-Za-z]+)['"]""")


def _camel(name: str) -> str:
    parts = re.split(r"[_.]", name)
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:])


def controller_class(route_ctrl: str) -> str:
    """`foo_bar` -> `FooBarController`, the way Nextcloud resolves a route name."""
    c = _camel(route_ctrl)
    return c[:1].upper() + c[1:] + "Controller"


def _enclosing_brackets(text: str, pos: int) -> tuple[int, int] | None:
    """The innermost `[ ... ]` span around *pos* in comment-masked *text*."""
    depth = 0
    i = pos
    while i >= 0:
        c = text[i]
        if c == "]":
            depth += 1
        elif c == "[":
            if depth == 0:
                break
            depth -= 1
        i -= 1
    if i < 0:
        return None
    end = _matching(text, i, "[", "]")
    return (i, end) if end is not None else None


def _matching(text: str, open_pos: int, op: str, cl: str) -> int | None:
    depth = 0
    in_str = None
    i = open_pos
    n = len(text)
    while i < n:
        c = text[i]
        if in_str:
            if c == "\\":
                i += 2
                continue
            if c == in_str:
                in_str = None
        elif c in ("'", '"'):
            in_str = c
        elif c == op:
            depth += 1
        elif c == cl:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return None


def route_files(app_root: str) -> list[str]:
    out = []
    main = os.path.join(app_root, "appinfo", "routes.php")
    if os.path.isfile(main):
        out.append(main)
    out.extend(sorted(glob.glob(os.path.join(app_root, "appinfo", "routes", "*.php"))))
    return out


def route_verbs(app_root: str) -> dict[tuple[str, str], set[str]]:
    """{(ControllerClass, method-lowercase): {verbs}} from the app's route files."""
    verbs: dict[tuple[str, str], set[str]] = {}
    for path in route_files(app_root):
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = php_mask(fh.read())
        except OSError:
            continue
        for m in _ROUTE_NAME_RE.finditer(text):
            span = _enclosing_brackets(text, m.start())
            entry = text[span[0]:span[1] + 1] if span else text[m.start():m.end()]
            vm = _ROUTE_VERB_RE.search(entry)
            verb = vm.group("verb").upper() if vm else "GET"
            key = (controller_class(m.group("ctrl")), _camel(m.group("action")).lower())
            verbs.setdefault(key, set()).add(verb)
        for rm in _RESOURCES_RE.finditer(text):
            open_pos = rm.end() - 1
            close = _matching(text, open_pos, "[", "]")
            if close is None:
                continue
            block = text[open_pos + 1:close]
            depth = 0
            for km in _RESOURCE_KEY_RE.finditer(block):
                # Only the resource names at the top level of the block.
                depth = block[:km.start()].count("[") - block[:km.start()].count("]")
                if depth != 0:
                    continue
                cls = controller_class(km.group("name"))
                for action, verb in _RESOURCE_VERBS.items():
                    verbs.setdefault((cls, action), set()).add(verb)
    return verbs


@dataclass
class Method:
    name: str
    line: int
    visibility: str
    head: str            # raw attributes, docblock and comments above the signature
    params: str          # raw parameter list
    body: str            # code mask of the body: comments blanked, strings kept
    raw_body: str
    body_start: int = 0  # offset of the body's `{` in the source
    body_end: int = 0    # offset just past the body's `}`
    attr_verbs: set[str] = field(default_factory=set)

    def has(self, marker: str) -> bool:
        return has_marker(self.head, marker)


def has_marker(head: str, marker: str) -> bool:
    """Whether *head* declares *marker* as an attribute or a docblock tag.

    Attributes are read from the head with comments blanked, so `#[PublicPage]`
    quoted in docblock prose is not a declaration. Tags are read only at the
    start of a docblock line.
    """
    for am in re.finditer(r"#\[(?P<inner>[^\]]*)\]?", php_mask(head)):
        for part in re.split(r",(?![^()]*\))", am.group("inner")):
            name = part.strip().split("(", 1)[0].strip().rsplit("\\", 1)[-1]
            if name == marker:
                return True
    return re.search(rf"^\s*\*?\s*@{re.escape(marker)}\b", head, re.M) is not None


def _head_before(structure: str, src: str, pos: int) -> str:
    """The raw text between the previous statement or member and *pos*.

    Comments and strings are blank in *structure*, so the last `;`, `{` or `}`
    before *pos* is the end of whatever precedes this member, and everything
    after it is the member's attributes and docblock.
    """
    i = pos - 1
    while i >= 0 and structure[i] not in ";{}":
        i -= 1
    return src[i + 1:pos]


def class_name(src: str) -> str | None:
    m = _CLASS_RE.search(php_mask(src, blank_strings=True))
    return m.group("name") if m else None


def methods(src: str) -> list[Method]:
    """Every method declared in *src* that has a body, in source order."""
    code = php_mask(src)
    structure = php_mask(src, blank_strings=True)
    out: list[Method] = []
    for m in _FUNC_RE.finditer(structure):
        if "abstract" in m.group("mods"):
            continue
        open_paren = m.end() - 1
        close_paren = _matching(structure, open_paren, "(", ")")
        if close_paren is None:
            continue
        j = close_paren + 1
        while j < len(structure) and structure[j] not in "{;":
            j += 1
        if j >= len(structure) or structure[j] != "{":
            continue
        end = _matching(structure, j, "{", "}")
        if end is None:
            continue
        line_no = src.count("\n", 0, m.start("name")) + 1
        mods = m.group("mods")
        vis = "private" if "private" in mods else "protected" if "protected" in mods else "public"
        head = _head_before(structure, src, m.start("mods"))
        meth = Method(
            name=m.group("name"),
            line=line_no,
            visibility=vis,
            head=head,
            params=src[open_paren + 1:close_paren],
            body=code[j:end + 1],
            raw_body=src[j:end + 1],
            body_start=j,
            body_end=end + 1,
        )
        for am in _ATTR_ROUTE_VERB_RE.finditer(head):
            vm = _ATTR_VERB_ARG_RE.search(am.group("args"))
            meth.attr_verbs.add(vm.group("verb").upper() if vm else "GET")
        out.append(meth)
    return out


_SIBLING_CALL_RE = re.compile(r"(?:\$this\s*->|self\s*::|static\s*::)\s*(?P<name>\w+)\s*\(")


def surface(meth: Method, by_name: dict[str, Method]) -> str:
    """The method's code plus the code of the same-class methods it calls, one frame down."""
    parts = [meth.body]
    seen = {meth.name}
    for call in _SIBLING_CALL_RE.finditer(meth.body):
        name = call.group("name")
        if name in seen:
            continue
        seen.add(name)
        helper = by_name.get(name)
        if helper is not None:
            parts.append(helper.body)
    return "\n".join(parts)


def verbs_for(meth: Method, cls: str | None, routes: dict[tuple[str, str], set[str]]) -> set[str]:
    verbs = set(meth.attr_verbs)
    if cls:
        verbs |= routes.get((cls, meth.name.lower()), set())
    return verbs


def is_write(verbs: set[str]) -> bool:
    return bool(verbs & WRITE_VERBS)


def routed_methods(path: str, routes: dict[tuple[str, str], set[str]]):
    """(class, [(Method, verbs)], {name: Method}) for the public routed methods of one file."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            src = fh.read()
    except OSError:
        return None, [], {}
    cls = class_name(src)
    all_methods = methods(src)
    by_name = {m.name: m for m in all_methods}
    routed = []
    for meth in all_methods:
        if meth.visibility != "public" or meth.name.startswith("__"):
            continue
        verbs = verbs_for(meth, cls, routes)
        if verbs:
            routed.append((meth, verbs))
    return cls, routed, by_name


def non_admin(meth: Method) -> bool:
    """Reachable by a non-admin: `#[NoAdminRequired]` or `#[PublicPage]`."""
    return meth.has("NoAdminRequired") or meth.has("PublicPage")
