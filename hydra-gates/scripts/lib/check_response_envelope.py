#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 134 — response-envelope-consistency (hydra ADR-130 Decision 6).

One response shape for an app's own JSON endpoints:

  * success (2xx): the resource, an operation report or a list, returned flat.
    No `{message, data}` wrapper and no `message` field.
  * error (4xx, 5xx): `{message, error?}`. `message` is always present; the
    optional `error` is a slug. No nested `data.error`.

`OCSController` endpoints follow the OCS envelope and are not judged.

WHAT IT READS. Every `new JSONResponse(...)` and `new DataResponse(...)` in a
controller file whose first argument is an array literal. A response built
from a variable (`new JSONResponse($result)`) cannot be judged by reading the
call, so it is counted apart and never reported. The status comes from the
second argument (positional or `status:`): an integer literal or an
`Http::STATUS_*` constant. No second argument means 200. Any other expression
leaves the status unknown, and the status-dependent rules then stay silent.

FINDINGS, one per response:
  wrapper          the array carries both `message` and `data` at top level
  success-message  a 2xx array carries `message`
  error-no-message a 4xx/5xx array has no `message`
  nested-error     `data` holds an array with an `error` key

The terminal line always prints the shape census, so an app whose controllers
disagree with each other is visible on a passing run too.

Exit codes: 0 no findings · 1 findings · 4 no controller file to judge.
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from source_scope import php_mask  # noqa: E402

GATE = "[gate-134] response-envelope-consistency"

SKIP_DIRS = {"vendor", "node_modules", ".git", "build", "dist", "custom_apps", "tests"}

# OCP\AppFramework\Http status constants seen in the fleet, plus their
# neighbours. A constant missing here leaves the status unknown, never wrong.
HTTP_STATUS = {
    "CONTINUE": 100, "OK": 200, "CREATED": 201, "ACCEPTED": 202,
    "NON_AUTHORATIVE_INFORMATION": 203, "NO_CONTENT": 204, "RESET_CONTENT": 205,
    "PARTIAL_CONTENT": 206, "MULTI_STATUS": 207, "MULTIPLE_CHOICES": 300,
    "MOVED_PERMANENTLY": 301, "FOUND": 302, "SEE_OTHER": 303, "NOT_MODIFIED": 304,
    "TEMPORARY_REDIRECT": 307, "BAD_REQUEST": 400, "UNAUTHORIZED": 401,
    "PAYMENT_REQUIRED": 402, "FORBIDDEN": 403, "NOT_FOUND": 404,
    "METHOD_NOT_ALLOWED": 405, "NOT_ACCEPTABLE": 406, "REQUEST_TIMEOUT": 408,
    "CONFLICT": 409, "GONE": 410, "LENGTH_REQUIRED": 411, "PRECONDITION_FAILED": 412,
    "REQUEST_ENTITY_TOO_LARGE": 413, "REQUEST_URI_TOO_LONG": 414,
    "UNSUPPORTED_MEDIA_TYPE": 415, "UNPROCESSABLE_ENTITY": 422, "LOCKED": 423,
    "FAILED_DEPENDENCY": 424, "PRECONDITION_REQUIRED": 428, "TOO_MANY_REQUESTS": 429,
    "INTERNAL_SERVER_ERROR": 500, "NOT_IMPLEMENTED": 501, "BAD_GATEWAY": 502,
    "SERVICE_UNAVAILABLE": 503, "GATEWAY_TIMEOUT": 504, "INSUFFICIENT_STORAGE": 507,
}

_NEW_RESPONSE = re.compile(r"\bnew\s+\\?(?:OCP\\AppFramework\\Http\\)?(JSONResponse|DataResponse)\s*\(")
_OCS = re.compile(r"\bclass\s+\w+\s+extends\s+\\?(?:OCP\\AppFramework\\)?OCSController\b")
_KEY = re.compile(r"""(['"])([A-Za-z_][\w-]*)\1\s*=>""")
_NAMED = re.compile(r"^\s*([A-Za-z_]\w*)\s*:(?!:)")


def _close(mask: str, i: int) -> int:
    """Index of the bracket closing the one opened at *i* (on a string-blanked mask)."""
    pairs = {"(": ")", "[": "]", "{": "}"}
    stack = []
    for k in range(i, len(mask)):
        c = mask[k]
        if c in pairs:
            stack.append(pairs[c])
        elif c in ")]}":
            if not stack or stack.pop() != c:
                return -1
            if not stack:
                return k
    return -1


def _split_args(mask: str, start: int, end: int) -> list[tuple[int, int]]:
    """Top-level comma-separated spans of mask[start:end]."""
    spans, depth, a = [], 0, start
    for k in range(start, end):
        c = mask[k]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            spans.append((a, k))
            a = k + 1
    if mask[a:end].strip():
        spans.append((a, end))
    return spans


def _strip_named(code: str, mask: str, span: tuple[int, int]) -> tuple[str | None, int, int]:
    a, b = span
    m = _NAMED.match(mask[a:b])
    if m:
        return m.group(1), a + m.end(), b
    return None, a, b


def _status(expr: str) -> int | None:
    expr = expr.strip()
    if re.fullmatch(r"\d{3}", expr):
        return int(expr)
    m = re.fullmatch(r"\\?(?:OCP\\AppFramework\\)?Http::STATUS_([A-Z_]+)", expr)
    if m:
        return HTTP_STATUS.get(m.group(1))
    return None


