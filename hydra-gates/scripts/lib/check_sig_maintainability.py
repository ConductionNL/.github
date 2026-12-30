#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""gate-122 helper: the SIG maintainability metrics, as a ratchet and as a report.

The Software Improvement Group (SIG, platform Sigrid) rates maintainability per
language from risk profiles: the share of code that sits in units (methods and
functions) above a size, complexity or parameter bound, plus duplication and a
few architecture properties. The 4-star limits come from the SIG/TUV NORD CERT
"Guidance for Producers" v18.1 (the 2026 model). hydra's phpmd runs at its own defaults with
baselines, so a green phpmd is not a green SIG profile.

TWO MODES
---------
ratchet   (the gate, on a delta base)
    For every unit the diff ADDS or CHANGES (a unit whose line range holds an
    added line), a finding when
        NLOC > 15, McCabe > 5, or 3 or more parameters (PHP constructors left
        out: their parameters are injected dependencies)
    (the five-star unit bounds; --max-nloc/--max-ccn/--max-params or
    HYDRA_GATE_SIG_MAX_NLOC/_CCN/_PARAMS change them)
    and for every duplicated fragment of 6 or more lines the diff INTRODUCES
    (one occurrence of the clone has at least 6 added lines, not counting a
    PHP file's preamble: licence, namespace and use list). The report keeps
    measuring both.

    A finding is NEW when the unit is new, or when the change pushed it over a
    bound or made an already-over unit worse. A changed unit that was already
    over the bound at the base and did not get worse is INHERITED, and so is
    every finding on a unit the diff did not touch. Only NEW findings count.
    A unit MOVED to another file (a class split, an extracted helper) is
    compared with the unit it came from, matched on an identical body or a
    unique name among the units the change removed, just as a renamed file
    is compared with its old path: a pure move adds nothing.

report    (nightly, or a full-scope run with no base)
    The whole risk profile of one app, per language, against the 4-star limits:
    unit size, unit complexity, unit interfacing, duplication, and for PHP,
    Python and JavaScript/TypeScript/Vue (one import graph) module coupling,
    component independence and an entanglement approximation. Written as
    JSON and as a short markdown table.

PROFILES (report mode)
----------------------
four-star   the default: the 4-star limits of the Guidance for Producers
            v18.1: unit size 48.0/24.2/9.1%, complexity 20.7/7.5/1.1%,
            parameters 15.4/3.4/0.9%, module coupling 9.7/5.3/1.8%,
            duplication 5.8%, component independence 94.5%, entanglement
            0.075. Volume is no longer rated.
five-star   SIG publishes no 5-star limits. The 2011 benchmark table of Alves,
            Correia and Visser gives the distance between star bands; its
            ratios applied to the v18.1 limits give unit size 36.0/17.0/5.5%,
            complexity 15.8/4.4/0.5%, parameters 12.5/2.5/0.6%, module
            coupling 7.4/3.3/1.2%, duplication 3.5%. Independence 97.3% and
            entanglement 0.0375 halve the 4-star exposure.

Every row of a report also carries `stars`, the level its share earns on the
same derived scale (STAR_BANDS): 5 to 2 stars, and 1 star for anything worse
than 2. Component independence and entanglement have no band under 4 stars
and read "<4" there.
Chosen with --profile, or HYDRA_GATE_SIG_PROFILE when the flag is absent.

RATING ESTIMATE (report mode)
-----------------------------
`rating` in the JSON, and a paragraph in the markdown: an estimate of SIG's
continuous rating (0.5 to 5.5) per check, property, sub-characteristic and
overall, and the levers that raise the overall rating most per 1,000 lines
fixed. SIG publishes no power-mean exponent, so the overall rating is a range
over p = 1 and p = -1. The method and its assumptions are listed above
rating_estimate() and in research/sig-stars.md section 4. The profile does
not change the estimate.
The profile changes only the limits a report is compared with; the ratchet's
unit bounds and the gate's advisory status do not change.

WHAT IS MEASURED
----------------
Tracked files with a source extension (php, js/mjs/cjs/jsx, ts/tsx, vue, py),
minus Sigrid's own default excludes (vendored at the bottom of this file, from
github.com/Software-Improvement-Group/sigridci resources/default-excludes.txt),
minus test code (SIG rates test code separately), minus the Nextcloud build
output directory js/ and l10n/. A `sigrid.yaml` (or .yml) at the repository
root adds its top-level `exclude:` patterns, so the gate scopes the code the
way SIG will once the repository carries a scope file. With
--components-from-scope the file's `components:`, `component_base_dirs`
or `component_depth` define the components of the structure checks. When a
language ends up with a single component, its independence and
entanglement are trivial: the report warns and rates neither.

TOOLS, PINNED
-------------
lizard 1.24.3 (units: NLOC, McCabe, parameters) and jscpd 4.0.5 (the
ratchet's clones). The report's duplication follows SIG's line definition
directly (windows of 6 code lines equal modulo whitespace) and shows jscpd's
figure next to it as a cross-check. In a Vue file the windows stay inside one
top-level block: template, script and style are separate pieces, and the tag
lines belong to none. That is our assumption until a real Sigrid scan confirms
it, and every report with Vue files says so. jscpd's figure does not apply it.
A different version produces different numbers, so the pinned version is
loaded or installed into the tool cache (HYDRA_GATE_TOOLS_DIR, default
~/.cache/hydra-gates/tools) and any other version is refused. Set
HYDRA_GATE_SIG_NO_INSTALL=1 to forbid the install.

Five lizard traps are handled here:
  * PHP parameter counts: lizard's PHP reader keeps only the last parameter in
    `parameters`. The count is the number of unique `$names` in `long_name`.
  * Vue files: only the <script> blocks are read, with the file's own line
    numbers. lizard's Vue reader tokenises the template too, so a `=>` in a
    template handler or a quote in an HTML comment hid every unit of a file.
  * `get()` / `set()` method shorthand made lizard's JavaScript and TypeScript
    readers drop every unit of the file; the name is aliased while lizard reads.
  * PHP decision points that branch nothing: a named argument `case:` was read
    as a switch case and the `?` of a nullable type as a ternary; both are
    blanked before lizard reads the file.
  * Crashes: lizard raises on some files (a Vue component in openconnector).
    Each file is analysed on its own with a time limit, and a file lizard
    cannot read is listed as skipped, never silently dropped.

Python methods do not count `self` or `cls` as a parameter.

Usage:
    check_sig_maintainability.py ratchet <app-dir> --base-ref REF
    check_sig_maintainability.py report  <app-dir> [--json FILE] [--md FILE]
                                         [--profile four-star|five-star]

Output ends in one of
    [gate-122] sig-maintainability: checked U changed unit(s) in F file(s), ...
    [gate-122] sig-maintainability: FAIL: N finding(s) ...
    [gate-122] sig-maintainability: report: ...
Exit status: 0 clean (or a report), 1 findings, 2 an unknown profile,
3 the base does not resolve, 4 nothing to judge, 5 a pinned tool is unavailable. A traceback is exit 1 with
no summary line, which the runner reports as WIRING, never as a finding.
"""
import argparse
import collections
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile

GATE = "[gate-122] sig-maintainability"
LIZARD_VERSION = "1.24.3"
# Raised whenever UnitReader reads the same source into different units, so
# a unit cache written by an older reader is not reused.
UNIT_READER_VERSION = 2
# The languages whose unit checks (size, complexity, interfacing) each reader
# version measures differently from the version before it.
UNIT_READER_RE_MEASURED = {
    2: ("vue", "javascript", "typescript"),  # Vue <script> extraction, get/set shorthand
}
JSCPD_VERSION = "4.0.5"

LANG_OF_EXT = {
    ".php": "php",
    ".js": "javascript", ".mjs": "javascript", ".cjs": "javascript", ".jsx": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".vue": "vue",
    ".py": "python",
}

# Ratchet bounds: a changed unit is a finding ABOVE these.
# The five-star unit bounds every new or changed unit is held to (Ruben, 14 Dec 2026): at most 15 code
# lines, McCabe at most 5, at most 2 parameters (PHP constructors left out, see is_constructor). A value is
# a finding ABOVE its bound. Override per run with --max-nloc / --max-ccn / --max-params or HYDRA_GATE_SIG_MAX_NLOC /
# HYDRA_GATE_SIG_MAX_CCN / HYDRA_GATE_SIG_MAX_PARAMS (the flag wins).
RATCHET = {"nloc": 15, "ccn": 5, "params": 2}
RATCHET_ENV = {"nloc": "HYDRA_GATE_SIG_MAX_NLOC", "ccn": "HYDRA_GATE_SIG_MAX_CCN", "params": "HYDRA_GATE_SIG_MAX_PARAMS"}


def ratchet_bounds(args=None):
    """The ratchet bounds for this run and their finding labels: flag, else environment, else RATCHET."""
    bounds = {}
    for key, default in RATCHET.items():
        value = getattr(args, f"max_{key}", None) if args is not None else None
        if value is None:
            value = os.environ.get(RATCHET_ENV[key]) or None
        bounds[key] = int(value) if value is not None else default
    labels = {"nloc": f"NLOC > {bounds['nloc']}", "ccn": f"McCabe > {bounds['ccn']}",
              "params": f"{bounds['params'] + 1} or more parameters"}
    return bounds, labels
DUP_MIN_LINES = 6
VUE_PIECES_ASSUMPTION = ("Vue duplication treats template, script and style as separate pieces, so no 6-line "
                         "window crosses a block boundary. This is our assumption until a real Sigrid scan confirms it.")

# Star bands, per language: for each level, the max share of unit LOC strictly
# above each bound. 4 stars is the SIG/TUV NORD CERT Guidance for Producers
# v18.1 (31 March 2026, the 2026 model). SIG publishes no other level, so 5, 3
# and 2 stars apply the band-to-4-star ratios of Alves, Correia and Visser 2011
# (Table III) to the v18.1 limits, and duplication the Heitlager 2007 band
# ratios. Worse than 2 stars is 1 star. Volume is not rated since v18.1.
BOUNDS = {
    "unit_size": (15, 30, 60),
    "unit_complexity": (5, 10, 25),
    "unit_interfacing": (2, 4, 6),  # 3+, 5+, 7+ parameters
    "module_coupling": (10, 20, 50),
}
STAR_BANDS = {
    "unit_size": {5: (.360, .170, .055), 4: (.480, .242, .091), 3: (.630, .347, .154), 2: (.847, .490, .253)},
    "unit_complexity": {5: (.158, .044, .005), 4: (.207, .075, .011), 3: (.277, .106, .017), 2: (.346, .132, .027)},
    "unit_interfacing": {5: (.125, .025, .006), 4: (.154, .034, .009), 3: (.183, .048, .014), 2: (.260, .072, .021)},
    "module_coupling": {5: (.074, .033, .012), 4: (.097, .053, .018), 3: (.107, .059, .023), 2: (.130, .080, .038)},
    "duplication": {5: .035, 4: .058, 3: .116, 2: .230},
}
# Component independence (a minimum) and entanglement have a published 4-star
# limit only. 5 stars halves the exposed share (1 - independence) and the
# entanglement limit; below 4 stars no level is estimated, shown as "<4".
INDEPENDENCE_BANDS = {5: .973, 4: .945}
ENTANGLEMENT_BANDS = {5: .0375, 4: .075}
BELOW_FOUR = "<4"


def band_limits(level):
    """{property: [(bound, cap), ...]} of one star level."""
    return {prop: list(zip(BOUNDS[prop], STAR_BANDS[prop][level])) for prop in BOUNDS}


def stars_of(kind, share, index=None):
    """The star level (5 to 1) one measured share earns. Independence and
    entanglement have no level under 4, so they return 5, 4 or "<4"."""
    if kind == "component_independence":
        return next((lvl for lvl in (5, 4) if share >= INDEPENDENCE_BANDS[lvl]), BELOW_FOUR)
    if kind == "component_entanglement":
        return next((lvl for lvl in (5, 4) if share <= ENTANGLEMENT_BANDS[lvl]), BELOW_FOUR)
    bands = STAR_BANDS[kind]
    caps = {lvl: bands[lvl] if index is None else bands[lvl][index] for lvl in bands}
    return next((lvl for lvl in (5, 4, 3, 2) if share <= caps[lvl]), 1)


LIMITS = band_limits(4)


def star_bands():
    """Every star level of every check, for readers that show the thresholds next to a value.
    Shares are the maximum share above each bound; independence is a minimum share."""
    bands = {prop: {"bounds": list(BOUNDS[prop]), **{str(lvl): list(caps) for lvl, caps in STAR_BANDS[prop].items()}}
             for prop in BOUNDS}
    bands["duplication"] = {str(lvl): cap for lvl, cap in STAR_BANDS["duplication"].items()}
    bands["component_independence"] = {str(lvl): cap for lvl, cap in INDEPENDENCE_BANDS.items()}
    bands["component_entanglement"] = {str(lvl): cap for lvl, cap in ENTANGLEMENT_BANDS.items()}
    return bands
DUPLICATION_LIMIT = STAR_BANDS["duplication"][4]
INDEPENDENCE_MIN = INDEPENDENCE_BANDS[4]
ENTANGLEMENT_LIMIT = ENTANGLEMENT_BANDS[4]
GUIDANCE = "SIG/TUV NORD CERT Guidance for Producers v18.1"


PROFILES = {
    "four-star": {
        "stars": "4-star",
        "source": f"{GUIDANCE}, 4 stars",
        "limits": LIMITS,
        "duplication": DUPLICATION_LIMIT,
        "independence_min": INDEPENDENCE_MIN,
        "entanglement": ENTANGLEMENT_LIMIT,
    },
    "five-star": {
        "stars": "5-star",
        "source": f"5-star limits derived from the {GUIDANCE} 4-star limits with the band ratios of "
                  "Alves, Correia and Visser 2011; independence and entanglement at half the exposed share "
                  "(SIG publishes no 5-star limits)",
        "limits": band_limits(5),
        "duplication": STAR_BANDS["duplication"][5],
        "independence_min": INDEPENDENCE_BANDS[5],
        "entanglement": ENTANGLEMENT_BANDS[5],
    },
}
DEFAULT_PROFILE = "four-star"

TEST_PATTERNS = [
    r".*/tests?/.*", r".*/__tests__/.*", r".*/__mocks__/.*", r".*/e2e/.*",
    r".*[.](spec|test)[.](js|mjs|cjs|jsx|ts|tsx)",
    r".*/test_[^/]*[.]py", r".*/[^/]*_test[.]py", r".*/conftest[.]py",
]
NEXTCLOUD_EXCLUDES = [r"/js/.*", r"/l10n/.*"]

FILE_TIMEOUT = int(os.environ.get("HYDRA_GATE_SIG_FILE_TIMEOUT", "30"))


# --------------------------------------------------------------------------
# scope
# --------------------------------------------------------------------------

def _scalar(text):
    text = re.sub(r"\s+#.*$", "", text.strip()).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    return text


def _inline_list(text):
    inner = re.sub(r"\s+#.*$", "", text.strip()).strip()
    if not (inner.startswith("[") and inner.endswith("]")):
        return None
    inner = inner[1:-1].strip()
    return [_scalar(x) for x in re.findall(r"""("[^"]*"|'[^']*'|[^,]+)""", inner)] if inner else []


