#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 151 req-format: requirement headings in openspec/specs/**/spec.md use
the one form ADR-140 Decision 5 (formerly ADR-038) allows.

    ### Requirement: <title> (REQ-ID)

    <the requirement, with SHALL, MUST or SHOULD>

    #### Scenario: <behaviour>
    - GIVEN ...

Findings, one line each, `<path>:<line> rule=<rule> <detail>`:

  legacy-heading         `### REQ-XX-NNN: <title>` or `### <ID>: <title>`;
                         migrate to `### Requirement: <title> (<ID>)`.
  missing-colon          `### Requirement <title>`: the openspec validator only
                         reads `### Requirement:`.
  id-in-title            `### Requirement: REQ-XX-NNN <title>`; the id belongs
                         in the parenthesised suffix.
  bad-id                 the suffix id does not end in `[A-Z]{2,5}-[0-9]+[a-z]*`,
                         the regex the coverage scanner searches with.
  no-scenario            a requirement with no `#### Scenario:` under it.
  scenario-heading-form  `#### Scenario <title>` without the colon. A numbered
                         `#### Scenario 3: <title>` is allowed.
  bullet-requirements    plain bullets directly under `## Requirements`, before
                         any requirement heading; each must become a heading.

Lines inside fenced code blocks are not read: a spec quoting the legacy form in
an example is not using it.

Usage:
    check_req_format.py <spec.md>...

Findings on stdout, then a census line `checked N spec file(s), M
requirement(s): K finding(s)`. Exit 0 when it finished (findings or not), 2 on
a usage error. The count is text, never the exit status.
"""
from __future__ import annotations

import re
import sys

ID_RE = re.compile(r"[A-Z]{2,5}-[0-9]+[a-z]*$")
REQ_HEADING = re.compile(r"^###\s+Requirement\b(?P<colon>:?)\s*(?P<title>.*?)\s*$")
LEGACY_HEADING = re.compile(r"^###\s+(?P<id>[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[0-9]+[a-z]*)\s*[:.\-–]\s*(?P<title>.*)$")
ID_SUFFIX = re.compile(r"\((?P<id>[A-Za-z0-9][A-Za-z0-9_.\-]*)\)\s*$")
ID_LEADING = re.compile(r"^(?P<id>[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[0-9]+[a-z]*)\b")
SCENARIO = re.compile(r"^####\s+Scenario\b")
# `#### Scenario: <title>`, or numbered `#### Scenario 3: <title>` (Ruben,
# 2026-12-01). The number is one token: `3`, `1b`, `LAYER-04b`.
SCENARIO_FORM = re.compile(r"^####\s+Scenario(?:\s+[A-Za-z0-9][\w.\-]*)?:")
H2 = re.compile(r"^##\s+(?P<title>.*?)\s*$")
# `## Requirements`, and the delta forms a spec may still carry. Not
# `## Non-Functional Requirements`, whose bullets are qualities, not the
# requirement list this rule is about.
REQ_SECTION = re.compile(r"^(?:(?:ADDED|MODIFIED)\s+)?Requirements$", re.IGNORECASE)
H3_OR_HIGHER = re.compile(r"^#{1,3}\s")
BULLET = re.compile(r"^[-*+]\s+\S")
FENCE = re.compile(r"^\s*(```|~~~)")


def _looks_like_id(token: str) -> bool:
    """A parenthesised suffix is an id when it is one token with an upper-case
    letter, a digit and a hyphen or underscore. `(admin only)` and `(v2)` are
    prose, not ids."""
    return (any(c.isupper() for c in token) and any(c.isdigit() for c in token)
            and ("-" in token or "_" in token))


def scan_text(path: str, text: str) -> tuple[list[str], int]:
    """Return (findings, requirement count) for one spec file."""
    findings: list[str] = []
    requirements = 0
    in_fence = False
    in_req_section = False
    seen_req_heading_in_section = False
    bullets_reported = False
    open_req: tuple[int, str] | None = None
    open_req_has_scenario = False

    def close_requirement() -> None:
        nonlocal open_req
        if open_req is not None and not open_req_has_scenario:
            line_no, heading = open_req
            findings.append(f"{path}:{line_no} rule=no-scenario {heading}")
        open_req = None

    for n, raw in enumerate(text.splitlines(), start=1):
        line = raw.rstrip("\r")
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        h2 = H2.match(line)
        if h2 and not line.startswith("###"):
            close_requirement()
            in_req_section = REQ_SECTION.match(h2.group("title")) is not None
            seen_req_heading_in_section = False
            bullets_reported = False
            continue

        scen = SCENARIO.match(line)
        if scen:
            if open_req is not None:
                open_req_has_scenario = True
            if not SCENARIO_FORM.match(line):
                findings.append(f"{path}:{n} rule=scenario-heading-form {line.strip()}")
            continue

        if H3_OR_HIGHER.match(line):
            close_requirement()
            if in_req_section:
                seen_req_heading_in_section = True
            req = REQ_HEADING.match(line)
            if req:
                requirements += 1
                open_req = (n, line.strip())
                open_req_has_scenario = False
                if not req.group("colon"):
                    findings.append(f"{path}:{n} rule=missing-colon {line.strip()}")
                title = req.group("title")
                suffix = ID_SUFFIX.search(title)
                if suffix and _looks_like_id(suffix.group("id")):
                    if not ID_RE.search(suffix.group("id")):
                        findings.append(f"{path}:{n} rule=bad-id id={suffix.group('id')} {line.strip()}")
                lead = ID_LEADING.match(title)
                if lead:
                    findings.append(f"{path}:{n} rule=id-in-title id={lead.group('id')} {line.strip()}")
                continue
            legacy = LEGACY_HEADING.match(line)
            if legacy:
                requirements += 1
                open_req = (n, line.strip())
                open_req_has_scenario = False
                findings.append(f"{path}:{n} rule=legacy-heading id={legacy.group('id')} {line.strip()}")
            continue

        if (in_req_section and not seen_req_heading_in_section and not bullets_reported
                and BULLET.match(line)):
            findings.append(f"{path}:{n} rule=bullet-requirements a plain bullet under "
                            f"'## Requirements' is not a requirement: {line.strip()[:80]}")
            bullets_reported = True

    close_requirement()
    return findings, requirements


def read_text(path: str) -> str | None:
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8", errors="replace")
    except OSError:
        return None


def main(argv: list[str]) -> int:
    files = argv[1:]
    if not files:
        print("usage: check_req_format.py <spec.md>...", file=sys.stderr)
        return 2
    total_findings = 0
    total_reqs = 0
    checked = 0
    for path in files:
        text = read_text(path)
        if text is None:
            print(f"{path}:0 rule=unreadable the file could not be read")
            total_findings += 1
            continue
        checked += 1
        findings, reqs = scan_text(path, text)
        total_reqs += reqs
        total_findings += len(findings)
        for f in findings:
            print(f)
    print(f"checked {checked} spec file(s), {total_reqs} requirement(s): {total_findings} finding(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
