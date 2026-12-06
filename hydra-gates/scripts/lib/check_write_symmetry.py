#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate-141 write-path-symmetry — sibling writes on one resource guard alike.

ADR-132 Decision 4, "write symmetry". If one mutating method on a resource
applies a field allow-list or a role gate, every sibling mutating method on
that resource applies an equivalent guard. The defect this catches is the
classic one: `update()` was hardened, `patch()` or `bulkUpdate()` was added
later and was not, and the second door stays open.

A resource is one controller class. Its mutating methods are the public
methods reached by POST, PUT, PATCH or DELETE that a non-admin can reach
(`#[NoAdminRequired]` or `#[PublicPage]`); an admin-only sibling is guarded by
its posture and is not compared. A method is guarded when its code, or the
code of a same-class helper it calls one frame down (comments blanked), holds:

* a role gate: `requireAction()`, `authorize*()`, `isAdmin*()`,
  `requireAdmin()`, `hasRole*()`, `isInGroup()`, `requireRole*()`,
  `can<Verb>()`, `assert*(Access|Permission|Role|Owner|Can)*()`;
* a field allow-list: `array_intersect_key()`, or a constant, property or
  variable named `allowed*`, `editable*` or `writable*`.

When at least one mutating method of a class is guarded, each unguarded
sibling is a finding, unless its docblock carries
`@write-symmetry exclude <reason>` with a non-empty reason.

Usage::

    check_write_symmetry.py <app-root> <php-file> [<php-file> ...]

Prints one finding per line, then `# checked <n> non-admin write(s) in <m>
file(s): <k> finding(s)`. Exits 0 when it ran.
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controller_routes  # noqa: E402

_ROLE_GATE_RE = re.compile(
    r"\brequireAction\s*\(|\bauthorize\w*\s*\(|\bisAdmin\w*\s*\(|\brequireAdmin\s*\(|"
    r"\bhasRole\w*\s*\(|\bisInGroup\s*\(|\brequireRole\w*\s*\(|(?:->|::)\s*can[A-Z]\w*\s*\(|"
    r"\bassert\w*(?:Access|Permission|Role|Owner|Can|Allowed|May)\w*\s*\(",
)
_ALLOW_LIST_RE = re.compile(
    r"\barray_intersect_key\s*\(|"
    r"\b(?:ALLOWED|EDITABLE|WRITABLE|UPDATABLE|MUTABLE)_\w+|"
    r"(?:\$|->|::)(?:allowed|editable|writable|updatable|mutable)[A-Z_]\w*",
)
_EXCLUDE_RE = re.compile(r"@write-symmetry[ \t]+exclude[ \t]+\S")


def _guard(code: str) -> str | None:
    m = _ROLE_GATE_RE.search(code) or _ALLOW_LIST_RE.search(code)
    return re.sub(r"\s+", "", m.group(0)) if m else None


def scan(app_root: str, files: list[str]) -> tuple[int, int, int]:
    routes = controller_routes.route_verbs(app_root)
    checked = findings = 0
    for path in files:
        cls, routed, by_name = controller_routes.routed_methods(path, routes)
        writes = []
        for meth, verbs in routed:
            if controller_routes.is_write(verbs) and controller_routes.non_admin(meth):
                writes.append((meth, _guard(controller_routes.surface(meth, by_name))))
        checked += len(writes)
        guarded = [(m, g) for m, g in writes if g]
        if not guarded:
            continue
        ref, how = guarded[0]
        for meth, g in writes:
            if g or _EXCLUDE_RE.search(meth.head):
                continue
            print(
                f"{path}:{meth.line} method={meth.name} rule=write-path-asymmetry — "
                f"{cls}::{ref.name}() guards its write with {how}, but its sibling write "
                f"{meth.name}() has no role gate and no field allow-list. Apply an "
                f"equivalent guard, or say why not with `@write-symmetry exclude <reason>` "
                f"in its docblock (ADR-132 Decision 4)."
            )
            findings += 1
    return checked, len(files), findings


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: check_write_symmetry.py <app-root> <php-file>...", file=sys.stderr)
        return 2
    checked, nfiles, findings = scan(argv[1], argv[2:])
    print(f"# checked {checked} non-admin write(s) in {nfiles} file(s): {findings} finding(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