def scope_file_components(app):
    """The component definition of the analysis scope file (sigrid.yaml or
    sigrid.yml), as {"components": [{"name", "include", "exclude"}]},
    {"component_base_dirs": [...]} or {"component_depth": n}, or None when
    it declares none. With more than one, `components:` wins over
    `component_base_dirs`, which wins over `component_depth`."""
    for fname in ("sigrid.yaml", "sigrid.yml"):
        path = os.path.join(app, fname)
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="replace") as fh:
                lines = fh.read().splitlines()
            break
    else:
        return None
    found, i = {}, 0

    def block_list(start):
        """Items of the `- x` list that follows a key at column 0."""
        out, j = [], start
        while j < len(lines) and (not lines[j].strip() or lines[j].startswith((" ", "\t", "-"))
                                  or lines[j].lstrip().startswith("#")):
            m = re.match(r"^\s*-\s+(.*)$", lines[j])
            if m:
                out.append(_scalar(m.group(1)))
            j += 1
        return out, j

    while i < len(lines):
        line = lines[i]
        m = re.match(r"^(component_depth|component_base_dirs|components):(.*)$", line)
        if not m:
            i += 1
            continue
        key, rest = m.group(1), m.group(2)
        if key == "component_depth":
            value = _scalar(rest)
            if value.isdigit() and int(value) > 0:
                found[key] = int(value)
            i += 1
        elif key == "component_base_dirs":
            items = _inline_list(rest)
            if items is None:
                items, i = block_list(i + 1)
            else:
                i += 1
            found[key] = [d.strip("/") for d in items]
        else:
            comps, cur, field, i = [], None, None, i + 1
            while i < len(lines) and (not lines[i].strip() or lines[i].startswith((" ", "\t", "-"))
                                      or lines[i].lstrip().startswith("#")):
                s = lines[i].strip()
                i += 1
                if not s or s.startswith("#"):
                    continue
                n = re.match(r"^-\s+name:\s*(.*)$", s)
                if n:
                    cur = {"name": _scalar(n.group(1)), "include": [], "exclude": []}
                    comps.append(cur)
                    field = None
                    continue
                f = re.match(r"^(?:-\s+)?(include|exclude):(.*)$", s)
                if f and cur is not None:
                    field = f.group(1)
                    items = _inline_list(f.group(2))
                    cur[field].extend(items or [])
                    continue
                if field and s.startswith("- ") and cur is not None:
                    cur[field].append(_scalar(s[2:]))
            found[key] = comps
    if found.get("components"):
        return {"components": [{"name": c["name"], "include": [re.compile(p) for p in c["include"]],
                                "exclude": [re.compile(p) for p in c["exclude"]]} for c in found["components"]]}
    if "component_base_dirs" in found:
        return {"component_base_dirs": found["component_base_dirs"]}
    if "component_depth" in found:
        return {"component_depth": found["component_depth"]}
    return None


ROOT_FILES = "Root files"
UNASSIGNED = "(no component)"


def scope_component_factory(definition):
    """(description, component_of) for a scope file's component definition,
    following the analysis scope documentation:
      components:           a file belongs to the first component whose
                            `include` regex matches "/" + its path and whose
                            `exclude` does not; other files belong to none.
      component_base_dirs:  every subdirectory of a listed base directory is
                            a component ("" is the repository root). The
                            deepest base that holds a file wins; files
                            directly in the root form "Root files", files
                            directly in another base belong to that base,
                            and files under no base to their top-level
                            directory.
      component_depth:      every directory at that depth is a component;
                            a file above it belongs to its own directory,
                            or to "Root files"."""
    if "components" in definition:
        comps = definition["components"]

        def by_pattern(rel):
            probe = "/" + rel
            for c in comps:
                if any(p.fullmatch(probe) for p in c["include"]) and not any(p.fullmatch(probe) for p in c["exclude"]):
                    return c["name"]
            return UNASSIGNED
        return "scope file components", by_pattern
    if "component_base_dirs" in definition:
        bases = sorted(set(definition["component_base_dirs"]), key=lambda b: (-len(b), b))

        def by_base(rel):
            for b in bases:
                if b and not rel.startswith(b + "/"):
                    continue
                rest = rel[len(b) + 1:] if b else rel
                if "/" in rest:
                    sub = rest.split("/")[0]
                    return f"{b}/{sub}" if b else sub
                return b or ROOT_FILES
            return rel.split("/")[0] if "/" in rel else ROOT_FILES
        return "scope file component_base_dirs " + json.dumps(definition["component_base_dirs"]), by_base
    depth = definition["component_depth"]

    def by_depth(rel):
        dirs = rel.split("/")[:-1]
        return "/".join(dirs[:depth]) if dirs else ROOT_FILES
    return f"scope file component_depth {depth}", by_depth


COMPONENTS_FROM_SCOPE = False
# How a language whose modules all fall into one component enters the rating:
# "unrated" (default, since 17 Nov 2026) leaves its independence and
# entanglement out; "trivial" rates them as the estimator did before, fully
# independent and not entangled, the counting floors recorded until then hold.
SINGLE_COMPONENT = "unrated"
SINGLE_COMPONENT_MODES = ("unrated", "trivial")


def sigrid_yaml_excludes(app):
    """Top-level `exclude:` regexes of sigrid.yaml / sigrid.yml, if present."""
    for name in ("sigrid.yaml", "sigrid.yml"):
        path = os.path.join(app, name)
        if not os.path.isfile(path):
            continue
        out, inside = [], False
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if re.match(r"^exclude:\s*$", line):
                    inside = True
                    continue
                if inside:
                    m = re.match(r"^\s+-\s+[\"']?(.+?)[\"']?\s*$", line)
                    if m:
                        out.append(m.group(1))
                    elif line.strip() and not line.startswith((" ", "\t", "#")):
                        inside = False
        return out
    return []


class Scope:
    def __init__(self, app):
        pats = SIGRID_DEFAULT_EXCLUDES + NEXTCLOUD_EXCLUDES + sigrid_yaml_excludes(app)
        self.exclude = [re.compile(p) for p in pats]
        self.tests = [re.compile(p) for p in TEST_PATTERNS]

    def language(self, rel):
        lang = LANG_OF_EXT.get(os.path.splitext(rel)[1].lower())
        if not lang:
            return None
        probe = "/" + rel
        if any(p.fullmatch(probe) for p in self.exclude):
            return None
        if any(p.fullmatch(probe) for p in self.tests):
            return None
        return lang


def tracked_files(app):
    rc, out = git(app, "ls-files", "-z")
    if rc == 0:
        return [p for p in out.split("\0") if p]
    found = []
    for root, dirs, files in os.walk(app):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "vendor")]
        for fn in files:
            found.append(os.path.relpath(os.path.join(root, fn), app))
    return found


def production_files(app, scope):
    """{rel path: language} for every measured file in the working tree."""
    out = {}
    for rel in tracked_files(app):
        lang = scope.language(rel)
        if lang and os.path.isfile(os.path.join(app, rel)):
            out[rel] = lang
    return out


def git(app, *args):
    p = subprocess.run(["git", "-c", "safe.directory=*", *args], cwd=app,
                       capture_output=True, text=True, errors="replace")
    return p.returncode, p.stdout


# --------------------------------------------------------------------------
# tools
# --------------------------------------------------------------------------

def tools_dir():
    base = os.environ.get("HYDRA_GATE_TOOLS_DIR") or os.path.join(
        os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache"),
        "hydra-gates", "tools")
    return base


def may_install():
    return os.environ.get("HYDRA_GATE_SIG_NO_INSTALL", "0") != "1"


def load_lizard():
    """Import lizard at the pinned version, installing it into the tool cache
    when allowed. Returns (module, None) or (None, reason)."""
    target = os.path.join(tools_dir(), f"lizard-{LIZARD_VERSION}")
    if os.path.isdir(target):
        sys.path.insert(0, target)
    try:
        import lizard  # noqa: F401
    except ImportError:
        lizard = None
    if lizard is not None and getattr(lizard, "version", "") == LIZARD_VERSION:
        return lizard, None
    if lizard is not None:
        found = getattr(lizard, "version", "?")
        for name in [m for m in sys.modules if m == "lizard" or m.startswith(("lizard_", "lizard."))]:
            del sys.modules[name]
        if target in sys.path:
            return None, f"lizard {found} is importable but {LIZARD_VERSION} is pinned; remove {target} and retry"
    if not may_install():
        return None, f"lizard {LIZARD_VERSION} is not installed and HYDRA_GATE_SIG_NO_INSTALL=1 forbids installing it"
    os.makedirs(target, exist_ok=True)
    p = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                        "--no-input", "--target", target, f"lizard=={LIZARD_VERSION}"],
                       capture_output=True, text=True)
    if p.returncode != 0:
        shutil.rmtree(target, ignore_errors=True)
        return None, f"pip could not install lizard=={LIZARD_VERSION}: {(p.stderr or p.stdout).strip()[-300:]}"
    sys.path.insert(0, target)
    try:
        import lizard
    except ImportError as e:
        return None, f"lizard installed into {target} but does not import: {e}"
    if getattr(lizard, "version", "") != LIZARD_VERSION:
        return None, f"imported lizard {getattr(lizard, 'version', '?')} from {lizard.__file__}, not the pinned {LIZARD_VERSION}"
    return lizard, None


def find_jscpd():
    """Path to a jscpd binary at the pinned version, or (None, reason)."""
    env = os.environ.get("HYDRA_GATE_JSCPD")
    target = os.path.join(tools_dir(), f"jscpd-{JSCPD_VERSION}")
    exe = env or os.path.join(target, "node_modules", ".bin", "jscpd")
    if not os.path.isfile(exe):
        if env:
            return None, f"HYDRA_GATE_JSCPD={env} does not exist"
        if not shutil.which("npm"):
            return None, "npm is not on PATH, so jscpd cannot be installed"
        if not may_install():
            return None, f"jscpd {JSCPD_VERSION} is not installed and HYDRA_GATE_SIG_NO_INSTALL=1 forbids installing it"
        os.makedirs(target, exist_ok=True)
        p = subprocess.run(["npm", "install", "--silent", "--no-audit", "--no-fund", "--ignore-scripts",
                            "--prefix", target, f"jscpd@{JSCPD_VERSION}"], capture_output=True, text=True)
        if p.returncode != 0 or not os.path.isfile(exe):
            return None, f"npm could not install jscpd@{JSCPD_VERSION}: {(p.stderr or p.stdout).strip()[-300:]}"
    p = subprocess.run([exe, "--version"], capture_output=True, text=True)
    found = (p.stdout or "").strip().splitlines()[-1:] or ["?"]
    if found[0] != JSCPD_VERSION:
        return None, f"{exe} reports jscpd {found[0]}, not the pinned {JSCPD_VERSION}"
    return exe, None


