#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate-152 spec-change-references: every `changes/<slug>` a spec names exists.

ADR-140 Decision 8: every `changes/<slug>` reference in `openspec/specs/**`
and `openspec/ROADMAP.md` resolves to an active change
(`openspec/changes/<slug>/`) or an archived one
(`openspec/changes/archive/<date>-<slug>/`, or the legacy
`openspec/archive/<slug>/`). A spec that cites a change nobody can find is a
status claim without an anchor.

What counts as a reference:
  * `openspec/changes/<slug>`, `changes/<slug>` and `../../changes/<slug>`;
  * `changes/archive/<name>`, which must name an archived change.
What does not:
  * a path that continues another path, such as
    `openregister/openspec/changes/<slug>` or a URL: that names a change in
    another repository;
  * a reference whose preceding word is a Conduction repository name
    (``hydra `openspec/changes/woo-citizen-journey` ``), for the same reason;
  * a template placeholder, `changes/<change>/tasks.md` or `changes/{name}`.

Archived names are matched with the date token removed, so a reference to
`changes/add-thing` resolves to `changes/archive/2026-06-14-add-thing/`.

Usage:
    check_spec_change_references.py <repo-root>

Exit 0 clean, 1 findings, 4 no spec file to read (not applicable).
The last line is the census: `[gate-152] spec-change-references: checked N
reference(s) in M file(s)`, or the FAIL summary.
"""
from __future__ import annotations

import glob
import os
import re
import sys

GATE = "[gate-152] spec-change-references"

# A reference starts at a token boundary: start of line or a character that
# cannot continue a path. `(?:\.\./)*` keeps relative links in the same repo.
REF = re.compile(
    r'(?:(?<=[^\w./-])|^)((?:\.\./)*)(openspec/)?changes/(archive/)?'
    r'([A-Za-z0-9][A-Za-z0-9._-]*)',
    re.MULTILINE,
)
DATE = re.compile(r'\b\d{4}-\d{2}-\d{2}\b')
PLACEHOLDER_NEXT = set('<{*$')

# A reference preceded by one of these names cites another repository's change.
REPOS = {
    'hydra', 'openregister', 'opencatalogi', 'integriq', 'openconnector', 'filinq',
    'docudesk', 'thematiq', 'nldesign', 'launchpad', 'mydash', 'stackiq',
    'softwarecatalog', 'larpinq', 'larpingapp', 'zaakafhandelapp', 'dossiq',
    'procest', 'pipelinq', 'shillinq', 'learniq', 'scholiq', 'portaliq', 'decidiq',
    'decidesk', 'buildiq', 'openbuild', 'keepiq', 'doriath', 'hermiq', 'humaniq',
    'hrmq', 'versioniq', 'app-versions', 'planninq', 'planix', 'nextcloud-vue',
    'anonymiq', '.github',
}
_PREV_WORD = re.compile(r'([\w.-]+)[\s`\'"(\[]*$')


def dedate(name: str) -> str:
    """`2026-06-14-add-thing` and `add-thing` share one key."""
    return re.sub(r'-+', '-', DATE.sub('', name)).strip('-')


def spec_files(root: str) -> list[str]:
    files = sorted(
        os.path.relpath(p, root)
        for p in glob.glob(os.path.join(root, 'openspec', 'specs', '**', '*.md'), recursive=True)
        if os.path.isfile(p)
    )
    roadmap = os.path.join(root, 'openspec', 'ROADMAP.md')
    if os.path.isfile(roadmap):
        files.append('openspec/ROADMAP.md')
    return files


def change_index(root: str) -> tuple[set[str], set[str], set[str]]:
    """(active names, archived names, archived de-dated keys)."""
    active: set[str] = set()
    archived: set[str] = set()
    for d in glob.glob(os.path.join(root, 'openspec', 'changes', '*')):
        name = os.path.basename(d)
        if os.path.isdir(d) and name != 'archive':
            active.add(name)
    for pattern in ('openspec/changes/archive/*', 'openspec/archive/*'):
        for d in glob.glob(os.path.join(root, pattern)):
            if os.path.isdir(d):
                archived.add(os.path.basename(d))
    return active, archived, {dedate(a) for a in archived}


def references(text: str):
    """Yield (line number, reference text, is_archive_form, slug)."""
    for m in REF.finditer(text):
        slug = m.group(4).rstrip('.')
        end = m.start(4) + len(m.group(4))
        if slug == 'archive' and not m.group(3):
            continue
        if end < len(text) and text[end] in PLACEHOLDER_NEXT:
            continue
        before = text[text.rfind('\n', 0, m.start()) + 1:m.start()]
        w = _PREV_WORD.search(before)
        if w and w.group(1).lower() in REPOS:
            continue
        line = text.count('\n', 0, m.start()) + 1
        ref = f"{m.group(2) or ''}changes/{m.group(3) or ''}{slug}"
        yield line, ref, bool(m.group(3)), slug


def resolves(slug: str, archive_form: bool, active: set[str], archived: set[str],
             archived_keys: set[str]) -> bool:
    if slug in archived or dedate(slug) in archived_keys:
        return True
    return not archive_form and slug in active


def scan(root: str) -> tuple[list[str], int, int]:
    """(findings, references checked, files read)."""
    files = spec_files(root)
    active, archived, keys = change_index(root)
    findings: list[str] = []
    checked = 0
    for rel in files:
        with open(os.path.join(root, rel), encoding='utf-8', errors='replace') as f:
            text = f.read()
        seen: set[tuple[int, str]] = set()
        for line, ref, archive_form, slug in references(text):
            if (line, ref) in seen:
                continue
            seen.add((line, ref))
            checked += 1
            if not resolves(slug, archive_form, active, archived, keys):
                where = 'an archived change' if archive_form else 'an active or archived change'
                findings.append(f"{rel}:{line}: {ref} does not resolve to {where}")
    return findings, checked, len(files)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check_spec_change_references.py <repo-root>", file=sys.stderr)
        return 2
    root = argv[1]
    if not spec_files(root):
        print(f"{GATE}: no openspec/specs/**/*.md and no openspec/ROADMAP.md, so no change reference was read")
        return 4
    findings, checked, nfiles = scan(root)
    for line in findings:
        print(f"  {line}")
    if findings:
        print(f"{GATE}: FAIL: {len(findings)} finding(s): change reference(s) that resolve to no active or "
              f"archived change, of {checked} reference(s) in {nfiles} file(s)")
        return 1
    print(f"{GATE}: checked {checked} reference(s) in {nfiles} file(s)")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
