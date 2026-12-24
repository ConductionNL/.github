#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Gate-28 license-triangle — every licence a file declares must agree with
the licence the package declares, and with the OTHER declarations in the
same file.

WHY THIS WAS REWRITTEN (ConductionNL/.github#171)
-------------------------------------------------
The shell implementation this replaces did:

    grep -oE '^[[:space:]]*\\*[[:space:]]*@license[[:space:]]+[^[:space:]*]+' \\
        "${_php}" | head -1 | awk '{print $3}'

Two defects, both of which made a GREEN gate-28 mean nothing.

1. **It read only the FIRST `@license` tag and never looked at
   `SPDX-License-Identifier:` at all.** A fleet sweep found **174 files
   declaring BOTH `EUPL-1.2` and an AGPL licence in the same file** —
   launchpad 123, openregister 47, openconnector 4 — and most of them were
   PASSING, because the EUPL tag came first and the SPDX line was invisible.
   Disagreement *within* one file is the stronger signal of the two: it
   means someone edited one declaration and not the other.

2. **A single NUL byte turned a real PASS into a false RED.**
   `shillinq/lib/Service/InventoryValuationReportService.php` carried a raw
   0x00 inside a PHPDoc describing a `sku\\0warehouse` composite key. `file`
   then reported the PHP source as `data`, `grep` switched to binary mode
   and printed `Binary file … matches` instead of the line, and `awk
   '{print $3}'` over THAT read **the file path** as the licence value. The
   header was correct all along. The same idiom is live in
   `doriath/src/import/model.js:117` and
   `openbuild/src/services/manifestValidation/documentAttachments.js:136`,
   so it would have recurred.

   Reading the bytes in Python with `errors='replace'` removes the class:
   there is no binary-mode switch to trip. The `_looks_like_a_path` guard
   below stays anyway, because a "licence value" that is a path is a
   parser malfunction and must be reported as one rather than as a licence
   finding — a wrong answer that names itself is recoverable, a wrong
   answer wearing the right shape is not.

WHAT IS *NOT* A DECLARATION
---------------------------
A licence identifier inside a string literal is test data, not a claim.
nldesign's `MarianneFontTest.php` and `ClaimAccuracyTest.php` assert on
non-EUPL identifiers; "fixing" them breaks the tests. A declaration is
therefore only counted when nothing but comment syntax and whitespace
precedes it on its line — which is true of every real header and false of
every assertion string.

THE FOURTH PLACE: appinfo/info.xml (ADR-140 Decision 1)
-------------------------------------------------------
ADR-140 settles what ADR-014 left contradictory: `<licence>` in
`appinfo/info.xml` is `EUPL-1.2`, the value the fleet ships and the App Store
schema accepts. `--info-xml` compares every `<licence>` element with that value
and with composer.json's licence set. Those findings are advisory in the runner
(WARNING) until the fleet is known to agree.

Usage:
    check_license_triangle.py <composer-license-set> <file>...
    check_license_triangle.py --info-xml <info.xml> <composer-license-set>

`<composer-license-set>` is pipe-joined (`EUPL-1.2` or `EUPL-1.2|MIT`),
matching what the runner already computes from composer.json.
"""
from __future__ import annotations

import re
import sys

# A declaration line: only comment syntax and whitespace may precede the tag.
# `* @license EUPL-1.2`, `// SPDX-License-Identifier: EUPL-1.2`,
# `# SPDX-License-Identifier: EUPL-1.2`, `/** @license EUPL-1.2` all count.
# `$this->assertSame('SPDX-License-Identifier: MIT', $x)` does not: a quote
# precedes the tag.
DECL = re.compile(
    r'^[\s]*(?:/\*+|\*+/?|//+|#+|<!--)?[\s]*'
    r'(?:@license|SPDX-License-Identifier:)[\s]+'
    r'([^\s*\'"`;,)\]]+)'
    r'(?P<rest>[^\n]*)',
    re.MULTILINE,
)

# A SENTENCE THAT BEGINS WITH THE TAG IS NOT A SECOND DECLARATION (#415/#423).
#
# The anchor above was already right about position — a quote before the tag
# means test data, not a claim — but it said nothing about what FOLLOWS the
# identifier. So a docblock line explaining a licence the file does NOT use:
#
#     * @license EUPL-1.2
#     * @license MIT was never used here — see the note above.
#
# read as a file declaring two licences, and produced BOTH
# `license-internal-conflict` and `license-triangle-drift`. The note about
# the licence that was ruled out scored as the licence.
#
# THE REMAINDER MAY NOT BE EMPTY, because the fleet's own header is not.
# Measured over every tracked `lib/**/*.php` in openregister, opencatalogi,
# procest, docudesk, larpingapp and softwarecatalog — 2,394 files, every
# distinct declaration form:
#
#     2724  @license EUPL-1.2 https://joinup.ec.europa.eu/…/eupl-text-eupl-12
#     2095  @license EUPL-1.2   (and `SPDX-License-Identifier: EUPL-1.2`)
#       11  @license https://www.gnu.org/licenses/agpl-3.0.html GNU AGPL v3 or later
#        8  @license AGPL-3.0-or-later https://www.gnu.org/licenses/agpl-3.0.en.html
#
# A rule of "nothing may follow the identifier" would have deleted the FIRST
# and most common form — 2,724 real declarations, in the fleet's own house
# style — and the gate would have gone quiet on exactly the files it exists
# to compare. So the remainder is allowed to be a URL, a comment terminator
# or trailing punctuation, and nothing else: those are what a header carries
# and prose is what it does not.
#
# The URL-FIRST form (11 files) is deliberately left alone: its identifier is
# a URL, `_looks_like_a_path` already reports it as a parser malfunction, and
# that diagnostic is not this change's to silence. The rule below therefore
# only applies to a value that is not itself path-shaped.
# ⚠️ THIS WAS A REGEX AND THE REGEX WAS A ReDoS (CodeQL `py/redos`, HIGH).
# The first cut read
#
#     ^(?:\s|https?://\S+|\*/|--!?>|[.,;:)\]]|\(\s*\)|\s*\Z)*$
#
# `\S+` inside a STARRED alternation is ambiguous with itself: `https://ab`
# can be consumed by one iteration or by several, so a subject that never
# reaches `$` has exponentially many splits to try.
#
# MEASURED, because the alert's own witness string did NOT reproduce here.
# CodeQL named `'http://' + '!http://' * n`; in CPython that is 0.000s even
# at n=32,000, because `\s*\Z` can match empty and the engine's empty-repeat
# guard cuts the search short. The alert is still right — the ambiguity is
# real — it just names the wrong subject. The one that fires is a repeated
# URL with one trailing byte that cannot match:
#
#     'https://a' * n + ' \x01'      OLD          NEW
#       n=18  len=164                 0.0949s      0.0000s
#       n=22  len=200                 1.5284s      0.0000s
#       n=24  len=218                 6.6797s      0.0000s
#       n=26  len=236                26.1822s      0.0000s
#       n=28  len=254                  >60s        0.0000s
#
# Every +2 multiplies the old time by ~4. A 254-character line — shorter
# than plenty of real headers — hangs the gate, and gate-28 runs over every
# tracked lib/**/*.php in the repo.
#
# Rewritten as a linear scan rather than tightened, so the ambiguity cannot
# exist rather than being harder to reach: split the remainder on whitespace
# and ask of each token whether a header could carry it. No quantifier, no
# backtracking. Flat on the adversarial input above, and still flat at
# 256 KB (0.0103s, linear in length).
def _decl_tail_ok(rest: str) -> bool:
    """Is what follows the identifier header FURNITURE rather than prose?

    A header carries the identifier and at most a URL, a comment terminator
    and punctuation. A sentence carries words. See the measurement above the
    caller for why "nothing may follow" was not an option.
    """
    for token in rest.split():
        token = _TRAILING_COMMENT.sub('', token).strip('.,;:()[]')
        if not token:
            continue
        if token.startswith(('http://', 'https://')):
            continue
        return False
    return True
# `/` is deliberately ALLOWED in the captured value. Excluding it (to stop
# `@license EUPL-1.2*/` capturing the comment terminator) also truncated a
# path-shaped value to its first segment, so `lib/Service/Thing.php` arrived
# as `lib` and the path guard below never fired — the malfunction would have
# been reported as an ordinary licence drift, sending someone to edit a
# header that was already correct. The terminator is stripped instead.
#
# `--!>` as well as `-->`: HTML5 treats both as a comment terminator, and a
# pattern that knows only one of them is `py/bad-tag-filter`. Nothing here
# sanitises markup — this only trims a terminator off a licence identifier —
# but a half-known comment syntax is a half-known comment syntax, and the
# narrower pattern would silently leave `EUPL-1.2--!` as the "licence".
_TRAILING_COMMENT = re.compile(r'(?:\*/|--!?>)+$')


def _looks_like_a_path(value: str) -> bool:
    """A licence value that is a path is a parse failure, not a licence."""
    return ('/' in value
            or value.endswith(('.php', '.js', '.ts', '.vue', '.json'))
            or value.startswith('.'))


def declarations(src: str) -> list[str]:
    """Every licence identifier this source DECLARES, in order, deduplicated
    while preserving first-seen order."""
    seen: list[str] = []
    for m in DECL.finditer(src):
        v = _TRAILING_COMMENT.sub('', m.group(1).strip()).strip().rstrip('.,;')
        if not v or v in seen:
            continue
        # See _decl_tail_ok: a header carries an identifier and at most a URL;
        # prose after the identifier means the line is a SENTENCE about a
        # licence, not a declaration of one. Path-shaped values keep their
        # existing "parser malfunction" report regardless of what follows.
        if not _looks_like_a_path(v) and not _decl_tail_ok(m.group('rest')):
            continue
        seen.append(v)
    return seen


def read_text(path: str) -> str | None:
    """Read a source file as text, immune to embedded NUL bytes.

    Binary mode + `errors='replace'` is the whole fix for defect 2: there is
    no heuristic here that a 0x00 can flip.
    """
    try:
        with open(path, 'rb') as f:
            return f.read().decode('utf-8', errors='replace')
    except OSError:
        return None


def scan_file(path: str, allowed: set[str]) -> list[str]:
    src = read_text(path)
    if src is None:
        return []
    decls = declarations(src)
    if not decls:
        return []

    findings: list[str] = []
    bogus = [d for d in decls if _looks_like_a_path(d)]
    for d in bogus:
        findings.append(
            f"{path} file_license={d} rule=license-value-is-a-path "
            f"(parser malfunction, not a licence claim — report, do not 'fix' the header)")
    real = [d for d in decls if not _looks_like_a_path(d)]

    # The stronger signal first: the file disagrees with ITSELF.
    if len(set(real)) > 1:
        findings.append(
            f"{path} file_licenses={','.join(real)} rule=license-internal-conflict "
            f"(one file declares more than one licence — a green gate here was never evidence)")

    for d in real:
        if d not in allowed:
            findings.append(
                f"{path} file_license={d} composer_license={'|'.join(sorted(allowed))} "
                f"rule=license-triangle-drift")
    return findings


def scan_files(files: list[str], composer_license: str) -> list[str]:
    allowed = {p.strip() for p in composer_license.split('|') if p.strip()}
    if not allowed:
        return []
    out: list[str] = []
    for path in files:
        out.extend(scan_file(path, allowed))
    return out


def declared_file_count(files: list[str]) -> int:
    """How many of *files* actually carried a licence declaration.

    The runner needs this to keep #172's distinction intact: PASS only when
    at least one file was really compared, `structural` when lib/ and a
    composer licence both exist but nothing in scope declared anything. A
    gate that reports PASS having opened zero files is the falsely-GREEN
    shape the coverage block exists to make impossible, and moving the read
    into a helper must not quietly re-create it.
    """
    n = 0
    for path in files:
        src = read_text(path)
        if src is not None and declarations(src):
            n += 1
    return n


INFO_XML_LICENCE = 'EUPL-1.2'

_LICENCE_ELEMENT = re.compile(r'<licen[cs]e>\s*([^<]*?)\s*</licen[cs]e>', re.IGNORECASE)
_XML_COMMENT = re.compile(r'<!--.*?-->', re.DOTALL)


def info_xml_licences(src: str) -> list[str]:
    """Every `<licence>` value in an info.xml source, in order.

    A regex over the comment-stripped text rather than an XML parser: an
    info.xml that does not parse still ships, and its licence is still a claim.
    `<license>` (the American spelling) is read too, because Nextcloud ignores
    it and an app declaring only that has, in effect, declared nothing the
    App Store reads; it is reported as such below.
    """
    return [m.group(1) for m in _LICENCE_ELEMENT.finditer(_XML_COMMENT.sub('', src))]


def info_xml_findings(path: str, composer_license: str) -> list[str]:
    """Findings for `<licence>` in *path* against ADR-140 and composer.json."""
    src = read_text(path)
    if src is None:
        return [f"{path} rule=infoxml-unreadable (the file could not be read)"]
    stripped = _XML_COMMENT.sub('', src)
    values = info_xml_licences(src)
    spelled = re.findall(r'<(licen[cs]e)>', stripped, re.IGNORECASE)
    if not values:
        return [f"{path} rule=infoxml-licence-missing "
                f"(no <licence> element; ADR-140 requires <licence>{INFO_XML_LICENCE}</licence>)"]
    findings: list[str] = []
    if any(tag.lower() == 'license' for tag in spelled):
        findings.append(f"{path} rule=infoxml-licence-misspelled "
                        f"(<license> is not an info.xml element; Nextcloud reads <licence>)")
    allowed = {p.strip() for p in composer_license.split('|') if p.strip()}
    for v in values:
        if v != INFO_XML_LICENCE:
            findings.append(f"{path} infoxml_licence={v or '<empty>'} rule=infoxml-licence-not-eupl "
                            f"(ADR-140 Decision 1: <licence>{INFO_XML_LICENCE}</licence>)")
        if allowed and v not in allowed:
            findings.append(f"{path} infoxml_licence={v or '<empty>'} "
                            f"composer_license={'|'.join(sorted(allowed))} rule=infoxml-composer-drift")
    return findings


def main_info_xml(argv: list[str]) -> int:
    """`--info-xml <path> <composer-license-set>`: findings on stdout, and an
    `infoxml_licences=N` marker on stderr so the runner can tell a finished run
    from a crashed one."""
    if len(argv) != 2:
        print("usage: check_license_triangle.py --info-xml <info.xml> <composer-license-set>",
              file=sys.stderr)
        return 2
    path, composer = argv
    for line in info_xml_findings(path, composer):
        print(line)
    src = read_text(path)
    print(f"infoxml_licences={len(info_xml_licences(src)) if src is not None else 0}", file=sys.stderr)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == '--info-xml':
        return main_info_xml(argv[2:])
    if len(argv) < 2:
        print("usage: check_license_triangle.py <composer-license-set> <file>...",
              file=sys.stderr)
        return 2
    files = argv[2:]
    for line in scan_files(files, argv[1]):
        print(line)
    # Findings on stdout, the compared-file count on stderr, so the caller can
    # capture one without parsing it out of the other.
    print(f"declared_files={declared_file_count(files)}", file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