# --------------------------------------------------------------------------
# units
# --------------------------------------------------------------------------

class _Timeout(Exception):
    pass


def _alarm(_sig, _frame):
    raise _Timeout()


def unit_params(lang, func):
    if lang == "php":
        # lizard's PHP reader keeps only the last parameter; long_name lists each $name twice.
        return len(set(re.findall(r"\$\w+", func.long_name)))
    params = list(func.parameters)
    if lang == "python" and params and params[0] in ("self", "cls"):
        params = params[1:]
    return len(params)


VUE_BLOCK = re.compile(r"<!--.*?--!?>|<script\b[^>]*>(.*?)</script\b[^>]*>", re.S | re.I)
ACCESSOR_SHORTHAND = re.compile(r"(?<![\w$.])(get|set)(?=\s*\()")
ACCESSOR_ALIAS = "__sig_accessor_"
# Two PHP tokens lizard's PHP reader counts as decision points although they
# branch nothing (measured on lizard 1.24.3): a named argument called `case`
# (`$this->agrees(case: $row)`) is read as a switch `case`, and the `?` of a
# nullable type (`?array $x`, `): ?string`) as a ternary. Both are blanked to
# same-length text before lizard reads PHP, so line and column numbers hold.
# A real `case X:` has a value before its colon and a real ternary follows an
# expression, never `(`, `,`, `):` or a property modifier, so neither matches.
PHP_NAMED_CASE = re.compile(r"([(,]\s*)case(\s*:(?!:))")
PHP_NULLABLE_TYPE = re.compile(
    r"((?:[(,]|\)\s*:|\b(?:public|protected|private|readonly|var|static))\s*)\?(?=\s*[A-Za-z_\\])"
)


def vue_script(code):
    """The <script> blocks of a Vue SFC as (text, extension for lizard). Every
    character outside them is dropped except newlines, so a unit keeps the
    line numbers of the file itself. Template, style and HTML comments never
    reach lizard."""
    out, pos = [], 0
    for m in VUE_BLOCK.finditer(code):
        out.append("\n" * code.count("\n", pos, m.start(1) if m.group(1) is not None else m.end()))
        if m.group(1) is not None:
            out.append(m.group(1))
            out.append("\n" * code.count("\n", m.end(1), m.end()))
        pos = m.end()
    out.append("\n" * code.count("\n", pos))
    return "".join(out), ".ts"


class UnitReader:
    """lizard units of one file. Two lizard traps are worked around before
    lizard reads the code:
      * A Vue file is cut down to its <script> blocks (vue_script). lizard's
        own Vue reader tokenises the whole file, so a `=>` in a template
        handler, or a quote in an HTML comment, can hide every unit, and it
        numbers units from the <script> tag rather than the file.
      * Method shorthand named get or set (`get() {}`, a computed proxy) makes
        lizard's JavaScript and TypeScript readers drop every unit of the
        file. The name is aliased for lizard and restored in the result."""

    def __init__(self, lizard):
        self.analyzer = lizard.FileAnalyzer(lizard.get_extensions([]))
        self.skipped = []

    def units(self, rel, lang, code):
        """Units of one file's source. A file lizard cannot read is recorded in
        self.skipped and yields no units."""
        name = rel
        if lang == "vue":
            code, ext = vue_script(code)
            name = rel + ext
        if lang in ("vue", "javascript", "typescript"):
            code = ACCESSOR_SHORTHAND.sub(ACCESSOR_ALIAS + r"\1", code)
        if lang == "php":
            code = PHP_NAMED_CASE.sub(r"\1kase\2", code)
            code = PHP_NULLABLE_TYPE.sub(r"\1 ", code)
        use_alarm = hasattr(signal, "SIGALRM")
        if use_alarm:
            old = signal.signal(signal.SIGALRM, _alarm)
            signal.alarm(FILE_TIMEOUT)
        try:
            info = self.analyzer.analyze_source_code(name, code)
        except _Timeout:
            self.skipped.append({"file": rel, "reason": f"lizard did not finish within {FILE_TIMEOUT}s"})
            return []
        except Exception as e:  # lizard raises on some inputs; one file must not sink the run
            self.skipped.append({"file": rel, "reason": f"lizard raised {type(e).__name__}: {str(e)[:160]}"})
            return []
        finally:
            if use_alarm:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old)
        out = []
        for f in info.function_list:
            out.append({
                "file": rel, "lang": lang, "name": f.name.replace(ACCESSOR_ALIAS, ""),
                "start": f.start_line, "end": f.end_line,
                "nloc": f.nloc, "ccn": f.cyclomatic_complexity, "params": unit_params(lang, f),
            })
        return out


class ScanUnitReader(UnitReader):
    """UnitReader with the PHP unit counting of the external maintainability scan,
    as fitted on a reference snapshot of openregister (its
    tools/sig/estimator-fit-2026-12.md):
      * a unit's size is every line from its signature to its closing brace
        (blank and comment lines inside the body included), not lizard's code lines;
      * the file's code outside every unit is one more unit, named "<file>",
        McCabe 1, no parameters (the scan lists appinfo/routes.php and interface
        files as units);
      * each `??` or `??=` is one more decision point (lizard counts none; McCabe
        counts a short-circuit operator).
    The unit ratchet keeps the plain UnitReader, so its baseline stays comparable."""

    def units(self, rel, lang, code):
        base = super().units(rel, lang, code)
        if lang != "php":
            return base
        lines = code.split("\n")
        out = []
        for u in base:
            body = "\n".join(lines[u["start"] - 1:u["end"]])
            out.append(dict(u, nloc=u["end"] - u["start"] + 1, ccn=u["ccn"] + body.count("??")))
        rest = len(code_lines(code, lang)) - sum(u["nloc"] for u in base)
        if rest > 0:
            out.append({"file": rel, "lang": lang, "name": "<file>", "start": 1, "end": len(lines),
                        "nloc": rest, "ccn": 1, "params": 0})
        return out


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


# --------------------------------------------------------------------------
# duplication
# --------------------------------------------------------------------------

JSCPD_HEAP = "--max-old-space-size=8192"


def jscpd_env():
    """The environment jscpd runs in: node's default heap runs out on a large
    repository, so the heap is raised to 8 GB on top of any NODE_OPTIONS."""
    env = dict(os.environ)
    env["NODE_OPTIONS"] = f"{env.get('NODE_OPTIONS', '')} {JSCPD_HEAP}".strip()
    return env


def run_jscpd(app, exe, files):
    """Clone pairs among `files` (repo-relative), as a list of
    {"a": (file, start, end), "b": (file, start, end), "lines": n, "code": {file: set}}.

    jscpd matches tokens and skips comments, so a reported fragment can span a
    docblock, and its first and last line may match only in part. SIG counts
    code lines repeated literally modulo whitespace, so the code lines of both
    fragments are paired in order and only the pairs that are equal without
    whitespace count. A clone is kept when at least 6 lines do, and "code"
    holds those line numbers per fragment."""
    if not files:
        return []
    out_dir = tempfile.mkdtemp(prefix="sig-jscpd-")
    try:
        cmd = [exe, "--silent", "--reporters", "json", "--output", out_dir,
               "--min-lines", str(DUP_MIN_LINES), "--min-tokens", "30", "--mode", "weak", *files]
        p = subprocess.run(cmd, cwd=app, capture_output=True, text=True, env=jscpd_env())
        report = os.path.join(out_dir, "jscpd-report.json")
        if not os.path.isfile(report):
            raise RuntimeError(f"jscpd exited {p.returncode} without a report: {(p.stderr or p.stdout).strip()[-300:]}")
        with open(report) as fh:
            data = json.load(fh)
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)
    code, text = {}, {}

    def code_in(occ):
        f, s, e = occ
        if f not in code:
            lang = LANG_OF_EXT.get(os.path.splitext(f)[1].lower(), "")
            text[f] = read_text(os.path.join(app, f)).splitlines()
            code[f] = code_lines("\n".join(text[f]), lang)
        return [n for n in range(s, e + 1) if n in code[f]]

    def literal_pairs(occ_a, occ_b):
        same_a, same_b = set(), set()
        for na, nb in zip(code_in(occ_a), code_in(occ_b)):
            if "".join(text[occ_a[0]][na - 1].split()) == "".join(text[occ_b[0]][nb - 1].split()):
                same_a.add(na)
                same_b.add(nb)
        return same_a, same_b

    clones = []
    for d in data.get("duplicates", []):
        a, b = d["firstFile"], d["secondFile"]
        occ_a = (os.path.relpath(os.path.join(app, a["name"]), app), a["start"], a["end"])
        occ_b = (os.path.relpath(os.path.join(app, b["name"]), app), b["start"], b["end"])
        code_a, code_b = literal_pairs(occ_a, occ_b)
        if len(code_b) < DUP_MIN_LINES:
            continue
        clones.append({"a": occ_a, "b": occ_b, "lines": len(code_b), "code": {occ_a: code_a, occ_b: code_b}})
    return clones


def code_lines(text, lang):
    """Line numbers (1-based) holding code: not blank, not a comment-only line.
    In a Vue file an HTML comment (`<!-- ... -->`, such as the SPDX header) is a comment too.
    In PHP a line starting with `#[` is an attribute, so code."""
    lines = set()
    in_block = in_html = False
    hash_comments = lang in ("python", "php")
    for i, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if lang == "vue" and (in_html or s.startswith("<!--")):
            in_html = "-->" not in s[4 if s.startswith("<!--") else 0:]
            if in_html or not s.rsplit("-->", 1)[1].strip():
                continue
            s = s.rsplit("-->", 1)[1].strip()
        if in_block:
            if "*/" in s:
                in_block = False
                s = s.split("*/", 1)[1].strip()
            else:
                continue
        if not s:
            continue
        if s.startswith("/*"):
            if "*/" not in s[2:]:
                in_block = True
                continue
            s = s[s.index("*/", 2) + 2:].strip()
            if not s:
                continue
        attribute = lang == "php" and s.startswith("#[")
        if s.startswith("//") or (hash_comments and s.startswith("#") and not attribute) or s.startswith("*"):
            continue
        lines.add(i)
    return lines


# --------------------------------------------------------------------------
# report
# --------------------------------------------------------------------------

def profile(units, key, limits, kind):
    """One row per bound: the share of unit LOC above it, the profile's limit,
    and the star level the share earns."""
    total = sum(u["nloc"] for u in units) or 1
    rows = []
    for i, (bound, cap) in enumerate(limits):
        loc = sum(u["nloc"] for u in units if u[key] > bound)
        share = loc / total
        rows.append({"above": bound, "share": round(share, 4), "loc": loc, "limit": cap, "ok": share <= cap,
                     "stars": stars_of(kind, round(share, 4), i)})
    return rows


def worst(units, key, n=8):
    ranked = sorted(units, key=lambda u: (-u[key], u["file"], u["start"]))[:n]
    return [f"{u['file']}:{u['start']} {u['name']} ({u[key]})" for u in ranked]


SFC_OPEN = re.compile(r"^<([a-zA-Z][\w-]*)\b")


def sfc_pieces(lines, code):
    """The code lines of a Vue file as one sorted list per piece: the inside
    of each top-level block (template, script, style, custom blocks) and each
    run of lines between blocks. The block's own tag lines are in no piece.
    A top-level tag starts in the first column, so an indented nested
    `<template>` stays inside its block. Boundaries are read from `lines`, so
    they hold when `code` leaves the tag lines out."""
    pieces, current, block = [], [], None
    for n, s in enumerate(lines, 1):
        opened = SFC_OPEN.match(s) if block is None else None
        if opened:
            pieces.append(current)
            current = []
            name = opened.group(1)
            if f"</{name}" not in s and not s.rstrip().endswith("/>"):
                block = name
        elif block is not None and re.match(rf"^</{re.escape(block)}\s*>", s):
            pieces.append(current)
            current, block = [], None
        elif n in code:
            current.append(n)
    pieces.append(current)
    return [p for p in pieces if p]


def dup_windows(lines, code, lang=None):
    """SIG's duplication windows of one file: (index, key, line numbers) for
    every run of DUP_MIN_LINES consecutive code lines, keyed by the lines
    without whitespace. `lines` is the file's text split into lines, `code`
    the line numbers code_lines() returns. Windows made only of brackets are
    skipped. In a Vue file no window crosses a block boundary (sfc_pieces),
    which is VUE_PIECES_ASSUMPTION."""
    pieces = sfc_pieces(lines, code) if lang == "vue" else [sorted(code)]
    index = 0
    for piece in pieces:
        seq = [(n, "".join(lines[n - 1].split())) for n in piece]
        for i in range(len(seq) - DUP_MIN_LINES + 1):
            win = seq[i:i + DUP_MIN_LINES]
            key = tuple(t for _n, t in win)
            if not all(len(t) <= 2 for t in key):
                yield index + i, key, [n for n, _t in win]
        index += len(seq)


