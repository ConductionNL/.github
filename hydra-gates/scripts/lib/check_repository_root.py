#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 136 — repository-root (hydra ADR-130 Decision 11).

Three checks over the files a repository tracks:

  forbidden   (blocking) at any path: `*.phar`, `composer-setup.php`, `*.log`,
              `*.result.cache`, and one-off `check_*`, `debug_*`, `find_*` and
              `cleanup_*` scripts. Investigation scripts are deleted, not moved.
  gitignore   (blocking) `.gitignore` covers vendor/, node_modules/, coverage/,
              playwright-report/, test-results/, .e2e-state/, .phpunit.cache,
              .phpunit.result.cache and .stale/.
  undeclared  (advisory) a root entry that is neither in the app template's
              root nor in the app's own allowlist.

THE TEMPLATE ROOT is `ConductionNL/nextcloud-app-template` at `development`,
read 2026-12-01 and pinned below. When the template's root changes, this list
changes in the same PR as the template.

THE ALLOWLIST lives in the app's architecture record: a fenced code block with
the info string `repository-root` in any `openspec/architecture/*.md`, one
root entry per line, `#` for comments:

    ```repository-root
    CHANGELOG.md        # the release step writes it
    docker/
    ```

COVERAGE OF A .gitignore LINE is read the way git reads it for a root path: a
non-negated pattern without an inner `/` (or anchored with a leading `/`)
whose glob matches the entry name. `tests/coverage/` does not cover the root
`coverage/`.

Exit codes: 0 no findings · 1 findings (the census line says which kind) ·
4 nothing tracked to judge.
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import subprocess
import sys

GATE = "[gate-136] repository-root"

TEMPLATE_ROOT = frozenset((
    ".claude", ".coverage-baseline", ".editorconfig", ".git-blame-ignore-revs", ".gitattributes", ".githooks",
    ".github", ".gitignore", ".license-overrides.json", ".npmrc", ".nvmrc", ".php-cs-fixer.dist.php",
    ".prettierignore", ".vscode", "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "LICENSE", "Makefile", "README.md",
    "REUSE.toml", "SECURITY.md", "SUPPORT.md", "appinfo", "composer.json", "composer.lock", "docs",
    "eslint.config.mjs", "img", "l10n", "lib", "openspec", "package-lock.json", "package.json", "phpcs.xml",
    "phpmd.xml", "phpstan-baseline.neon", "phpstan-bootstrap.php", "phpstan.neon", "phpunit-unit.xml", "phpunit.xml",
    "playwright.config.ts", "project.md", "psalm-baseline.xml", "psalm.xml", "publiccode.yml", "scripts", "src",
    "stylelint.config.js", "templates", "tests", "webpack.config.js",
))

GITIGNORE_REQUIRED = ("vendor/", "node_modules/", "coverage/", "playwright-report/", "test-results/",
                      ".e2e-state/", ".phpunit.cache", ".phpunit.result.cache", ".stale/")

SCRIPT_EXT = (".php", ".sh", ".bash", ".py", ".js", ".mjs", ".cjs", ".ts")
_ONE_OFF = re.compile(r"^(?:check|debug|find|cleanup)_")
SKIP_DIRS = {".git", "vendor", "node_modules"}


def forbidden_reason(path: str) -> str | None:
    """Why a tracked path is forbidden, or None."""
    name = path.rsplit("/", 1)[-1]
    if name.endswith(".phar"):
        return "a committed PHP archive (*.phar)"
    if name == "composer-setup.php":
        return "the composer installer (composer-setup.php)"
    if name.endswith(".log"):
        return "a log file (*.log)"
    if name.endswith(".result.cache"):
        return "a tool result cache (*.result.cache)"
    if _ONE_OFF.match(name) and name.endswith(SCRIPT_EXT):
        return "a one-off investigation script (check_*, debug_*, find_*, cleanup_*)"
    return None


def gitignore_covers(lines: list[str], required: str) -> bool:
    name = required.rstrip("/")
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith(("#", "!")):
            continue
        line = line.split(" #", 1)[0].strip()
        if line.startswith("**/"):
            line = line[3:]
        line = line.lstrip("/")
        for tail in ("/**", "/*", "/"):
            if line.endswith(tail):
                line = line[: -len(tail)]
                break
        if "/" in line:
            continue
        if fnmatch.fnmatchcase(name, line):
            return True
    return False


def allowlist(root: str) -> set[str]:
    out = set()
    base = os.path.join(root, "openspec", "architecture")
    if not os.path.isdir(base):
        return out
    for fn in sorted(os.listdir(base)):
        if not fn.endswith(".md"):
            continue
        try:
            with open(os.path.join(base, fn), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        for block in re.findall(r"^```repository-root[ \t]*\n(.*?)^```", text, re.M | re.S):
            for line in block.splitlines():
                entry = line.split("#", 1)[0].strip().rstrip("/")
                if entry:
                    out.add(entry)
    return out


def tracked_files(root: str) -> list[str]:
    """Tracked paths when root is a git work tree's top, else every file on disk."""
    try:
        top = subprocess.run(["git", "-C", root, "rev-parse", "--show-toplevel"], capture_output=True,
                             text=True, check=False).stdout.strip()
    except OSError:
        top = ""
    if top and os.path.realpath(top) == os.path.realpath(root):
        out = subprocess.run(["git", "-C", root, "ls-files", "-z"], capture_output=True, text=True, check=False)
        return sorted(p for p in out.stdout.split("\0") if p)
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in filenames:
            files.append(os.path.relpath(os.path.join(dirpath, fn), root).replace(os.sep, "/"))
    return sorted(files)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--files-from", help="file listing the tracked paths, one per line")
    args = ap.parse_args(argv)
    if args.files_from:
        with open(args.files_from, encoding="utf-8") as fh:
            files = sorted({ln.strip().removeprefix("./") for ln in fh if ln.strip()})
    else:
        files = tracked_files(args.root)
    files = [f for f in files if not any(p in SKIP_DIRS for p in f.split("/")[:-1])]
    if not files:
        print(f"{GATE}: checked 0 tracked file(s), 0 blocking finding(s), 0 undeclared root entr(y/ies): "
              "nothing is tracked here")
        return 4

    forbidden = [(f, r) for f in files if (r := forbidden_reason(f))]
    try:
        with open(os.path.join(args.root, ".gitignore"), encoding="utf-8", errors="replace") as fh:
            ignore_lines = fh.read().splitlines()
    except OSError:
        ignore_lines = []
    missing = [r for r in GITIGNORE_REQUIRED if not gitignore_covers(ignore_lines, r)]
    declared = allowlist(args.root)
    forbidden_paths = {f for f, _ in forbidden}
    roots = sorted({f.split("/", 1)[0] for f in files})
    undeclared = [e for e in roots
                  if e not in TEMPLATE_ROOT and e not in declared and e not in forbidden_paths]

    for path, why in forbidden:
        print(f"  {path} [forbidden] {why}; delete it")
    for entry in missing:
        print(f"  .gitignore [gitignore] does not cover {entry}")
    for entry in undeclared:
        print(f"  {entry} [undeclared] is not in the template root and not in this app's repository-root allowlist")
    hard = len(forbidden) + len(missing)
    print(f"{GATE}: checked {len(files)} tracked file(s), {len(roots)} root entr(y/ies) "
          f"({len(declared)} declared in openspec/architecture): {hard} blocking finding(s) "
          f"({len(forbidden)} forbidden file(s), {len(missing)} missing .gitignore line(s)), "
          f"{len(undeclared)} undeclared root entr(y/ies)")
    return 1 if hard or undeclared else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