def _array_bounds(mask: str, a: int, b: int) -> tuple[int, int] | None:
    """(open, close) of an array literal filling mask[a:b], else None."""
    text = mask[a:b]
    lead = len(text) - len(text.lstrip())
    i = a + lead
    if mask.startswith("[", i):
        j = _close(mask, i)
    elif re.match(r"array\s*\(", mask[i:]):
        i = mask.index("(", i)
        j = _close(mask, i)
    else:
        return None
    if j < 0 or mask[j + 1:b].strip():
        return None
    return i, j


def _keys_at_depth(code: str, mask: str, open_i: int, close_i: int) -> dict[str, int]:
    """{key: offset after `=>`} for keys at the top level of the array."""
    keys = {}
    depth = 0
    k = open_i + 1
    while k < close_i:
        c = mask[k]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif depth == 0 and c in "'\"":
            m = _KEY.match(code, k)
            if m:
                keys.setdefault(m.group(2), m.end())
                k = m.end()
                continue
        k += 1
    return keys


def judge(code: str) -> tuple[list[tuple[int, str, str]], dict[str, int]]:
    """(findings as (line, kind, detail), census) for one controller source."""
    census = {"judged": 0, "unjudged": 0, "flat_success": 0, "error_shaped": 0}
    findings: list[tuple[int, str, str]] = []
    code = php_mask(code)
    mask = php_mask(code, blank_strings=True)
    for m in _NEW_RESPONSE.finditer(mask):
        open_p = m.end() - 1
        close_p = _close(mask, open_p)
        if close_p < 0:
            continue
        line = code.count("\n", 0, m.start()) + 1
        args = _split_args(mask, open_p + 1, close_p)
        data_span, status_expr = None, None
        for idx, span in enumerate(args):
            name, a, b = _strip_named(code, mask, span)
            if name in (None, "data") and data_span is None and (name == "data" or idx == 0):
                data_span = (a, b)
            elif name in ("status", "statusCode") or (name is None and idx == 1):
                status_expr = code[a:b]
        bounds = _array_bounds(mask, *data_span) if data_span else None
        if bounds is None:
            census["unjudged"] += 1
            continue
        census["judged"] += 1
        status = 200 if status_expr is None else _status(status_expr)
        keys = _keys_at_depth(code, mask, *bounds)
        kinds = []
        if "message" in keys and "data" in keys:
            kinds.append(("wrapper", "returns the {message, data} wrapper; return the payload flat"))
        elif status is not None and 200 <= status < 300 and "message" in keys:
            kinds.append(("success-message", f"a {status} response carries a `message` field; success is returned flat"))
        if status is not None and status >= 400 and "message" not in keys:
            kinds.append(("error-no-message", f"a {status} response has no `message`; errors are {{message, error?}}"))
        if "data" in keys:
            inner = _array_bounds(mask, keys["data"], _value_end(mask, keys["data"], bounds[1]))
            if inner and "error" in _keys_at_depth(code, mask, *inner):
                kinds.append(("nested-error", "nests the error under `data.error`; put `message` and `error` at top level"))
        if not kinds:
            if status is not None and status >= 400:
                census["error_shaped"] += 1
            else:
                census["flat_success"] += 1
        for kind, detail in kinds:
            findings.append((line, kind, f"new {m.group(1)}(...) {detail}"))
    return findings, census


def _value_end(mask: str, a: int, limit: int) -> int:
    depth = 0
    for k in range(a, limit):
        c = mask[k]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            return k
    return limit


def controller_files(root: str) -> list[str]:
    out = []
    lib = os.path.join(root, "lib")
    for dirpath, dirnames, filenames in os.walk(lib):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        rel_dir = os.path.relpath(dirpath, root).replace(os.sep, "/")
        # lib/Controller/** and an area's lib/<Area>/Controller/**.
        if "Controller" not in rel_dir.split("/")[1:3]:
            continue
        for fn in sorted(filenames):
            if fn.endswith(".php"):
                out.append(f"{rel_dir}/{fn}")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--files-from", help="file listing the controller paths to judge, one per line")
    args = ap.parse_args(argv)
    root = args.root
    if args.files_from:
        with open(args.files_from, encoding="utf-8") as fh:
            files = [ln.strip() for ln in fh if ln.strip().endswith(".php")]
    else:
        files = controller_files(root)

    judged_files = 0
    findings = []
    total = {"judged": 0, "unjudged": 0, "flat_success": 0, "error_shaped": 0}
    for rel in files:
        try:
            with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
                src = fh.read()
        except OSError:
            continue
        if _OCS.search(php_mask(src, blank_strings=True)):
            continue
        judged_files += 1
        found, census = judge(src)
        for key, val in census.items():
            total[key] += val
        findings += [(rel, *f) for f in found]

    if judged_files == 0:
        print(f"{GATE}: checked 0 controller file(s), 0 finding(s): no non-OCS controller under lib/ to judge")
        return 4
    for rel, line, kind, detail in findings:
        print(f"  {rel}:{line} [{kind}] {detail}")
    by_kind = {}
    for f in findings:
        by_kind[f[2]] = by_kind.get(f[2], 0) + 1
    kinds = ", ".join(f"{k} {v}" for k, v in sorted(by_kind.items())) or "none"
    print(f"{GATE}: shapes: {total['flat_success']} flat success, {total['error_shaped']} "
          f"{{message, error?}} error, {len(findings)} off-shape ({kinds}); "
          f"{total['unjudged']} response(s) built from an expression, not judged")
    print(f"{GATE}: checked {judged_files} controller file(s), {total['judged']} response literal(s), "
          f"{len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