def duplication_profile(app, clones, files_by_lang, limit=DUPLICATION_LIMIT):
    """Redundant code lines per language, two ways.

    "duplication" follows SIG's definition directly: every window of 6
    consecutive code lines, compared without whitespace, that already occurred
    earlier in a file of the same language makes its lines redundant (so N
    copies count N-1 times). Windows made only of brackets are skipped.

    "duplication_jscpd" is the cross-check from jscpd's clone pairs: the
    literally equal code lines of each pair's second occurrence. jscpd reports
    clones pairwise and needs 30 tokens, so it finds fewer clones than SIG."""
    lines_of, code = {}, {}
    for rel, lang in files_by_lang.items():
        text = read_text(os.path.join(app, rel))
        lines_of[rel] = text.splitlines()
        code[rel] = code_lines(text, lang)
    windows = collections.defaultdict(dict)
    redundant = collections.defaultdict(set)
    for rel in sorted(files_by_lang):
        seen = windows[files_by_lang[rel]]
        for i, key, nums in dup_windows(lines_of[rel], code[rel], files_by_lang[rel]):
            if key in seen and seen[key] != (rel, i):
                redundant[rel].update(nums)
            else:
                seen.setdefault(key, (rel, i))
    by_jscpd = collections.defaultdict(set)
    for c in clones:
        f = c["b"][0]
        if f in code:
            by_jscpd[f].update(c["code"][c["b"]])

    def row(dup, total):
        share = dup / total if total else 0.0
        return {"code_lines": total, "redundant_lines": dup, "share": round(share, 4),
                "limit": limit, "ok": share <= limit, "stars": stars_of("duplication", round(share, 4))}
    out = {}
    for lang in sorted(set(files_by_lang.values())):
        files = [f for f, lg in files_by_lang.items() if lg == lang]
        total = sum(len(code[f]) for f in files)
        out[lang] = (row(sum(len(redundant[f]) for f in files), total),
                     row(sum(len(by_jscpd[f]) for f in files), total))
    return out


# ---- module structure ------------------------------------------------------

def php_source_roots(app, files):
    """Directory prefixes ("lib/", "src/Base/", "" for the root) that hold the
    measured PHP: the PSR-4 roots of composer.json's `autoload` (autoload-dev
    is test code), else lib/, else src/, whichever holds PHP first."""
    roots = []
    try:
        with open(os.path.join(app, "composer.json"), encoding="utf-8") as fh:
            psr4 = (json.load(fh).get("autoload") or {}).get("psr-4") or {}
    except (OSError, ValueError, AttributeError):
        psr4 = {}
    if isinstance(psr4, dict):
        for dirs in psr4.values():
            for d in [dirs] if isinstance(dirs, str) else dirs if isinstance(dirs, list) else []:
                d = re.sub(r"^(\./)+", "", str(d).strip()).strip("/")
                if d in ("", "."):
                    d = ""
                roots.append(f"{d}/" if d else "")
    if roots:
        return sorted(set(roots))
    php = [f for f, lg in files.items() if lg == "php"]
    for d in ("lib/", "src/"):
        if any(f.startswith(d) for f in php):
            return [d]
    return ["lib/"]


def php_dependencies(app, files):
    """{module: set(modules it depends on)} for PHP files that declare a class
    in a namespace. Dependencies are `use` imports, fully-qualified names, and
    bare class names resolved in the file's own namespace. The namespace
    declaration itself is not a reference: lib/Db/Mapper/Handler.php in
    namespace ...\\Db\\Mapper does not depend on lib/Db/Mapper.php."""
    fqcn, ns_of, srcs = {}, {}, {}
    for rel in files:
        src = read_text(os.path.join(app, rel))
        m = re.search(r"^namespace\s+([^;]+);", src, re.M)
        if not m:
            continue
        ns = m.group(1).strip()
        ns_of[rel] = ns
        srcs[rel] = re.sub(r"^namespace\s+[^;]+;", "", re.sub(r"/\*.*?\*/|//[^\n]*", "", src, flags=re.S), count=1, flags=re.M)
        fqcn[f"{ns}\\{os.path.basename(rel)[:-4]}"] = rel
    deps = {}
    for rel, body in srcs.items():
        targets = set()
        for imp in re.findall(r"^use\s+([^;]+);", body, re.M):
            prefix = ""
            group = re.match(r"(.*)\\\{(.*)\}$", imp.strip())
            parts = group.group(2).split(",") if group else imp.split(",")
            if group:
                prefix = group.group(1).strip().lstrip("\\") + "\\"
            for part in parts:
                name = prefix + part.strip().split(" as ")[0].strip().lstrip("\\")
                if name in fqcn:
                    targets.add(fqcn[name])
        for ident in set(re.findall(r"\b([A-Z][A-Za-z0-9_]*)\b", body)):
            t = fqcn.get(f"{ns_of[rel]}\\{ident}")
            if t:
                targets.add(t)
        for fq in re.findall(r"\\?([A-Z][A-Za-z0-9_]*(?:\\[A-Za-z0-9_]+)+)", body):
            if fq in fqcn:
                targets.add(fqcn[fq])
        deps[rel] = targets - {rel}
    return deps


def python_module_names(app, rel):
    """The dotted names a Python file is importable under: its path from the
    repository root, and its name below the outermost directory that holds an
    __init__.py (src/openzaak/utils.py is openzaak.utils). The second is None
    for a file outside any package."""
    parts = rel[:-3].split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    path_name = ".".join(parts)
    dirs = rel.split("/")[:-1]
    top = len(dirs)
    while top > 0 and os.path.isfile(os.path.join(app, *dirs[:top], "__init__.py")):
        top -= 1
    package_name = ".".join(parts[top:]) if top < len(dirs) else None
    return path_name, package_name


def strip_php(src):
    """PHP source without comments and string contents (for call-site counting)."""
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"(?m)(^|[^:])//[^\n]*", r"\1", src)
    src = re.sub(r"(?m)^\s*#(?!\[)[^\n]*", "", src)
    src = re.sub(r"'(?:\\.|[^'\\])*'", "''", src)
    return re.sub(r'"(?:\\.|[^"\\])*"', '""', src)


def php_call_fan_in(app, files, mode="props", consts=True):
    """{module: fan-in} counted per incoming call site, as the external scan counts
    module coupling (openregister tools/sig/estimator-fit-2026-12.md): every `new X(`, `X::m(`,
    `X::CONST` (consts), `parent::m(`, `$this->m(` into an inherited method, and
    `$this->prop->m(` where prop is a typed property or promoted parameter and m is
    a method X (or a parent of X) declares, in another file. mode "declared" also
    resolves typed parameters and `$x = new X` locals; "magic" also counts calls to
    undeclared (magic) methods. A class name declared in two files resolves to none."""
    src = {f: strip_php(read_text(os.path.join(app, f))) for f in files}
    by_name = collections.defaultdict(list)
    for f in files:
        by_name[os.path.basename(f)[:-4]].append(f)
    unique = {c: fs[0] for c, fs in by_name.items() if len(fs) == 1}
    own = {f: {m.lower() for m in re.findall(r"function\s+&?(\w+)\s*\(", s)} for f, s in src.items()}
    parent = {}
    for f, s in src.items():
        m = re.search(r"\bclass\s+\w+\s+extends\s+\\?(?:[\w\\]*\\)?(\w+)", s)
        if m and m.group(1) in unique:
            parent[f] = unique[m.group(1)]

    def declaring(f, name):
        for _ in range(10):
            if not f:
                return None
            if name in own.get(f, ()):
                return f
            f = parent.get(f)
        return None

    fan = collections.Counter()
    member = r"\$this->(\w+)\??->(\w+)\s*\(" if mode == "props" else r"\$(?:this->)?(\w+)\??->(\w+)\s*\("
    for f, s in src.items():
        def hit(t):
            if t and t != f:
                fan[t] += 1
        typed = {v: unique[t] for t, v in re.findall(r"\\?(?:[\w\\]*\\)?([A-Z]\w*)\s+\$(\w+)", s) if t in unique}
        if mode != "props":
            typed.update({v: unique[t] for v, t in re.findall(r"\$(\w+)\s*=\s*new\s+\\?(?:[\w\\]*\\)?([A-Z]\w*)", s)
                          if t in unique})
        for c in re.findall(r"\bnew\s+\\?(?:[\w\\]*\\)?([A-Z]\w*)\b", s):
            hit(unique.get(c))
        for c, m in re.findall(r"\b([A-Z]\w*)::(\w+)\s*\(", s):
            if c in unique:
                hit(declaring(unique[c], m.lower()) or unique[c])
        if consts:
            for c in re.findall(r"\b([A-Z]\w*)::(?!class\b)[A-Z_][A-Z0-9_]*\b(?!\s*\()", s):
                hit(unique.get(c))
        for m in re.findall(r"\bparent::(\w+)\s*\(", s):
            hit(declaring(parent.get(f), m.lower()))
        for m in re.findall(r"\$this->(\w+)\s*\(", s):
            if m.lower() not in own[f]:
                hit(declaring(parent.get(f), m.lower()))
        for v, m in re.findall(member, s):
            if v != "this" and v in typed:
                hit(declaring(typed[v], m.lower()) or (typed[v] if mode == "magic" else None))
    return fan


def python_dependencies(app, files):
    """{module: set(modules it imports)} for Python files. An absolute import
    resolves only when its first name is one of the project's own top-level
    packages, or a top-level directory of the repository; a third-party or
    standard-library import (django, typing) never resolves onto a local file
    that happens to share its name. Relative imports resolve against the
    file's package."""
    index, own = {}, set()
    for rel in files:
        path_name, package_name = python_module_names(app, rel)
        index.setdefault(path_name, rel)
        if "/" in rel:
            own.add(rel.split("/")[0])
        if package_name:
            index.setdefault(package_name, rel)
            own.add(package_name.split(".")[0])

    def resolve(name):
        if name.split(".")[0] not in own:
            return None
        while name:
            if name in index:
                return index[name]
            name = name.rpartition(".")[0]
        return None

    deps = {}
    for rel in files:
        src = read_text(os.path.join(app, rel))
        pkg = rel[:-3].replace("/", ".").split(".")[:-1]
        targets = set()
        for m in re.finditer(r"^\s*import\s+([\w., ]+)", src, re.M):
            for part in m.group(1).split(","):
                t = resolve(part.strip().split(" as ")[0].strip())
                if t:
                    targets.add(t)
        for m in re.finditer(r"^\s*from\s+(\.*)([\w.]*)\s+import\s+(\([^)]*\)|[^\n#]+)", src, re.M):
            dots, base, names = m.group(1), m.group(2), m.group(3).strip("() \n")
            if dots:
                anchor = pkg[: len(pkg) - (len(dots) - 1)] if len(dots) > 1 else pkg
                base = ".".join([*anchor, base] if base else anchor)
            for n in names.replace("\n", " ").split(","):
                n = n.strip().split(" as ")[0].strip()
                t = resolve(f"{base}.{n}" if n else base) if base else None
                if t:
                    targets.add(t)
        deps[rel] = targets - {rel}
    return deps


JS_LANGS = ("javascript", "typescript", "vue")
JS_STRUCTURE = "js/ts/vue"
JS_RESOLVE_EXTS = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".vue")
JS_ALIASES = {"@/": "src/"}
JS_TOKENS = re.compile(r"""("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|//[^\n]*|/\*.*?\*/""", re.S)
JS_SPECIFIERS = re.compile(
    r"""(?:^|[^\w$.])(?:import|export)\s+(type\s+)?(?:[\w$*{}\s,]+?\s+from\s+)?["']([^"'\n]+)["']"""
    r"""|(?:^|[^\w$.])(?:require|import)\s*\(\s*["']([^"'\n]+)["']\s*\)""", re.M)
JS_GRAPH_ENV = "HYDRA_GATE_SIG_JS_GRAPH"


def js_specifiers(code):
    """Module specifiers a JavaScript or TypeScript source imports: static
    `import ... from`, side-effect `import '...'`, `export ... from`,
    `require()` and dynamic `import()`. Comments are ignored, and so are
    type-only imports, which leave no runtime dependency."""
    text = JS_TOKENS.sub(lambda m: m.group(0) if m.group(1) else " ", code)
    out = []
    for m in JS_SPECIFIERS.finditer(text):
        if m.group(1):
            continue
        out.append(m.group(2) or m.group(3))
    return out


