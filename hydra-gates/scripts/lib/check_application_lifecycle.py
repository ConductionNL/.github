#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 135 — application-lifecycle (hydra ADR-130 Decision 8).

`register()` and `boot()` run on every request, so they hold wiring only.

  register()  contains only registration calls. No container resolution
              (`->get(`, `->query(`, `\\OC::$server`, `Server::get(`), no
              config reads, no `class_exists()` / `interface_exists()`, no
              filesystem or database access.
  boot()      does no setup, provisioning, validation or import: no call to a
              method named `import*`, `initialize*`, `ensure*`, `provision*`,
              `validate*`, `backfill*` or `migrat*`.

The third ADR-130 Decision 8 check, a version key that is read and never
written, is gate-59 (unclosable-gate) and is not repeated here.

WHAT COUNTS AS THE BODY. The method itself, plus every same-class method it
calls through `$this->name(...)` or `self::name(...)` / `static::name(...)`,
followed transitively, because a `registerFoo($context)` helper runs at the
same moment as `register()`. Calls into other classes (`new FooRegistrar()`)
are not followed; that is a stated blind spot, printed on every run.

A closure is a deferred body: `registerService(X::class, function ($c) {
return new X($c->get(Y::class)); })` resolves Y when X is first asked for,
not during `register()`. Closures and arrow functions are therefore blanked
before judging, except a closure handed to `injectFn(...)`, which Nextcloud
calls immediately.

Exit codes: 0 no findings · 1 findings · 4 no Application class (extends App or
implements IBootstrap) under lib/AppInfo/ to judge.
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from source_scope import php_mask  # noqa: E402

GATE = "[gate-135] application-lifecycle"

REGISTER_RULES = (
    ("container", re.compile(r"->(?:get|query)\s*\(|\\OC::\$server\b|\bServer::get\s*\(")),
    ("config", re.compile(
        r"->(?:getAppValue|getUserValue|getSystemValue\w*|getValue(?:String|Int|Bool|Float|Array|Mixed)?)\s*\(")),
    ("class_exists", re.compile(r"\b(?:class_exists|interface_exists)\s*\(")),
    ("filesystem", re.compile(
        r"\b(?:file_get_contents|file_put_contents|file_exists|is_file|is_dir|is_readable|scandir|glob"
        r"|fopen|opendir|parse_ini_file)\s*\(")),
    ("database", re.compile(r"->(?:getQueryBuilder|executeQuery|executeStatement|prepare)\s*\(|\bIDBConnection\b")),
)
BOOT_RULE = re.compile(
    r"(?:->|::)((?:import|initiali[sz]e|ensure|provision|validate|backfill|migrat)\w*)\s*\(", re.I)

_FUNC = re.compile(r"\bfunction\s+&?\s*([A-Za-z_]\w*)\s*\(")
_CLOSURE = re.compile(r"\b(?:static\s+)?function\s*&?\s*\(")
_ARROW = re.compile(r"\b(?:static\s+)?fn\s*&?\s*\(")
_SELF_CALL = re.compile(r"(?:\$this->|\bself::|\bstatic::)([A-Za-z_]\w*)\s*\(")
_INJECT_FN = re.compile(r"injectFn\s*\(\s*(?:\w+\s*:\s*)?$")
# The class Nextcloud calls register() and boot() on.
_BOOTSTRAP = re.compile(r"\bclass\s+\w+\s+(?:extends\s+\\?(?:OCP\\AppFramework\\)?App\b[^{]*|[^{]*\bIBootstrap\b)")


def _close(mask: str, i: int) -> int:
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


def methods(mask: str) -> dict[str, tuple[int, int]]:
    """{name: (body_open, body_close)} for every method with a body."""
    out = {}
    for m in _FUNC.finditer(mask):
        p = _close(mask, m.end() - 1)
        if p < 0:
            continue
        k = p + 1
        while k < len(mask) and mask[k] not in "{;":
            k += 1
        if k >= len(mask) or mask[k] != "{":
            continue
        end = _close(mask, k)
        if end > 0:
            out.setdefault(m.group(1), (k, end))
    return out


def _blank(buf: list[str], a: int, b: int) -> None:
    for k in range(a, b):
        if buf[k] != "\n":
            buf[k] = " "


