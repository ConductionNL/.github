#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate-142 rbac-bypass-inventory — every RBAC or multitenancy bypass says why.

ADR-132 Decision 4, "RBAC bypass is inventoried". `_rbac: false` or
`_multitenancy: false` switches OpenRegister's access checks off for one call.
That is sometimes right (a migration, a repair step, a background job, an
admin-only method), and it is always worth knowing where it happens. Outside
those places the call carries `// rbac-bypass: <reason>` on the same or the
previous line, or on the line above the statement the bypass sits in, so one
comment above a multi-line call covers its `_rbac: false` and
`_multitenancy: false` pair.

What counts as a bypass, read from CODE (comments and docblocks blanked):

    _rbac: false            _multitenancy: false         named arguments
    '_rbac' => false        '_multitenancy' => false     config arrays
    rbac: false             'rbac' => false              an app wrapper that
    multitenancy: false     'multitenancy' => false      forwards the bypass

Where it is allowed without a reason:

* files under `lib/Migration/`, `lib/Repair/` or `lib/BackgroundJob/`;
* a controller method that is admin-gated: `#[AuthorizedAdminSetting]`, no
  `#[NoAdminRequired]` / `#[PublicPage]` / `#[SubAdminRequired]` at all
  (Nextcloud's admin default), or a body that calls `requireAdmin()`.

Output: one finding per unannotated bypass, then one `REPORT` line per
annotated bypass (the inventory, with its reason), then
`# checked <n> PHP file(s): <b> bypass(es), <a> annotated, <x> allowed by place, <k> finding(s)`.
Exits 0 when it ran.

Usage::

    check_rbac_bypass.py <php-file> [<php-file> ...]
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controller_routes  # noqa: E402
from source_scope import php_mask  # noqa: E402

_BYPASS_RE = re.compile(
    r"(?:['\"](?P<k1>_?(?:rbac|multitenancy))['\"]\s*=>|(?<![\w$>:])(?P<k2>_?(?:rbac|multitenancy))\s*:(?!:))"
    r"\s*false\b",
    re.IGNORECASE,
)
_REASON_RE = re.compile(r"rbac-bypass:\s*(?P<reason>\S.*?)\s*(?:\*/)?\s*$")
_ALLOWED_DIRS = ("lib/Migration/", "lib/Repair/", "lib/BackgroundJob/")


def _allowed_place(path: str) -> bool:
    norm = path.replace(os.sep, "/")
    return any(f"/{d}" in f"/{norm}" for d in _ALLOWED_DIRS)


def _admin_gated(meth: controller_routes.Method) -> bool:
    if meth.has("AuthorizedAdminSetting"):
        return True
    if re.search(r"\brequireAdmin\s*\(", meth.body):
        return True
    if meth.visibility != "public":
        return False
    return not (meth.has("NoAdminRequired") or meth.has("PublicPage") or meth.has("SubAdminRequired"))


def _enclosing(methods: list, pos: int):
    """The innermost method whose body holds offset *pos*."""
    best = None
    for meth in methods:
        if meth.body_start <= pos < meth.body_end:
            if best is None or meth.body_start > best.body_start:
                best = meth
    return best


def scan(files: list[str]) -> tuple[int, int, int, int, int]:
    total = annotated = by_place = findings = 0
    reports = []
    for path in files:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                src = fh.read()
        except OSError:
            continue
        code = php_mask(src)
        structure = php_mask(src, blank_strings=True)
        hits = list(_BYPASS_RE.finditer(code))
        if not hits:
            continue
        lines = src.split("\n")
        is_controller = "/Controller/" in "/" + path.replace(os.sep, "/") or path.endswith("Controller.php")
        methods = controller_routes.methods(src) if is_controller else []
        for m in hits:
            total += 1
            line_no = src.count("\n", 0, m.start()) + 1
            key = m.group("k1") or m.group("k2")
            reason = None
            stmt = m.start() - 1
            while stmt >= 0 and structure[stmt] not in ";{}":
                stmt -= 1
            first = stmt + 1
            while first < m.start() and structure[first].isspace():
                first += 1
            stmt_line = src.count("\n", 0, first) + 1
            for ln in sorted({line_no, line_no - 1, stmt_line, stmt_line - 1}, reverse=True):
                if 1 <= ln <= len(lines):
                    rm = _REASON_RE.search(lines[ln - 1])
                    if rm:
                        reason = rm.group("reason")
                        break
            if reason:
                annotated += 1
                reports.append(f"REPORT {path}:{line_no} {key}: false — rbac-bypass: {reason}")
                continue
            if _allowed_place(path):
                by_place += 1
                continue
            meth = _enclosing(methods, m.start())
            if meth is not None and _admin_gated(meth):
                by_place += 1
                continue
            where = f" in {meth.name}()" if meth is not None else ""
            print(
                f"{path}:{line_no} key={key} rule=rbac-bypass-without-reason — "
                f"`{key}: false`{where} switches OpenRegister's access checks off outside "
                f"lib/Migration/, lib/Repair/, lib/BackgroundJob/ and admin-gated methods, "
                f"and no `// rbac-bypass: <reason>` sits on this or the previous line. Say "
                f"why the caller may see past RBAC here, or keep the check on (ADR-132 "
                f"Decision 4)."
            )
            findings += 1
    for line in reports:
        print(line)
    return len(files), total, annotated, by_place, findings


def main(argv: list[str]) -> int:
    nfiles, total, annotated, by_place, findings = scan(argv[1:])
    print(
        f"# checked {nfiles} PHP file(s): {total} bypass(es), {annotated} annotated, "
        f"{by_place} allowed by place, {findings} finding(s)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