def js_resolve(spec, rel, known):
    """The measured file a specifier of `rel` names, or None for a package.
    Relative paths resolve from the file's directory and `@/` from src/, with
    the extensions and index files a bundler tries; a `.js` specifier also
    finds the `.ts` source it compiles from."""
    for alias, target in JS_ALIASES.items():
        if spec.startswith(alias):
            base = target + spec[len(alias):]
            break
    else:
        if not spec.startswith("."):
            return None
        base = os.path.normpath(os.path.join(os.path.dirname(rel), spec)).replace(os.sep, "/")
    base = base.split("?")[0].rstrip("/")
    stem, ext = os.path.splitext(base)
    candidates = [base] + [base + e for e in JS_RESOLVE_EXTS] + [f"{base}/index{e}" for e in JS_RESOLVE_EXTS]
    if ext in (".js", ".mjs", ".cjs", ".jsx"):
        candidates += [stem + ".ts", stem + ".tsx"]
    for c in candidates:
        if c in known:
            return c
    return None


def js_dependencies_regex(app, files):
    """{module: set(modules it imports)} from the regex import parser. A Vue
    file is read from its <script> blocks only."""
    known = set(files)
    deps = {}
    for rel, lang in files.items():
        code = read_text(os.path.join(app, rel))
        if lang == "vue":
            code = vue_script(code)[0]
        targets = {js_resolve(s, rel, known) for s in js_specifiers(code)}
        deps[rel] = {t for t in targets if t} - {rel}
    return deps


def js_dependencies_depcruise(app, files):
    """{module: set(modules it imports)} from dependency-cruiser's JSON, or
    None when it is not available or fails. Type-only dependencies are left
    out, as in the regex parser."""
    exe = shutil.which("depcruise")
    cmd = [exe] if exe else (["npx", "--no-install", "depcruise"] if shutil.which("npx") else None)
    if not cmd or not files:
        return None
    dirs = sorted({f.split("/")[0] if "/" in f else f for f in files})
    try:
        p = subprocess.run([*cmd, "--output-type", "json", *dirs], cwd=app, capture_output=True, text=True)
        data = json.loads(p.stdout) if p.returncode == 0 else None
    except (OSError, ValueError):
        data = None
    if not isinstance(data, dict):
        return None
    deps = {rel: set() for rel in files}
    for mod in data.get("modules", []):
        src = mod.get("source")
        if src not in deps:
            continue
        for d in mod.get("dependencies", []):
            t = d.get("resolved")
            if t in deps and t != src and "type-only" not in d.get("dependencyTypes", []):
                deps[src].add(t)
    return deps


def js_dependencies(app, files):
    """(graph, source) for the JavaScript, TypeScript and Vue files: the regex
    parser by default, dependency-cruiser when HYDRA_GATE_SIG_JS_GRAPH is
    `depcruise` and it runs (the regex parser otherwise)."""
    if os.environ.get(JS_GRAPH_ENV) == "depcruise":
        deps = js_dependencies_depcruise(app, files)
        if deps is not None:
            return deps, "dependency-cruiser"
    return js_dependencies_regex(app, files), "regex"


def component_of_factory(files):
    """Components are directories. Start at the repository root and descend
    while one child directory holds more than 80% of the modules under the
    current root: lib/ in a Nextcloud app, src/api/ in a Python service. (In
    the fleet's apps lib/Service holds 50 to 71% of lib/, so it stays a
    component next to lib/Db and lib/Controller.) A component is a first-level
    directory below that root, and "(root)" for files directly in it. A module
    outside the root belongs to its own top-level directory ("(top)" for a file
    at the repository root)."""
    root = ""
    while files:
        children = collections.Counter()
        inside = [f for f in files if not root or f.startswith(root + "/")]
        for f in inside:
            rest = f[len(root) + 1:] if root else f
            if "/" in rest:
                children[rest.split("/")[0]] += 1
        if not children:
            break
        top, count = children.most_common(1)[0]
        if count * 5 <= len(inside) * 4:
            break
        root = f"{root}/{top}" if root else top

    def component(rel):
        if not root or rel.startswith(root + "/"):
            rest = rel[len(root) + 1:] if root else rel
            return rest.split("/")[0] if "/" in rest else "(root)"
        return rel.split("/")[0] if "/" in rel else "(top)"
    return root, component


def violation_degree(lines):
    """SIG communication violation degree from {(src, dst): weight}: direct
    cycles, then indirect cycles on what remains, then transitive lines.
    Each line is counted as at most one violation."""
    total = sum(lines.values()) or 1
    violated = {}
    for (a, b), w in lines.items():
        if (b, a) in lines and a < b:
            w2 = lines[(b, a)]
            low = min(w, w2)
            if w <= w2:
                violated[(a, b)] = ("cyclic", low)
            if w2 <= w:
                violated[(b, a)] = ("cyclic", low)
    remaining = {k: v for k, v in lines.items() if k not in violated}

    def find_cycle(graph):
        adj = collections.defaultdict(list)
        for (a, b) in graph:
            adj[a].append(b)
        state, stack = {}, []

        def dfs(n):
            state[n] = 1
            stack.append(n)
            for m in sorted(adj[n]):
                if state.get(m) == 1:
                    return stack[stack.index(m):] + [m]
                if not state.get(m):
                    c = dfs(m)
                    if c:
                        return c
            state[n] = 2
            stack.pop()
            return None
        for n in sorted(adj):
            if not state.get(n):
                c = dfs(n)
                if c:
                    return c
        return None

    while True:
        cyc = find_cycle(remaining)
        if not cyc:
            break
        edges = list(zip(cyc, cyc[1:]))
        weakest = min(edges, key=lambda e: (remaining[e], e))
        violated[weakest] = ("indirect-cyclic", remaining[weakest])
        del remaining[weakest]

    outgoing = collections.Counter(a for (a, _b) in remaining)
    adj = collections.defaultdict(set)
    for (a, b) in remaining:
        adj[a].add(b)

    def reach(start, skip):
        seen, todo = {start}, [start]
        while todo:
            n = todo.pop()
            for m in adj[n]:
                if (n, m) != skip and m not in seen:
                    seen.add(m)
                    todo.append(m)
        return seen

    rev = collections.defaultdict(set)
    for (a, b) in remaining:
        rev[b].add(a)

    def reach_back(start, skip):
        seen, todo = {start}, [start]
        while todo:
            n = todo.pop()
            for m in rev[n]:
                if (m, n) != skip and m not in seen:
                    seen.add(m)
                    todo.append(m)
        return seen

    for (a, b), w in sorted(remaining.items()):
        if not outgoing[b]:
            continue
        fwd, back = reach(a, (a, b)), reach_back(b, (a, b))
        if b not in fwd:
            continue
        on_paths = [remaining[(u, v)] for (u, v) in remaining
                    if (u, v) != (a, b) and u in fwd and v in back]
        if on_paths and w <= min(on_paths):
            violated[(a, b)] = ("transitive", w)
    degree = sum(w for _kind, w in violated.values()) / total
    kinds = collections.Counter(kind for kind, _w in violated.values())
    return round(degree, 4), dict(kinds), sorted(f"{a} -> {b} ({kind})" for (a, b), (kind, _w) in violated.items())


def structure(app, files, deps, prof=PROFILES[DEFAULT_PROFILE], fan_in=None):
    """Module coupling, component independence and entanglement for one language.
    Module coupling uses fan_in ({module: count}) when given, else the number of
    other modules that depend on a module."""
    if not deps:
        return None
    modules = sorted(deps)
    loc = {m: len(code_lines(read_text(os.path.join(app, m)), files[m])) for m in modules}
    incoming = collections.defaultdict(set)
    for src, targets in deps.items():
        for t in targets:
            incoming[t].add(src)
    total = sum(loc.values()) or 1

    def fan(m):
        return fan_in.get(m, 0) if fan_in is not None else len(incoming[m])
    coupling = []
    for i, (bound, cap) in enumerate(prof["limits"]["module_coupling"]):
        above = sum(loc[m] for m in modules if fan(m) > bound)
        share = above / total
        coupling.append({"above": bound, "share": round(share, 4), "loc": above, "limit": cap, "ok": share <= cap,
                         "stars": stars_of("module_coupling", round(share, 4), i)})
    definition = scope_file_components(app) if COMPONENTS_FROM_SCOPE else None
    if definition:
        source, comp = scope_component_factory(definition)
        root = ""
    else:
        source = "directory rule"
        root, comp = component_of_factory(modules)
    hidden = sum(loc[m] for m in modules if all(comp(s) == comp(m) for s in incoming[m]))
    lines = collections.Counter()
    for t, srcs in incoming.items():
        for s in srcs:
            if comp(s) != comp(t):
                lines[(comp(s), comp(t))] += 1
    connected = {c for k in lines for c in k}
    density = len(lines) / max(len(connected), 1)
    degree, kinds, examples = violation_degree(dict(lines))
    comp_loc = collections.Counter()
    for m in modules:
        comp_loc[comp(m)] += loc[m]
    independence = hidden / total
    single = len(comp_loc) < 2
    out = {
        "modules": len(modules),
        "module_loc": total,
        "module_coupling": coupling,
        "fan_in": "call sites" if fan_in is not None else "modules",
        "highest_fan_in": [f"{m} (fan-in {fan(m)}, {loc[m]} loc)"
                           for m in sorted(modules, key=lambda m: (-fan(m), m))[:10]],
        "component_root": root or ".",
        "component_source": source,
        "components": dict(comp_loc.most_common()),
        "component_independence": {"hidden_share": round(independence, 4), "hidden_loc": hidden,
                                   "limit_min": prof["independence_min"],
                                   "ok": independence >= prof["independence_min"],
                                   "stars": stars_of("component_independence", round(independence, 4))},
        "component_entanglement": {
            "communication_lines": len(lines),
            "connected_pairs": len({frozenset(pair) for pair in lines}),
            "connected_components": len(connected),
            "communication_density": round(density, 2),
            "violation_degree": round(degree, 4),
            "violations": kinds,
            "violation_examples": examples[:12],
            "limit": prof["entanglement"],
            "ok": None,
            "stars": stars_of("component_entanglement", round(degree, 4)),
            "note": "SIG normalises density and violation degree by benchmark maxima it does not publish, "
                    "so this is the two inputs, not the rated value. Lower is better on both. "
                    "`stars` rates the violation degree against the entanglement bands as an estimate; "
                    "it is not a floored check.",
        },
    }
    if single:
        out["warning"] = (f"all {len(modules)} modules fall into one component ({next(iter(comp_loc))}, "
                          f"{source}), so component independence and entanglement are trivial; "
                          "neither is rated.")
        out["component_independence"].update(ok=None, stars=None)
        out["component_entanglement"]["stars"] = None
    return out


COUNTINGS = ("scan", "plain")


def build_report(app, lizard, jscpd, profile_name=DEFAULT_PROFILE, reader=None, counting="scan"):
    """The risk profile of one app. `jscpd` None skips the jscpd cross-check
    (duplication_jscpd is then None); `reader` replaces the default unit reader,
    for a caller that caches units or counts differently.

    `counting` "scan" (the default) counts like the external scan: PHP units by
    ScanUnitReader and PHP module coupling per incoming call site. "plain" is the
    counting every committed floor (.maintainability-floor.json, .github/sig-floor.json)
    was recorded with: lizard's units (UnitReader) and module coupling by the number
    of other modules that depend on a module. A floor compared under another
    counting than its own fails on the counting change, not on the code."""
    if counting not in COUNTINGS:
        raise ValueError(f"unknown counting {counting!r}; choose one of {', '.join(COUNTINGS)}")
    prof = PROFILES[profile_name]
    scope = Scope(app)
    files = production_files(app, scope)
    reader = reader or (ScanUnitReader(lizard) if counting == "scan" else UnitReader(lizard))
    units = []
    for rel, lang in sorted(files.items()):
        units.extend(reader.units(rel, lang, read_text(os.path.join(app, rel))))
    by_lang = collections.defaultdict(list)
    for u in units:
        by_lang[u["lang"]].append(u)
    clones = run_jscpd(app, jscpd, sorted(files)) if files and jscpd else []
    dup = duplication_profile(app, clones, files, prof["duplication"])
    report = {
        "app": os.path.basename(os.path.abspath(app)),
        "head": (git(app, "rev-parse", "HEAD")[1] or "").strip() or None,
        "tools": {"lizard": LIZARD_VERSION, "jscpd": JSCPD_VERSION if jscpd else None},
        "profile": profile_name,
        "stars": prof["stars"],
        "limits": prof["source"],
        "files": len(files),
        "skipped_files": reader.skipped,
        "assumptions": [VUE_PIECES_ASSUMPTION] if "vue" in files.values() else [],
        "languages": {},
    }
    for lang in sorted(set(files.values())):
        rows = by_lang.get(lang, [])
        report["languages"][lang] = {
            "files": sum(1 for v in files.values() if v == lang),
            "units": len(rows),
            "unit_loc": sum(u["nloc"] for u in rows),
            "unit_size": profile(rows, "nloc", prof["limits"]["unit_size"], "unit_size"),
            "unit_complexity": profile(rows, "ccn", prof["limits"]["unit_complexity"], "unit_complexity"),
            "unit_interfacing": profile(rows, "params", prof["limits"]["unit_interfacing"], "unit_interfacing"),
            "duplication": dup[lang][0] if lang in dup else None,
            "duplication_jscpd": dup[lang][1] if lang in dup and jscpd else None,
            "largest_units": worst(rows, "nloc"),
            "most_complex_units": worst(rows, "ccn"),
            "widest_units": worst(rows, "params"),
        }
    roots = php_source_roots(app, files)
    php = {f: lg for f, lg in files.items() if lg == "php" and any(f.startswith(r) for r in roots)}
    py = {f: lg for f, lg in files.items() if lg == "python"}
    report["structure"] = {}
    if php:
        fan_in = php_call_fan_in(app, php) if counting == "scan" else None
        report["structure"]["php"] = structure(app, php, php_dependencies(app, php), prof, fan_in=fan_in)
    if py:
        report["structure"]["python"] = structure(app, py, python_dependencies(app, py), prof)
    js = {f: lg for f, lg in files.items() if lg in JS_LANGS}
    if js:
        deps, source = js_dependencies(app, js)
        report["structure"][JS_STRUCTURE] = structure(app, js, deps, prof)
        if report["structure"][JS_STRUCTURE]:
            report["structure"][JS_STRUCTURE]["graph"] = source
    report["rating"] = rating_estimate(report)
    report["bands"] = star_bands()
    return report