def deferred_blanked(code: str, mask: str, a: int, b: int) -> str:
    """code[a:b] with closure and arrow-function bodies blanked, offsets kept."""
    buf = list(code)
    for m in _CLOSURE.finditer(mask, a, b):
        if _INJECT_FN.search(mask[max(a, m.start() - 80):m.start()]):
            continue
        p = _close(mask, m.end() - 1)
        k = p + 1
        while 0 < k < b and mask[k] != "{":
            k += 1
        end = _close(mask, k) if 0 < k < b else -1
        if end > 0:
            _blank(buf, k + 1, end)
    for m in _ARROW.finditer(mask, a, b):
        p = _close(mask, m.end() - 1)
        if p < 0:
            continue
        depth, k = 0, p + 1
        while k < b:
            c = mask[k]
            if c in "([{":
                depth += 1
            elif c in ")]}":
                if depth == 0:
                    break
                depth -= 1
            elif c in ",;" and depth == 0:
                break
            k += 1
        _blank(buf, p + 1, k)
    return "".join(buf[a:b])


def reach(entry: str, bodies: dict, code: str, mask: str) -> list[tuple[str, int, str]]:
    """[(method, body_open, blanked body)] for entry and same-class callees."""
    out, seen, todo = [], set(), [entry]
    while todo:
        name = todo.pop(0)
        if name in seen or name not in bodies:
            continue
        seen.add(name)
        a, b = bodies[name]
        text = deferred_blanked(code, mask, a, b + 1)
        out.append((name, a, text))
        todo += [c.group(1) for c in _SELF_CALL.finditer(text)]
    return out


def judge(src: str) -> list[tuple[int, str, str]]:
    """[(line, phase, detail)] for one Application source."""
    code = php_mask(src)
    mask = php_mask(src, blank_strings=True)
    bodies = methods(mask)
    findings = []
    for name, a, text in reach("register", bodies, code, mask):
        via = "" if name == "register" else f" (in {name}(), called from register())"
        for kind, rx in REGISTER_RULES:
            for m in rx.finditer(text):
                line = code.count("\n", 0, a + m.start()) + 1
                findings.append((line, "register", f"{kind}: `{m.group(0).strip()}`{via}; register() holds registration calls only"))
    for name, a, text in reach("boot", bodies, code, mask):
        via = "" if name == "boot" else f" (in {name}(), called from boot())"
        for m in BOOT_RULE.finditer(text):
            line = code.count("\n", 0, a + m.start()) + 1
            findings.append((line, "boot", f"calls {m.group(1)}(){via}; move setup to a repair step, a TimedJob or a listener"))
    return sorted(set(findings))


def application_files(root: str) -> list[str]:
    base = os.path.join(root, "lib", "AppInfo")
    if not os.path.isdir(base):
        return []
    return sorted(f"lib/AppInfo/{fn}" for fn in os.listdir(base) if fn.endswith(".php"))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--files-from", help="file listing the lib/AppInfo/*.php paths to judge, one per line")
    args = ap.parse_args(argv)
    if args.files_from:
        with open(args.files_from, encoding="utf-8") as fh:
            files = [ln.strip() for ln in fh if ln.strip().endswith(".php")]
    else:
        files = application_files(args.root)

    judged, findings = 0, []
    for rel in files:
        try:
            with open(os.path.join(args.root, rel), encoding="utf-8", errors="replace") as fh:
                src = fh.read()
        except OSError:
            continue
        mask = php_mask(src, blank_strings=True)
        if not _BOOTSTRAP.search(mask):
            continue
        judged += 1
        findings += [(rel, *f) for f in judge(src)]

    print(f"{GATE}: blind spot: calls into other classes (registrars, static helpers) are not followed")
    if judged == 0:
        print(f"{GATE}: checked 0 Application class(es), 0 finding(s): no register() or boot() under lib/AppInfo/")
        return 4
    for rel, line, phase, detail in findings:
        print(f"  {rel}:{line} [{phase}] {detail}")
    n_reg = sum(1 for f in findings if f[2] == "register")
    print(f"{GATE}: checked {judged} Application class(es), {len(findings)} finding(s) "
          f"({n_reg} in register(), {len(findings) - n_reg} in boot())")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
