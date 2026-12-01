#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""
Gate 145: i18n-dutch-key.

ADR-137 Decision 7: every translation key is English. `l10n/en.json` is the
identity-mapped source and Dutch lives in `l10n/nl.json`. A Dutch string used
as a key, such as `t('app', 'Besluiten')`, renders Dutch to an English user,
and nothing errors: the fallback for a missing translation is the key itself.

WHAT IS READ.

- `t()`, `n()`, `translate()` and `translatePlural()` calls in tracked
  `.vue`, `.js`, `.ts`, `.mjs` and `.cjs` files under `src/`: the second
  argument (and the third, the plural, of `n()`), when it is a string literal.
- `->t()` and `->n()` calls in tracked `.php` files under `lib/` and
  `templates/`: the first argument (and the second of `->n()`).
- Every user-visible string in `src/manifest.json` and `src/manifest.d/*.json`,
  walked the same way as gate-102 reads them, because the manifest renderer
  passes each one through the app's translate function as a key.

A key is Dutch when it contains a word from the curated lists in
dutch_words.py: Dutch function words (`een`, `geen`, `niet`) or the Dutch UI
and domain vocabulary the fleet used as keys (`Besluiten`, `Opslaan`). The
lists leave out every word that is also English, so "Met" and "Taken by" pass.

Exit codes: 0 no Dutch key, 1 Dutch keys found, 4 nothing to read.
Every path that reaches a verdict prints `checked N key(s)`.
"""

import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import check_manifest_l10n_coverage as manifest_walk  # noqa: E402
from dutch_words import dutch_words_in_key  # noqa: E402

JS_EXT = (".vue", ".js", ".ts", ".mjs", ".cjs")
JS_DIRS = ("src",)
PHP_DIRS = ("lib", "templates")
SKIP_DIRS = ("vendor", "node_modules", "dist", "build", "custom_apps")

_APP = r"""(?:'[^'\n]*'|"[^"\n]*"|[\w$.]+)"""
_STR = r"""(?P<q{n}>['"`])(?P<s{n}>(?:\\.|(?!(?P=q{n}))[^\\\n])*)(?P=q{n})"""

# t(app, 'key') / translate(app, 'key'); n(app, 'one', 'many', count).
JS_SINGULAR = re.compile(
    r"(?<![\w$])(?:t|translate)\(\s*" + _APP + r"\s*,\s*" + _STR.format(n=1)
)
JS_PLURAL = re.compile(
    r"(?<![\w$])(?:n|translatePlural)\(\s*" + _APP + r"\s*,\s*"
    + _STR.format(n=1) + r"\s*,\s*" + _STR.format(n=2)
)
PHP_SINGULAR = re.compile(r"->t\(\s*" + _STR.format(n=1))
PHP_PLURAL = re.compile(r"->n\(\s*" + _STR.format(n=1) + r"\s*,\s*" + _STR.format(n=2))


def _tracked(root, dirs, exts):
    """
    Tracked files under the given directories, falling back to a walk.

    :param root: repository root.
    :param dirs: directories relative to root.
    :param exts: accepted file extensions.
    :return: sorted list of paths relative to root.
    """
    present = [d for d in dirs if os.path.isdir(os.path.join(root, d))]
    if not present:
        return []
    files = None
    try:
        out = subprocess.run(
            ["git", "-c", "safe.directory=*", "-C", root, "ls-files", "-z", "--", *present],
            capture_output=True, check=True,
        ).stdout.decode("utf-8", "replace")
        files = [f for f in out.split("\0") if f]
    except (OSError, subprocess.CalledProcessError):
        files = None
    if not files:
        files = []
        for d in present:
            for base, subdirs, names in os.walk(os.path.join(root, d)):
                subdirs[:] = [s for s in subdirs if s not in SKIP_DIRS]
                for name in names:
                    files.append(os.path.relpath(os.path.join(base, name), root))
    keep = []
    for f in files:
        parts = f.replace(os.sep, "/").split("/")
        if any(p in SKIP_DIRS for p in parts[1:-1]):
            continue
        if f.endswith(exts) and os.path.isfile(os.path.join(root, f)):
            keep.append(f)
    return sorted(set(keep))


def _line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def _keys_in(text, patterns):
    """
    Every string-literal key the patterns capture, with its line.

    :param text: file content.
    :param patterns: (regex, groups) pairs; groups names the captured keys.
    :return: list of (line, key).
    """
    found = []
    for regex, groups in patterns:
        for m in regex.finditer(text):
            for g in groups:
                if m.group("q" + g) == "`" and "${" in m.group("s" + g):
                    continue
                found.append((_line_of(text, m.start("s" + g)), m.group("s" + g)))
    return found


def scan(root):
    """
    Collect every key the gate reads and the Dutch ones among them.

    :param root: repository root.
    :return: (checked_count, findings) where findings are (where, key, words).
    """
    checked = 0
    findings = []

    sources = [(f, ((JS_SINGULAR, ("1",)), (JS_PLURAL, ("1", "2")))) for f in _tracked(root, JS_DIRS, JS_EXT)]
    sources += [(f, ((PHP_SINGULAR, ("1",)), (PHP_PLURAL, ("1", "2")))) for f in _tracked(root, PHP_DIRS, (".php",))]
    for rel, patterns in sources:
        try:
            with open(os.path.join(root, rel), "r", encoding="utf-8", errors="replace") as handle:
                text = handle.read()
        except OSError:
            continue
        for line, key in _keys_in(text, patterns):
            checked += 1
            words = dutch_words_in_key(key)
            if words:
                findings.append(("%s:%d" % (rel, line), key, words))

    for path in manifest_walk._manifest_files(root):
        try:
            with open(path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            # An unparseable manifest is gate-22's finding.
            continue
        strings = set()
        counter = [0]
        manifest_walk._walk(data, strings, counter)
        checked += counter[0]
        rel = os.path.relpath(path, root)
        for key in sorted(strings):
            words = dutch_words_in_key(key)
            if words:
                findings.append((rel, key, words))

    return checked, findings


def main(argv):
    """
    Entry point.

    :param argv: argv, where argv[1] is the repository root (default ".").
    :return: 0 clean, 1 Dutch keys, 4 nothing to read.
    """
    root = argv[1] if len(argv) > 1 else "."
    checked, findings = scan(root)
    for where, key, words in findings:
        excerpt = key if len(key) <= 100 else key[:97] + "..."
        print("FAIL %s: Dutch key '%s' (Dutch word(s): %s)" % (where, excerpt, ", ".join(words)))
    if findings:
        print("")
        print("A translation key is the English source (ADR-137 Decision 7). Use the")
        print("English text as the key, put it in l10n/en.json, and the Dutch in l10n/nl.json.")
    print("checked %d key(s)" % checked)
    if checked == 0:
        return 4
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