def checks_of(report):
    """Every check of the report's profile as (label, ok)."""
    out = []
    for lang, d in report["languages"].items():
        for prop in ("unit_size", "unit_complexity", "unit_interfacing"):
            for row in d[prop]:
                out.append((f"{lang} {prop} >{row['above']}", row["ok"]))
        if d.get("duplication"):
            out.append((f"{lang} duplication", d["duplication"]["ok"]))
    for lang, s in report.get("structure", {}).items():
        if not s:
            continue
        for row in s["module_coupling"]:
            out.append((f"{lang} module_coupling >{row['above']}", row["ok"]))
        if s["component_independence"]["ok"] is not None:
            out.append((f"{lang} component_independence", s["component_independence"]["ok"]))
    return out


# ---- rating estimate ---------------------------------------------------------
#
# An estimate of SIG's continuous maintainability rating (0.5 to 5.5), built
# from the report. Sources and assumptions: research/sig-stars.md section 4.
#   check         Alves, Correia, Visser 2011, eq. 1: linear interpolation
#                 between the caps of the star level a share falls in; a
#                 property is the minimum over its checks. Worse than 2 stars
#                 falls linearly to 0.5 at 100% (assumed).
#   language      a property's per-language ratings, weighted by the code that
#                 property measures in each language (assumed).
#   sub-char.     plain mean of the mapped properties (criteria v12.0 mapping,
#                 volume and component balance dropped).
#   overall       power mean of the sub-characteristics. SIG publishes no
#                 exponent, so p = 1 and p = -1 are both reported.

# Assumed caps on the exposed share (1 - hidden) and on the violation degree.
# Only 4 stars is published; every level doubles the exposure of the one above.
RATING_EXPOSED_CAPS = {
    "component_independence": {5: .0275, 4: .055, 3: .11, 2: .22},
    "component_entanglement": {5: .0375, 4: .075, 3: .15, 2: .30},
}
RATED_PROPERTIES = ("duplication", "unit_size", "unit_complexity", "unit_interfacing",
                    "module_coupling", "component_independence", "component_entanglement")
SUBCHARACTERISTICS = {
    "analysability": ("duplication", "unit_size"),
    "modifiability": ("duplication", "unit_complexity", "module_coupling"),
    "testability": ("unit_complexity", "component_independence"),
    "modularity": ("module_coupling", "component_independence", "component_entanglement"),
    "reusability": ("unit_size", "unit_interfacing"),
}
EXPONENTS = (1, -1)
LEVER_LOC = 1000
SURE_TOP = 3


def rating_caps(kind, index=None):
    """{5: cap, 4: cap, 3: cap, 2: cap} of one check, as a maximum exposed share."""
    if kind in RATING_EXPOSED_CAPS:
        return RATING_EXPOSED_CAPS[kind]
    bands = STAR_BANDS[kind]
    return {lvl: bands[lvl] if index is None else bands[lvl][index] for lvl in (5, 4, 3, 2)}


def interpolate(value, caps):
    """Continuous rating of one exposed share: s0 + 0.5 - (v - t0) / (t1 - t0),
    t0 and t1 the caps around v (0 below 5 stars, 100% past 2 stars)."""
    lower = 0.0
    for level in (5, 4, 3, 2):
        if value <= caps[level]:
            start, upper = level, caps[level]
            break
        lower = caps[level]
    else:
        start, upper = 1, 1.0
    if upper <= lower:
        return start + 0.5
    return max(0.5, min(5.5, start + 0.5 - (value - lower) / (upper - lower)))


def power_mean(values, p):
    values = [v for v in values if v is not None]
    if not values:
        return None
    if p == 0:
        product = 1.0
        for v in values:
            product *= v
        return product ** (1 / len(values))
    return (sum(v ** p for v in values) / len(values)) ** (1 / p)


def rating_inputs(report):
    """{property: {language: {"loc": weight, "above": [exposed loc per check]}}}
    from a gate-122 report. Entanglement carries "value" (the violation degree)
    instead of exposed loc. Reports written before rows carried "loc" are
    read from share x total."""
    def above(rows, total):
        return [r["loc"] if "loc" in r else round(r["share"] * total) for r in rows]
    out = {prop: {} for prop in RATED_PROPERTIES}
    for lang, d in report.get("languages", {}).items():
        total = d.get("unit_loc") or 0
        for prop in ("unit_size", "unit_complexity", "unit_interfacing"):
            out[prop][lang] = {"loc": total, "above": above(d[prop], total)}
        dup = d.get("duplication")
        if dup:
            out["duplication"][lang] = {"loc": dup["code_lines"], "above": [dup["redundant_lines"]]}
    for lang, s in (report.get("structure") or {}).items():
        if not s:
            continue
        total = s["module_loc"]
        out["module_coupling"][lang] = {"loc": total, "above": above(s["module_coupling"], total)}
        ci = s["component_independence"]
        hidden = ci["hidden_loc"] if "hidden_loc" in ci else round(ci["hidden_share"] * total)
        if s.get("warning") and SINGLE_COMPONENT != "trivial":
            continue
        out["component_independence"][lang] = {"loc": total, "above": [total - hidden]}
        out["component_entanglement"][lang] = {"loc": total, "value": s["component_entanglement"]["violation_degree"]}
    return out


def check_ratings(prop, entry):
    """The continuous rating of each check of one property in one language."""
    if "value" in entry:
        return [interpolate(entry["value"], rating_caps(prop))]
    single = len(entry["above"]) == 1
    return [interpolate(a / entry["loc"], rating_caps(prop, None if single else i))
            for i, a in enumerate(entry["above"])]


def property_rating(prop, entry):
    if not entry or not entry.get("loc"):
        return None
    return min(check_ratings(prop, entry))


def rate_inputs(inputs):
    """Property, sub-characteristic and overall ratings of rating_inputs()."""
    props = {}
    for prop in RATED_PROPERTIES:
        langs = {lang: (property_rating(prop, e), e["loc"]) for lang, e in inputs.get(prop, {}).items()}
        weighted = [(r, w) for r, w in langs.values() if r is not None and w]
        rating = sum(r * w for r, w in weighted) / sum(w for _r, w in weighted) if weighted else None
        props[prop] = {"rating": rating,
                       "languages": {lg: {"rating": r, "loc": w} for lg, (r, w) in langs.items() if r is not None}}
    subs = {}
    for sub, members in SUBCHARACTERISTICS.items():
        subs[sub] = power_mean([props[m]["rating"] for m in members], 1)
    overall = {p: power_mean(list(subs.values()), p) for p in EXPONENTS}
    return {"properties": props, "subcharacteristics": subs, "overall": overall}


def fix_loc(prop, entry, n):
    """`entry` with n exposed lines brought to low risk, worst band first: the
    lines above the highest bound go before those above the next one down.
    Fixed duplication is removed code, so it also leaves the total."""
    above = list(entry["above"])
    exclusive = [a - b for a, b in zip(above, above[1:] + [0])]
    left = n
    for i in reversed(range(len(exclusive))):
        take = min(left, exclusive[i])
        exclusive[i] -= take
        left -= take
    cumulative = [sum(exclusive[i:]) for i in range(len(exclusive))]
    total = entry["loc"] - (n - left if prop == "duplication" else 0)
    return {"loc": total, "above": cumulative}


def with_entry(inputs, prop, lang, entry):
    out = {p: dict(v) for p, v in inputs.items()}
    out[prop][lang] = entry
    return out


def levers(inputs, base=None):
    """For every property and language: how much the overall rating rises when
    the next LEVER_LOC exposed lines (or all of them, when fewer) move to low
    risk, worst band first (a finite difference, under each exponent), and the
    lines needed to raise the property by 0.5. Ranked by that gain under each
    exponent and listed by the sum of both ranks; "sure" when a lever is in the
    top SURE_TOP under every exponent."""
    base = base or rate_inputs(inputs)
    if all(base["overall"][p] is None for p in EXPONENTS):
        return []
    out = []
    for prop in RATED_PROPERTIES:
        for lang, entry in sorted(inputs.get(prop, {}).items()):
            if "value" in entry or not entry.get("loc") or entry["above"][0] <= 0:
                continue
            n = min(LEVER_LOC, entry["above"][0])
            after = rate_inputs(with_entry(inputs, prop, lang, fix_loc(prop, entry, n)))
            out.append({"property": prop, "language": lang, "fixable_loc": entry["above"][0], "fixed_loc": n,
                        "gain_per_kloc": {p: after["overall"][p] - base["overall"][p] for p in EXPONENTS},
                        "loc_for_half_star": loc_for_half_star(inputs, prop, lang,
                                                               base["properties"][prop]["rating"])})
    for p in EXPONENTS:
        for rank, lever in enumerate(sorted(out, key=lambda lv: (-lv["gain_per_kloc"][p], lv["property"],
                                                                 lv["language"])), 1):
            lever.setdefault("rank", {})[p] = rank
    for lever in out:
        lever["sure"] = all(lever["rank"][p] <= SURE_TOP for p in EXPONENTS)
    return sorted(out, key=lambda lv: (sum(lv["rank"].values()), lv["rank"][-1]))


def loc_for_half_star(inputs, prop, lang, before):
    """Fewest lines fixed in one language that raise the property's
    cross-language rating by 0.5, or None when fixing all of them does not."""
    entry = inputs[prop][lang]
    target = min(before + 0.5, 5.5)

    def reached(n):
        after = rate_inputs(with_entry(inputs, prop, lang, fix_loc(prop, entry, n)))
        return after["properties"][prop]["rating"] >= target - 1e-9
    high = entry["above"][0]
    if not reached(high):
        return None
    low = 0
    while high - low > 1:
        mid = (low + high) // 2
        if reached(mid):
            high = mid
        else:
            low = mid
    return high


def rating_estimate(report):
    """The rating section of a report: every level, the range, the levers."""
    inputs = rating_inputs(report)
    rated = rate_inputs(inputs)
    overall = [v for v in rated["overall"].values() if v is not None]

    def r2(x):
        return None if x is None else round(x, 2)
    return {
        "note": "Estimate of SIG's maintainability rating, 0.5 to 5.5. SIG publishes 4-star limits only and "
                "no power-mean exponent, so the overall rating is a range over p = 1 and p = -1.",
        "overall": {"p1": r2(rated["overall"][1]), "p-1": r2(rated["overall"][-1]),
                    "range": [r2(min(overall)), r2(max(overall))] if overall else None},
        "subcharacteristics": {k: r2(v) for k, v in rated["subcharacteristics"].items()},
        "properties": {k: {"rating": r2(v["rating"]),
                           "languages": {lg: {"rating": r2(x["rating"]), "loc": x["loc"]}
                                         for lg, x in v["languages"].items()}}
                       for k, v in rated["properties"].items()},
        "levers": [{"property": lv["property"], "language": lv["language"],
                    "fixable_loc": lv["fixable_loc"], "fixed_loc": lv["fixed_loc"],
                    "gain_per_kloc": {"p1": round(lv["gain_per_kloc"][1], 4),
                                      "p-1": round(lv["gain_per_kloc"][-1], 4)},
                    "rank": {"p1": lv["rank"][1], "p-1": lv["rank"][-1]},
                    "sure": lv["sure"], "loc_for_half_star": lv["loc_for_half_star"]}
                   for lv in levers(inputs, rated)],
    }


def pct(x):
    return f"{x * 100:.1f}%"


