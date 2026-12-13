#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 125 (dialog-shell): an app dialog renders through the library's shell.

nextcloud-vue change dialog-shell, REQ-DG-027 and design D6: a `.vue` file
under `src/dialogs/` or `src/modals/` renders through `CnDialog` (or a Cn*
dialog that wraps it: CnConfirmDialog, CnWizardDialog, ...). It is a finding
when the file

  * mounts `<NcDialog>` or `<NcModal>` in its template, so it draws the
    Nextcloud header instead of the shell's kicker, title and close row; or
  * styles `.modal-header__name` in its `<style>`, which is how a dialog hid
    NcDialog's own name to draw a heading of its own.

A file that needs either carries `@dialog-shell exclude {reason}` anywhere in
the file (docblock or template comment). The reason is required: an exclusion
without one is a finding of its own, so the marker cannot be pasted in bare to
silence the gate.

Usage: check_dialog_shell.py FILE...
Exit 0 with a census line, 1 with a FAIL summary, 4 when no file was given.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source_scope import vue_markup_mask  # noqa: E402  (a missing lib is a CRASH, not a pass)

TAG = "[gate-125] dialog-shell"
# `<NcDialogButton` and `<NcModalX` must not match: the tag name ends at
# whitespace, `>`, `/` or the end of the text.
MOUNT_RE = re.compile(r"<(NcDialog|NcModal)(?=[\s>/]|$)")
EXCLUDE_RE = re.compile(r"@dialog-shell[ \t]+exclude\b([^\n]*)")
STYLE_RE = re.compile(r"<style\b[^>]*>(.*?)</style\s*>", re.S | re.I)
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
HEADER_NAME_RE = re.compile(r"\.modal-header__name(?![\w-])")
# A reason is words, not punctuation: at least three letters after the
# comment closers are stripped.
MIN_REASON_LETTERS = 3


def _line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def _reason(raw: str) -> str:
    reason = raw.strip()
    for closer in ("*/", "-->"):
        if reason.endswith(closer):
            reason = reason[: -len(closer)].strip()
    return reason.lstrip(":-—– ").strip()


def check_text(path: str, text: str) -> tuple[list[str], bool]:
    """Findings for one file, and whether it is excluded with a reason."""
    findings: list[str] = []
    excludes = list(EXCLUDE_RE.finditer(text))
    if excludes:
        bare = [m for m in excludes if sum(c.isalpha() for c in _reason(m.group(1))) < MIN_REASON_LETTERS]
        if bare:
            m = bare[0]
            findings.append(
                f"{path}:{_line_of(text, m.start())}: '@dialog-shell exclude' carries no reason; "
                "write why this dialog cannot use the shell after the marker"
            )
            return findings, False
        return findings, True

    masked = vue_markup_mask(text)
    m = MOUNT_RE.search(masked)
    if m:
        findings.append(
            f"{path}:{_line_of(masked, m.start())}: mounts <{m.group(1)}> directly; "
            "render through CnDialog (or CnConfirmDialog / CnWizardDialog), "
            "or carry '@dialog-shell exclude {reason}'"
        )

    for block in STYLE_RE.finditer(text):
        css = CSS_COMMENT_RE.sub(lambda c: re.sub(r"[^\n]", " ", c.group(0)), block.group(1))
        h = HEADER_NAME_RE.search(css)
        if h:
            findings.append(
                f"{path}:{_line_of(text, block.start(1) + h.start())}: styles .modal-header__name; "
                "the shell draws the title, pass it as name (and kicker) instead"
            )
            break
    return findings, False


def main(argv: list[str]) -> int:
    files = argv[1:]
    if not files:
        print(f"{TAG}: no dialog file given")
        return 4
    findings: list[str] = []
    excluded = 0
    for path in files:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
        found, is_excluded = check_text(path, text)
        findings.extend(found)
        excluded += int(is_excluded)
    for line in findings:
        print(f"  {line}")
    if findings:
        print(f"{TAG}: FAIL: {len(findings)} finding(s) in {len(files)} dialog file(s)")
        return 1
    print(f"{TAG}: checked {len(files)} dialog file(s), {excluded} excluded with a reason")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
