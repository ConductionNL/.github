#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""
Gate 146: dutch-identifier.

ADR-137 Decision 8: identifiers, comments and docblocks are English. This gate
reads only the lines a change adds (ADR-020), so it judges new code and never
the existing names a per-app clean-up will rename later.

WHAT IS READ. Added lines of tracked `.php`, `.vue`, `.js`, `.ts`, `.mjs` and
`.cjs` files under lib/, src/, tests/, templates/ and appinfo/, against the
base the runner names (`git diff -U0 <base>`).

- Code: string literals are dropped (a UI string is gate-145's subject), the
  remaining identifiers are split on camelCase, snake_case and kebab-case, and
  an identifier with a word from the Dutch vocabulary is a finding
  (`getKlantGegevens`, `$aantalZaken` would report `klant`, `gegevens`,
  `aantal`).
- Comments: a comment is Dutch when it has two Dutch function words, or one
  function word and one vocabulary word. One stray word is not enough.

THE FOUR EXCEPTIONS OF DECISION 8 ARE ALLOW-LISTS.

1 and 2. Standard-mandated ZGW, StUF and BRP names and internal ZGW-named
         models: dutch_words.ZGW_STANDARD (`zaak`, `zaaktype`, `besluit`, ...).
3.       Frozen seed and register slugs: per app, in `.dutch-identifier-allow`
         at the repository root, one word or identifier per line, `#` comments.
4.       Dutch legal terms: dutch_words.LEGAL_TERMS (`cao`, `awb`, `woo`, ...).

WARN ONLY, as the ADR sets it: a heuristic over names will hit legal terms the
lists do not know yet. The runner never turns this gate's findings into a
failure.

Exit codes: 0 no finding, 1 findings, 4 no added line in scope.
Every path that reaches a verdict prints `checked N added line(s)`.
"""

import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from dutch_words import ALLOWED, STOPWORDS, VOCABULARY, identifier_words, key_words  # noqa: E402

DIRS = ("lib", "src", "tests", "templates", "appinfo")
EXTS = (".php", ".vue", ".js", ".ts", ".mjs", ".cjs")
SKIP_PARTS = ("vendor", "node_modules", "dist", "build", "custom_apps")
ALLOW_FILE = ".dutch-identifier-allow"

# Words that occur in Dutch names but rarely as UI keys. None is English.
IDENTIFIER_VOCABULARY = frozenset("""
lijst aantal waarde waarden soort sleutel wachtwoord gebruikersnaam bestandsnaam
ophalen bijwerken verwijder voeg maak zoek controleer bereken verwerk
verberg geef zet aanmaak wijzig
""".split())

DUTCH_IDENTIFIER_WORDS = VOCABULARY | IDENTIFIER_VOCABULARY

_STRING = re.compile(r"""'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\\n])*`""")
_IDENT = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*")
_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
_QUOTED = re.compile(r'"[^"\n]*"|`[^`\n]*`|“[^”\n]*”|(?<![A-Za-z])\'[^\'\s][^\'\n]*?\'(?![A-Za-z])')
# `//` that is not part of a URL scheme (`https://`).
_LINE_COMMENT = re.compile(r"(?<![:\w])//")


def _git(root, args):
    return subprocess.run(
        ["git", "-c", "safe.directory=*", "-C", root, *args],
        capture_output=True, text=True, errors="replace",
    )


def added_lines(root, base):
    """
    The lines a change adds, per file.

    :param root: repository root.
    :param base: the base ref.
    :return: dict path -> list of (line number, text); None if git failed.
    """
    present = [d for d in DIRS if os.path.isdir(os.path.join(root, d))]
    if not present:
        return {}
    proc = _git(root, ["diff", "-U0", "--no-color", "--no-ext-diff", "--diff-filter=ACMR", base, "--", *present])
    if proc.returncode != 0:
        return None
    out = {}
    path = None
    line_no = 0
    for raw in proc.stdout.split("\n"):
        if raw.startswith("+++ "):
            target = raw[4:]
            path = target[2:] if target.startswith("b/") else None
            if path and (not path.endswith(EXTS) or any(p in SKIP_PARTS for p in path.split("/"))):
                path = None
            continue
        m = _HUNK.match(raw)
        if m:
            line_no = int(m.group(1))
            continue
        if path and raw.startswith("+") and not raw.startswith("+++"):
            out.setdefault(path, []).append((line_no, raw[1:]))
            line_no += 1
    return out


def load_allow(root):
    """
    The app's own allow-list (exception 3: frozen slugs).

    :param root: repository root.
    :return: set of lower-case words and identifiers.
    """
    path = os.path.join(root, ALLOW_FILE)
    allowed = set()
    if not os.path.isfile(path):
        return allowed
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            entry = line.split("#", 1)[0].strip().lower()
            if entry:
                allowed.add(entry)
    return allowed


def split_comment(text, in_block):
    """
    Split a source line into its code part and its comment part.

    :param text: the line.
    :param in_block: True when the line starts inside a block comment.
    :return: (code, comment, in_block after the line).
    """
    if in_block:
        end = re.search(r"\*/|-->", text)
        if not end:
            return "", text, True
        code, comment, still = split_comment(text[end.end():], False)
        return code, text[:end.end()] + " " + comment, still
    stripped = text.lstrip()
    if stripped.startswith(("*", "//", "#")) and not stripped.startswith("#["):
        return "", stripped, False
    masked = _STRING.sub(lambda s: " " * len(s.group(0)), text)
    opener = re.search(r"/\*|<!--", masked)
    line = _LINE_COMMENT.search(masked)
    if line and (not opener or line.start() < opener.start()):
        return text[:line.start()], text[line.start():], False
    if opener:
        rest = text[opener.end():]
        end = re.search(r"\*/|-->", rest)
        if not end:
            return text[:opener.start()], rest, True
        code, comment, still = split_comment(rest[end.end():], False)
        return text[:opener.start()] + " " + code, rest[:end.end()] + " " + comment, still
    return text, "", False


def file_comment_map(root, path):
    """
    The code and comment part of every line of a file, read from its start.

    A line added inside an existing block comment is only known to be comment
    when the file is read from the top.

    :param root: repository root.
    :param path: file path relative to root.
    :return: dict line number -> (code, comment); empty when unreadable.
    """
    parts = {}
    try:
        with open(os.path.join(root, path), "r", encoding="utf-8", errors="replace") as handle:
            in_block = False
            for number, text in enumerate(handle, start=1):
                code, comment, in_block = split_comment(text.rstrip("\n"), in_block)
                parts[number] = (code, comment)
    except OSError:
        return {}
    return parts


def dutch_identifiers(code, allowed):
    """
    The identifiers in a code fragment that carry a Dutch word.

    :param code: code with comments removed.
    :param allowed: extra allowed words and identifiers.
    :return: list of (identifier, words).
    """
    hits = []
    for ident in _IDENT.findall(_STRING.sub(" ", code)):
        if ident.lower() in allowed:
            continue
        words = [w for w in identifier_words(ident)
                 if w in DUTCH_IDENTIFIER_WORDS and w not in ALLOWED and w not in allowed]
        if words:
            hits.append((ident, sorted(set(words))))
    return hits


def dutch_comment(comment, allowed):
    """
    Whether a comment reads as Dutch.

    :param comment: the comment text.
    :param allowed: extra allowed words.
    :return: sorted list of the Dutch words when it does, else an empty list.
    """
    # Quoted text in a comment cites UI copy or a board name; it is not prose.
    words = [w for w in key_words(_QUOTED.sub(" ", comment)) if w not in ALLOWED and w not in allowed]
    stop = {w for w in words if w in STOPWORDS}
    vocab = {w for w in words if w in DUTCH_IDENTIFIER_WORDS}
    if len(stop) >= 2 or (stop and vocab):
        return sorted(stop | vocab)
    return []


def main(argv):
    """
    Entry point.

    :param argv: command line.
    :return: 0 clean, 1 findings, 4 nothing in scope.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--base", required=True)
    args = parser.parse_args(argv[1:])

    lines = added_lines(args.root, args.base)
    if lines is None:
        print("ERROR git diff against %s failed" % args.base)
        return 2
    allowed = load_allow(args.root)

    checked = 0
    seen = set()
    findings = []
    for path in sorted(lines):
        line_parts = file_comment_map(args.root, path)
        for line_no, text in lines[path]:
            checked += 1
            code, comment = line_parts.get(line_no) or split_comment(text, False)[:2]
            for ident, words in dutch_identifiers(code, allowed):
                if (path, ident) in seen:
                    continue
                seen.add((path, ident))
                findings.append("WARN %s:%d: identifier '%s' (Dutch word(s): %s)" % (path, line_no, ident, ", ".join(words)))
            words = dutch_comment(comment, allowed)
            if words:
                findings.append("WARN %s:%d: comment in Dutch (%s)" % (path, line_no, ", ".join(words)))

    for finding in findings:
        print(finding)
    if findings:
        print("")
        print("Identifiers and comments are English (ADR-137 Decision 8). A ZGW, StUF or")
        print("BRP name, a Dutch legal term or a frozen slug is allowed: add a frozen slug")
        print("to %s at the repository root." % ALLOW_FILE)
    print("checked %d added line(s)" % checked)
    if checked == 0:
        return 4
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