def rating_markdown(rating, top=5):
    """The rating estimate as markdown lines: range, sub-characteristics, properties, levers."""
    if not rating or not rating["overall"]["range"]:
        return []

    def r(x):
        return "n/a" if x is None else f"{x:.2f}"
    lo, hi = rating["overall"]["range"]
    out = ["", f"Estimated SIG maintainability rating: {lo:.2f} to {hi:.2f} "
               f"(power mean p = -1 {r(rating['overall']['p-1'])}, p = 1 {r(rating['overall']['p1'])}). "
               "An estimate: SIG publishes only the 4-star limits and no exponent.", "",
           "Sub-characteristics: " + ", ".join(f"{k} {r(v)}" for k, v in rating["subcharacteristics"].items()) + ".",
           "Properties: " + ", ".join(f"{k.replace('_', ' ')} {r(v['rating'])}"
                                      for k, v in rating["properties"].items()) + "."]
    if rating["levers"]:
        out += ["", f"Levers: the overall gain from fixing the next {LEVER_LOC:,} exposed lines (fewer when fewer "
                    "exist), worst band first.", "",
                "| lever | fixable lines | gain, p = 1 / p = -1 | lines for +0.5 | sure |", "|---|---|---|---|---|"]
        for lv in rating["levers"][:top]:
            half = (f"{lv['loc_for_half_star']:,}" if lv["loc_for_half_star"] is not None
                    else f"not by {lv['language']} alone")
            out.append(f"| {lv['property'].replace('_', ' ')} ({lv['language']}) | {lv['fixable_loc']:,} | "
                       f"{lv['gain_per_kloc']['p1']:+.4f} / {lv['gain_per_kloc']['p-1']:+.4f} | {half} | "
                       f"{'yes' if lv['sure'] else 'no'} |")
    return out


def markdown(report):
    out = [f"## SIG maintainability profile: {report['app']}", "",
           f"lizard {LIZARD_VERSION}, jscpd {JSCPD_VERSION}; limits: {report['limits']}. "
           f"Each cell is the share of code above the bound, against the {report['stars']} limit, "
           f"with the star level it earns.", "",
           "| language | units | size >15/30/60 | complexity >5/10/25 | params 3+/5+/7+ | duplication | jscpd |",
           "|---|---|---|---|---|---|---|"]

    def cells(rows):
        return " / ".join(f"{pct(r['share'])} {r['stars']}★{'' if r['ok'] else ' ✗'}" for r in rows)
    for lang, d in report["languages"].items():
        dup = d.get("duplication")
        dcell = f"{pct(dup['share'])} {dup['stars']}★{'' if dup['ok'] else ' ✗'}" if dup else "n/a"
        jdup = d.get("duplication_jscpd")
        jcell = pct(jdup["share"]) if jdup else "n/a"
        out.append(f"| {lang} | {d['units']} | {cells(d['unit_size'])} | {cells(d['unit_complexity'])} "
                   f"| {cells(d['unit_interfacing'])} | {dcell} | {jcell} |")
    for lang, s in report.get("structure", {}).items():
        if not s:
            continue
        e = s["component_entanglement"]
        ci = s["component_independence"]
        graph = f", import graph: {s['graph']}" if s.get("graph") else ""
        where = (f"components under `{s['component_root']}`" if s.get("component_source", "directory rule") ==
                 "directory rule" else f"components from the {s['component_source']}")
        rated = (f"{ci['stars']}★{'' if ci['ok'] else ' ✗'}" if ci["stars"] is not None else "not rated")
        out += ["", f"{lang} structure ({s['modules']} modules, {where}{graph}): "
                f"module coupling >10/20/50 {cells(s['module_coupling'])}; "
                f"component independence {pct(ci['hidden_share'])} {rated} (min {pct(ci['limit_min'])}); "
                f"entanglement inputs: {e['communication_lines']} lines between {e['connected_components']} components, "
                f"density {e['communication_density']}, violation degree {e['violation_degree']}."]
        if s.get("warning"):
            out += ["", f"Warning ({lang}): {s['warning']}"]
    checks = checks_of(report)
    out += ["", f"{sum(1 for _c, ok in checks if ok)} of {len(checks)} {report['stars']} checks met. ✗ marks a miss."]
    out += rating_markdown(report.get("rating"))
    for assumption in report.get("assumptions", []):
        out += ["", f"Assumption: {assumption}"]
    if report["skipped_files"]:
        out += ["", f"{len(report['skipped_files'])} file(s) lizard could not read, NOT measured: "
                + ", ".join(s["file"] for s in report["skipped_files"][:10])]
    return "\n".join(out) + "\n"


def cmd_report(args, lizard, jscpd):
    report = build_report(args.app, lizard, jscpd, args.profile, counting=args.counting)
    if args.json:
        with open(args.json, "w") as fh:
            json.dump(report, fh, indent=1)
    md = markdown(report)
    if args.md:
        with open(args.md, "w") as fh:
            fh.write(md)
    print(md)
    for s in report["skipped_files"]:
        print(f"  skipped (lizard): {s['file']}: {s['reason']}")
    if not report["files"]:
        print(f"{GATE}: no measured source file in this repository (php, js, ts, vue, py outside tests and Sigrid's default excludes)")
        return 4
    checks = checks_of(report)
    missed = [c for c, ok in checks if not ok]
    units = sum(d["units"] for d in report["languages"].values())
    print(f"{GATE}: report: {units} unit(s) "
          f"in {report['files']} file(s), languages {', '.join(report['languages'])}; "
          f"{len(checks) - len(missed)} of {len(checks)} {report['stars']} checks met"
          + (f"; missed: {', '.join(missed)}" if missed else ""))
    return 0


# --------------------------------------------------------------------------
# ratchet
# --------------------------------------------------------------------------

def added_lines(app, base, rel, old=None):
    """Lines of `rel` the change added. A renamed file is diffed against its old
    path, so a pure move adds nothing and only the lines edited in it count."""
    paths = [old, rel] if old and old != rel else [rel]
    rc, out = git(app, "diff", "-U0", "--no-color", "-M", "--src-prefix=a/", "--dst-prefix=b/",
                  base, "HEAD", "--", *paths)
    lines = set()
    current = None
    for line in out.splitlines():
        if line.startswith("+++ "):
            current = line[4:]
            current = current[2:] if current.startswith("b/") else None
            continue
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if m and current == rel:
            start, count = int(m.group(1)), int(m.group(2) or 1)
            lines.update(range(start, start + count))
    return lines


def changed_paths(app, base):
    """{new path: old path or None} for files added, copied, modified or renamed."""
    rc, out = git(app, "diff", "--name-status", "-M", "--diff-filter=ACMR", base, "HEAD")
    paths = {}
    for line in out.splitlines():
        parts = line.split("\t")
        if parts[0].startswith(("R", "C")) and len(parts) == 3:
            paths[parts[2]] = parts[1] if parts[0].startswith("R") else None
        elif len(parts) == 2:
            paths[parts[1]] = parts[1] if parts[0] != "A" else None
    return paths


def deleted_paths(app, base):
    """Paths the change deleted (a rename is not a deletion)."""
    rc, out = git(app, "diff", "--name-only", "-M", "--diff-filter=D", base, "HEAD")
    return [p for p in out.splitlines() if p]


def short_name(name):
    """A unit's name without its class or namespace: what survives a move."""
    return re.split(r"::|\.", name)[-1]


def body_print(src_lines, unit):
    """The unit's source with all whitespace removed and its own name's
    qualifier dropped: equal for a unit moved unchanged between classes."""
    body = "".join(src_lines[unit["start"] - 1:unit["end"]])
    return re.sub(r"\s+", "", body)


class DepartedUnits:
    """Units the change took out of the base: units of deleted files, and units
    of changed files that no longer exist under their name in that file. A head
    unit with no namesake in its own file's base is looked up here, so a unit
    MOVED to another file (a class split, an extracted helper) is compared with
    what it was, as a rename already is. Matched first on an identical body, then
    on a unique short name; each departed unit matches at most one head unit."""

    def __init__(self):
        self.by_print, self.by_name, self.used = {}, {}, set()

    def add(self, unit, src_lines):
        key = id(unit)
        self.by_print.setdefault(body_print(src_lines, unit), []).append((key, unit))
        self.by_name.setdefault(short_name(unit["name"]), []).append((key, unit))

    def match(self, unit, src_lines):
        for key, u in self.by_print.get(body_print(src_lines, unit), []):
            if key not in self.used:
                self.used.add(key)
                return u
        free = [(k, u) for k, u in self.by_name.get(short_name(unit["name"]), []) if k not in self.used]
        if len(free) == 1:
            self.used.add(free[0][0])
            return free[0][1]
        return None


def is_constructor(lang, name):
    """True for a PHP constructor, which the ratchet's parameter bound leaves out."""
    return lang == "php" and name.rsplit("::", 1)[-1] == "__construct"


PHP_TYPE_LINE = re.compile(r"^\s*(?:(?:final|abstract|readonly)\s+)*(?:class|interface|trait|enum)\b")


def preamble(app, rel, changed):
    """The line numbers of a PHP file's preamble (licence, namespace, use list) before its first
    class, interface, trait or enum line. A shared use list is not a duplicated fragment for the ratchet."""
    if changed.get(rel, (None,))[0] != "php":
        return set()
    for n, line in enumerate(read_text(os.path.join(app, rel)).splitlines(), 1):
        if PHP_TYPE_LINE.match(line):
            return set(range(1, n))
    return set()


def code_sequence(src, lang):
    """The code lines of `src`, in order and without whitespace, as a list of strings."""
    lines = src.splitlines()
    return ["".join(lines[n - 1].split()) for n in sorted(code_lines(src, lang)) if n <= len(lines)]


def literal_run(src, lang, literal):
    """The longest run of consecutive code lines of `src` whose numbers are all in `literal`,
    normalised as in code_sequence. A clone's literal lines can be interrupted by a line that
    differs between its two copies; the run is the part that is the same everywhere."""
    lines = src.splitlines()
    best, cur = [], []
    for n in sorted(code_lines(src, lang)):
        if n in literal and n <= len(lines):
            cur.append("".join(lines[n - 1].split()))
            if len(cur) > len(best):
                best = list(cur)
        else:
            cur = []
    return best


def count_fragment(fragment, sequences):
    """How often `fragment` (a list of normalised code lines) occurs contiguously in `sequences`."""
    if not fragment:
        return 0
    k, first, total = len(fragment), fragment[0], 0
    for seq in sequences:
        for i in range(len(seq) - k + 1):
            if seq[i] == first and seq[i:i + k] == fragment:
                total += 1
    return total


def was_duplicated_at_base(fragment, base_seqs, head_seqs, slack=2):
    """True when `fragment`, or it without up to `slack` lines at either end (a closing brace
    or a signature that differs between the copies), occurred twice or more at the base and
    occurs no more often at the head: the change moved a clone, it did not add one."""
    for lo in range(slack + 1):
        for hi in range(slack + 1):
            window = fragment[lo:len(fragment) - hi]
            if len(window) < DUP_MIN_LINES:
                continue
            at_base = count_fragment(window, base_seqs)
            if at_base >= 2 and count_fragment(window, head_seqs) <= at_base:
                return True
    return False


class BaseCorpus:
    """The measured files of the given languages at the merge base, read once when first asked.

    A clone whose fragment already occurred twice or more at the base, and occurs no more
    often at the head, was moved (a class split, an extracted helper), not written: it is
    inherited duplication, not a new clone."""

    def __init__(self, app, mb, scope, langs):
        self.app, self.mb, self.scope, self.langs = app, mb, scope, langs
        self._seqs = None

    def sequences(self):
        if self._seqs is None:
            self._seqs = []
            rc, out = git(self.app, "ls-tree", "-r", "-z", "--name-only", self.mb)
            for rel in (out.split("\0") if rc == 0 else []):
                lang = self.scope.language(rel) if rel else None
                if lang not in self.langs:
                    continue
                rc, src = git(self.app, "show", f"{self.mb}:{rel}")
                if rc == 0:
                    self._seqs.append(code_sequence(src, lang))
        return self._seqs


def cmd_ratchet(args, lizard, jscpd_exe):
    app = args.app
    rc, mb = git(app, "merge-base", args.base_ref, "HEAD")
    if rc != 0 or not mb.strip():
        print(f"{GATE}: the base '{args.base_ref}' has no merge base with HEAD, so no change could be isolated")
        return 3
    mb = mb.strip()
    scope = Scope(app)
    changed = {}
    for new, old in changed_paths(app, mb).items():
        lang = scope.language(new)
        if lang and os.path.isfile(os.path.join(app, new)):
            changed[new] = (lang, old)
    if not changed:
        print(f"{GATE}: this change touches no measured source file (php, js, ts, vue, py outside tests and Sigrid's default excludes)")
        return 4

    bounds, labels = ratchet_bounds(args)
    reader = UnitReader(lizard)
    new_findings, inherited, notes = [], [], []
    touched_units = 0
    added = {}
    heads, bases = {}, {}
    departed = DepartedUnits()
    for rel, (lang, old) in sorted(changed.items()):
        head_src = read_text(os.path.join(app, rel))
        heads[rel] = (head_src.splitlines(keepends=True), reader.units(rel, lang, head_src))
        base_units = {}
        if old:
            rc, base_src = git(app, "show", f"{mb}:{old}")
            if rc == 0:
                head_names = {u["name"] for u in heads[rel][1]}
                lines = base_src.splitlines(keepends=True)
                for u in reader.units(old, lang, base_src):
                    base_units.setdefault(u["name"], u)
                    if u["name"] not in head_names:
                        departed.add(u, lines)
        bases[rel] = base_units
    for gone in deleted_paths(app, mb):
        lang = scope.language(gone)
        rc, base_src = git(app, "show", f"{mb}:{gone}")
        if lang and rc == 0:
            lines = base_src.splitlines(keepends=True)
            for u in reader.units(gone, lang, base_src):
                departed.add(u, lines)
    moved = 0
    for rel, (lang, old) in sorted(changed.items()):
        added[rel] = added_lines(app, mb, rel, old)
        head_lines, head_units = heads[rel]
        base_units = bases[rel]
        for u in head_units:
            touched = any(u["start"] <= n <= u["end"] for n in added[rel])
            touched_units += touched
            before = base_units.get(u["name"])
            if before is None and touched:
                before = departed.match(u, head_lines)
                moved += before is not None
            for key, bound in bounds.items():
                if u[key] <= bound:
                    continue
                if key == "params" and is_constructor(lang, u["name"]):
                    # A constructor's parameters are its injected dependencies: a note, never blocking.
                    # The report and the floor still count them.
                    if touched:
                        notes.append({"file": rel, "line": u["start"], "unit": u["name"], "value": u[key]})
                    continue
                f = {"file": rel, "line": u["start"], "unit": u["name"], "metric": key,
                     "value": u[key], "rule": labels[key],
                     "before": before[key] if before else None}
                if not touched:
                    inherited.append(f)
                elif before is None or before[key] <= bound or u[key] > before[key]:
                    new_findings.append(f)
                else:
                    inherited.append(f)

    # Duplication: clones among every measured file of the languages this change touches.
    langs = {lang for lang, _old in changed.values()}
    corpus = sorted(f for f, lg in production_files(app, scope).items() if lg in langs)
    if not any(len(lines) >= DUP_MIN_LINES for lines in added.values()):
        corpus = []  # no file gained 6 lines, so no new clone is possible
    dup_new = dup_moved = 0
    base_corpus = BaseCorpus(app, mb, scope, langs)
    head_seqs = None
    for c in run_jscpd(app, jscpd_exe, corpus):
        hits = []
        for occ in (c["a"], c["b"]):
            f, s, e = occ
            if f in added and len((added[f] - preamble(app, f, changed)) & c["code"][occ]) >= DUP_MIN_LINES:
                hits.append(occ)
        if hits:
            if head_seqs is None:
                head_seqs = [code_sequence(read_text(os.path.join(app, f)), lg) for f, lg in
                             ((f, LANG_OF_EXT.get(os.path.splitext(f)[1].lower(), "")) for f in corpus)]
            hf = hits[0][0]
            fragment = literal_run(read_text(os.path.join(app, hf)),
                                   LANG_OF_EXT.get(os.path.splitext(hf)[1].lower(), ""), c["code"][hits[0]])
            if was_duplicated_at_base(fragment, base_corpus.sequences(), head_seqs):
                dup_moved += 1
                inherited.append({"file": hf, "line": hits[0][1], "unit": f"lines {hits[0][1]}-{hits[0][2]}",
                                  "metric": "duplication", "value": c["lines"],
                                  "rule": f"duplicated fragment of {DUP_MIN_LINES}+ lines, moved (it was already duplicated at the base)"})
                continue
            f, s, e = hits[0]
            other = c["b"] if hits[0] == c["a"] else c["a"]
            new_findings.append({"file": f, "line": s, "unit": f"lines {s}-{e}", "metric": "duplication",
                                 "value": c["lines"], "rule": f"duplicated fragment of {DUP_MIN_LINES}+ lines",
                                 "before": None, "other": f"{other[0]}:{other[1]}-{other[2]}"})
            dup_new += 1

    for s in reader.skipped:
        print(f"  unverified (lizard could not read it): {s['file']}: {s['reason']}")
    for f in new_findings:
        was = f" (was {f['before']})" if f.get("before") is not None else ""
        extra = f", same as {f['other']}" if f.get("other") else ""
        print(f"  {f['file']}:{f['line']} {f['unit']}: {f['rule']}: {f['value']}{was}{extra}")
    for f in notes:
        print(f"  note (not blocking): {f['file']}:{f['line']} {f['unit']}: constructor with {f['value']} parameters "
              f"(injected dependencies)")
    if inherited:
        print(f"  inherited, not counted: {len(inherited)} finding(s) on units this change did not touch "
              f"or did not make worse")
        for f in inherited[:10]:
            print(f"    {f['file']}:{f['line']} {f['unit']}: {f['rule']}: {f['value']}")
    tail = (f"lizard {LIZARD_VERSION}, jscpd {JSCPD_VERSION}; {len(inherited)} inherited"
            + (f"; {moved} unit(s) compared with where they moved from" if moved else "")
            + (f"; {dup_moved} duplicated fragment(s) moved, already duplicated at the base" if dup_moved else "")
            + (f"; {len(reader.skipped)} file(s) NOT measured" if reader.skipped else ""))
    if new_findings:
        print(f"{GATE}: FAIL: {len(new_findings)} finding(s) in {touched_units} changed unit(s) "
              f"({dup_new} duplicated fragment(s)); {tail}")
        return 1
    print(f"{GATE}: checked {touched_units} changed unit(s) in {len(changed)} file(s), 0 finding(s); {tail}")
    return 0


# --------------------------------------------------------------------------

def ratchet_limits_text():
    """The limits the ratchet applies, worded for the failure message (read from the same bounds the checker uses)."""
    bounds, _ = ratchet_bounds(None)
    return "NLOC > %d, McCabe > %d, %d or more parameters, or a new %d+ line clone" % (
        int(bounds["nloc"]), int(bounds["ccn"]), int(bounds["params"]) + 1, DUP_MIN_LINES)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    sub.add_parser("limits", help="print the ratchet limits in words, for the gate's failure message")
    r = sub.add_parser("ratchet")
    r.add_argument("app")
    r.add_argument("--base-ref", required=True)
    for key, default in RATCHET.items():
        r.add_argument(f"--max-{key}", type=int, default=None,
                       help=f"ratchet bound for {key} (default {default}, or {RATCHET_ENV[key]})")
    p = sub.add_parser("report")
    p.add_argument("app")
    p.add_argument("--json")
    p.add_argument("--md")
    p.add_argument("--profile", default=os.environ.get("HYDRA_GATE_SIG_PROFILE") or DEFAULT_PROFILE,
                   help="limits to report against: " + ", ".join(PROFILES)
                        + " (default: HYDRA_GATE_SIG_PROFILE, else " + DEFAULT_PROFILE + ")")
    p.add_argument("--counting", choices=COUNTINGS, default="scan",
                   help="scan (default): PHP units and module fan-in counted like the external scan; "
                        "plain: lizard's units and module-count coupling, the counting the committed "
                        "maintainability floors were recorded with (floor_check.py passes it)")
    p.add_argument("--components-from-scope", action="store_true",
                   help="take the components from the analysis scope file (sigrid.yaml) when it declares "
                        "component_depth, component_base_dirs or components")
    p.add_argument("--single-component", choices=SINGLE_COMPONENT_MODES, default="unrated",
                   help="unrated (default): a language with one component has no independence or "
                        "entanglement rating; trivial: rate it fully independent and not entangled, the "
                        "counting of maintainability floors recorded before 17 Nov 2026 (floor_check.py "
                        "passes it for such floors)")
    args = ap.parse_args(argv)
    if args.mode == "limits":
        print(ratchet_limits_text())
        return 0
    global COMPONENTS_FROM_SCOPE, SINGLE_COMPONENT
    COMPONENTS_FROM_SCOPE = getattr(args, "components_from_scope", False)
    SINGLE_COMPONENT = getattr(args, "single_component", "unrated")
    args.app = os.path.abspath(args.app)
    if args.mode == "report" and args.profile not in PROFILES:
        print(f"{GATE}: unknown profile '{args.profile}'; choose one of {', '.join(PROFILES)}")
        return 2

    lizard, why = load_lizard()
    if not lizard:
        print(f"{GATE}: tooling: {why}")
        return 5
    jscpd, why = find_jscpd()
    if not jscpd:
        print(f"{GATE}: tooling: {why}")
        return 5
    if args.mode == "ratchet":
        return cmd_ratchet(args, lizard, jscpd)
    return cmd_report(args, lizard, jscpd)


# Sigrid's default excludes, verbatim, from
# github.com/Software-Improvement-Group/sigridci resources/default-excludes.txt
# (fetched 2026-10-29). Matched against "/" + the repo-relative path.
SIGRID_DEFAULT_EXCLUDES = r"""
.*/[.]cache/.*
.*/[.]sonarlint/.*
.*/[.]DS_Store
.*/[.]ipynb
.*/[.]class
.*/[.]classpath
.*/[.]project
.*/[.]hg/.*
.*/.*[.][Gg]en(enerated)?[.].*
.*/[.]circleci/.*
.*/[.]git/.*
.*/git[.]log
.*/[.]github/.*
.*/[.]gitlab/.*
.*/[.]gradle/.*
.*/[.]idea/.*
.*/[.]maven/.*
.*/[.]mvn/.*
.*/[.]phpstorm[.]meta[.]php/.*
.*/[.]prettierrc[.]js
.*/[.]settings/.*
.*/[.]svn/.*
.*/[.]teamcity/.*
.*/\$tf/.*
.*/__MACOSX/.*
.*/.*(-|.)min[.](css|js)
.*/.*[.]asm[.]js
.*/.*[.]conf(ig)?[.](js|ts|coffee)
.*/.*[.]es[.]js
.*/.*[.]eslintrc[.]js
.*/.*[.]excl[.]mendix
.*/.*[.]g[.]vb
.*/.*[.]out[.]js
.*/.*[.][Dd]esigner[.]cs
.*/.*[.]style[.](js|jsx|ts|tsx)
.*/.*[.]styles[.](js|jsx|ts|tsx)
.*/.*[.]umd[.]js
.*/.*[.]vendor[.](js|ts)
.*/.*[.]wasm[.]js
.*/3rd(party)?/.*
.*/AppData/.*
.*/[Aa]ssembly[Ii]nfo.*
.*/bin/.*
.*/bitbucket-pipelines[.]yml
.*bootstrap.*[.](js|css)
.*/modernizr.*[.]js
.*/bower_components/.*
.*/branches/.*
.*/build/.*
.*/build[.]rs
.*/contrib/.*
.*/[Dd]ebug/.*
.*/dist/.*
.*/(java)?doc(s)?/.*
.*/environment[.][\w.]*[.](t|j)s
.*/example(s)?/.*
.*/external-files/.*
.*/gen(enerated)?/.*
.*/gradle.*[.]properties
.*/gradlew[.]bat
.*/InvisibleStyleSheet[.]css
.*/jdiff/.*
.*/jquery.*[.](js|css)
.*/library-preload[.]js
.*/LICENSE[.]txt
.*/locale/.*[.]js
.*/log4j.*[.]properties
.*/mapping.*[.]txt
.*/META-INF/.*
.*[Mm]ock.*
.*/[Mm]igrations?/.*
.*/node_modules/.*
.*/open3rd/.*
.*/obj/.*
.*/out/.*
.*/package-info[.]java
.*/[Pp]ods/.*
.*/polyfills[.]js
.*/proguard-rules[.]pro
.*/project[.]properties
.*/public/components/.*
.*/[Rr]elease/.*
.*/Reference[.]cs
.*/sap/.*/libs/.*[.]js
.*/sapui5-rt.*
.*/Service References/.*
.*sigridci.*
.*/sigrid(-metadata)?[.]ya?ml
.*/src/test/resources/.*
.*stub.*
.*/tags/.*
.*/target(-eclipse)?/.*
.*/[Tt]emporary[Gg]enerated[Ff]ile.*
.*/theme/.*[.]css
.*/themes/.*[.]css
.*/[Tt]hird(_|-)?[Pp]arty/.*
.*/[Vv]endor/.*
.*/widgets/com[.]mendix[.].*
.*/widgets/.*/com/mendix/.*
.*/.*vendor.*[.]js
.*pom[.]xml
.*/webpack[.][^/]*[.]js
.*/webpack[.](js|ts)
.*/wwwroot/assets/.*
.*/App[.]config
.*tinymce.*
.*toastify.*
.*x-editable.*
.*/.*[.]editorConfig[.]js
.*/.*[.]editorPreview[.]js
.*[.]gradle
.*[.]gradle[.]kts
.*[.]lock[.]hcl
.*AssemblyInfo[.]cs
.*/[.]sigrid/.*
""".strip().splitlines()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
