#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 32 helper — detail-page-discipline (ADR-062 rules 1/2/5/8/9).

Enforces the manifest side of the detail-page grid discipline on changed
manifests (``src/manifest.json`` + ``src/manifest.d/*.json``). Observed
2026-07-08 on the flagship procest ``CaseDetail`` evaluation and the 14-app
fleet redesign: KPI ``summaryAggregates`` chips collided with the header,
page-level and ``config.widgets`` render paths shadowed each other, sidebar
tabs referenced the unresolvable ``CnAuditTrailTab`` component, and cards
carried MDI icon names the shared registry cannot render (the "?" fallback).

For every ``type: "detail"`` page the diff TOUCHES:
  a. page-level ``widgets[]`` AND ``config.widgets`` both present (render-path
     shadowing).
  b. ``config.summaryAggregates`` present (deprecated on detail pages, rule 2
     — use an in-grid stats-block).
  c. widgets ↔ layout integrity: every ``config.widgets[].id`` has exactly one
     ``config.layout[]`` entry (matched by ``widgetId``) and vice versa; layout
     cells must not overlap on the 12-col grid.
  d. sidebar: a tab with ``component: "CnAuditTrailTab"`` (does not resolve —
     use ``widgets:[{type:'audit'}]``) or a tab widget ``type: "audit-trail"``
     (the built-in key is ``audit``).
  e. icons (rule 8): a widget ``icon`` not in the shared registry set.
  f. ``viewAllRoute`` / ``rowRoute`` values must match an existing page id in
     the MERGED manifest (base + fragments).

Diff-scoping (ADR-020): only the changed manifest files passed on argv are
inspected, and within them only detail pages the diff TOUCHES are checked
(page object line-span vs ``HYDRA_GATE_BASE_REF``) — legacy debt on an
untouched page never blocks an unrelated PR. Route resolution (f) is checked
against the page-id set of the WHOLE manifest set so a fragment page can link
to a base page.

Note vs gate 30 (effective-manifest-crossref): gate 30 resolves menu[].route
and deepLinks route prefixes against page ids; it does NOT look at widget
``rowRoute`` / ``viewAllRoute``. This gate covers those — no overlap.

Usage:
    check_detail_page_discipline.py <log-path> <manifest.json> [<manifest.json> ...]
"""

import glob
import json
import os
import re
import subprocess
import sys


# --------------------------------------------------------------------------
# The shared icon registry. SOURCE OF TRUTH:
#   nextcloud-vue  src/components/CnWidgetGrid/widgetIcons.js
# An MDI icon name not in this set renders the "?" fallback (ADR-062 rule 8).
# This list is a hardcoded mirror — when the registry changes, replace the
# names below (kept as a single, alphabetically-ordered constant on purpose so
# the swap is a trivial one-line edit).
#
# ⚠️ MIRROR THE OBJECT KEYS, NOT THE IMPORT FILENAMES.
#
# `CnIcon` resolves a name with a plain key lookup:
#
#     _registry[name] || DASHBOARD_ICONS[name] || ... || HelpCircleOutline
#
# so what must appear here is the KEY on the left of each entry in
# `DASHBOARD_ICONS`. Two keys deliberately differ from the file they import,
# because the registry name is the concept and the file is just the glyph
# chosen for it:
#
#     ClipboardList: ClipboardListIcon   <- 'vue-material-design-icons/ClipboardListOutline.vue'
#     Map:           MapIcon             <- 'vue-material-design-icons/MapOutline.vue'
#
# Deriving this set by grepping the import statements therefore produces
# `ClipboardListOutline` / `MapOutline` — names that are NOT registry keys and
# that render the "?" fallback — while dropping the two that work. That mistake
# is what .github#304 reported as a registry drift; the mirror was right about
# `ClipboardList` and the measurement was wrong. Do not "fix" it in that
# direction.
#
# `Map` was the one genuine omission (added by nextcloud-vue's Map dashboard
# widget); without it the gate REJECTED a valid icon.
# --------------------------------------------------------------------------
ICON_REGISTRY = {
    "Account", "AccountBoxOutline", "AccountGroup", "AlertCircleOutline",
    "Bell", "BookOpenVariant", "Briefcase", "Calendar", "Cash", "CashMultiple",
    "ChartBar", "ChartLine", "CheckCircleOutline", "ClipboardCheckOutline",
    "ClipboardList", "Cog", "CurrencyEur", "DatabaseOutline", "Earth", "Email",
    "FileDocument", "FileSign", "FilterVariant", "FolderOutline", "Gauge",
    "Gavel", "HandshakeOutline", "Heart", "History", "Home", "Lightbulb",
    "LinkVariant", "Map", "MapMarker", "MessageTextOutline", "NoteTextOutline",
    "OfficeBuilding", "Package", "Percent", "Phone", "RocketLaunch",
    "ScaleBalance", "School", "ShieldCheckOutline", "Sitemap", "SourceBranch",
    "Star", "TableColumn", "TagOutline", "Timeline", "TrendingDown",
    "TrendingUp", "Trophy", "Truck", "ViewDashboard", "Web",
}


# --------------------------------------------------------------------------
# Position-tracking JSON parse — objects and arrays remember their source
# line span so a page can be mapped back to the diff for page-level scoping.
# --------------------------------------------------------------------------
class _LineDict(dict):
    __slots__ = ("key_lines", "start_line", "end_line")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.key_lines = {}
        self.start_line = 0
        self.end_line = 0


class _LineList(list):
    __slots__ = ("start_line", "end_line")


_TOKEN_RE = re.compile(
    r"""
      (?P<ws>[ \t\r\n]+)
    | (?P<str>"(?:[^"\\]|\\.)*")
    | (?P<punct>[{}\[\]:,])
    | (?P<lit>true|false|null)
    | (?P<num>-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)
    """,
    re.VERBOSE,
)


def _tokenize(text):
    line = 1
    pos = 0
    length = len(text)
    while pos < length:
        m = _TOKEN_RE.match(text, pos)
        if not m:
            raise ValueError(f"Unexpected character at offset {pos}: {text[pos]!r}")
        kind = m.lastgroup
        value = m.group()
        tok_line = line
        line += value.count("\n")
        pos = m.end()
        if kind == "ws":
            continue
        yield kind, value, tok_line


class _Parser:
    def __init__(self, text):
        self._tokens = list(_tokenize(text))
        self._i = 0

    def _peek(self):
        return self._tokens[self._i] if self._i < len(self._tokens) else (None, None, None)

    def _next(self):
        tok = self._tokens[self._i]
        self._i += 1
        return tok

    def parse(self):
        return self._parse_value()

    def _parse_value(self):
        kind, value, line = self._peek()
        if kind == "punct" and value == "{":
            return self._parse_object()
        if kind == "punct" and value == "[":
            return self._parse_array()
        if kind == "str":
            self._next()
            return json.loads(value)
        if kind == "num":
            self._next()
            return json.loads(value)
        if kind == "lit":
            self._next()
            return {"true": True, "false": False, "null": None}[value]
        raise ValueError(f"Unexpected token {value!r} at line {line}")

    def _parse_object(self):
        obj = _LineDict()
        _, _, start = self._next()  # consume '{'
        obj.start_line = start
        kind, value, endl = self._peek()
        if kind == "punct" and value == "}":
            self._next()
            obj.end_line = endl
            return obj
        while True:
            kkind, kval, kline = self._next()
            if kkind != "str":
                raise ValueError(f"Expected object key, got {kval!r} at line {kline}")
            key = json.loads(kval)
            ckind, cval, cline = self._next()
            if not (ckind == "punct" and cval == ":"):
                raise ValueError(f"Expected ':' at line {cline}")
            obj[key] = self._parse_value()
            obj.key_lines[key] = kline
            nkind, nval, nline = self._next()
            obj.end_line = nline
            if nkind == "punct" and nval == ",":
                continue
            if nkind == "punct" and nval == "}":
                break
            raise ValueError(f"Expected ',' or '}}' at line {nline}")
        return obj

    def _parse_array(self):
        arr = _LineList()
        _, _, start = self._next()  # consume '['
        arr.start_line = start
        kind, value, endl = self._peek()
        if kind == "punct" and value == "]":
            self._next()
            arr.end_line = endl
            return arr
        while True:
            arr.append(self._parse_value())
            nkind, nval, nline = self._next()
            arr.end_line = nline
            if nkind == "punct" and nval == ",":
                continue
            if nkind == "punct" and nval == "]":
                break
            raise ValueError(f"Expected ',' or ']' at line {nline}")
        return arr


# --------------------------------------------------------------------------
# Diff-scope helpers.
# --------------------------------------------------------------------------
def _changed_lines(file_path, base_ref):
    try:
        proc = subprocess.run(
            ["git", "diff", "-U0", "--no-color", base_ref, "--", file_path],
            capture_output=True, text=True, check=False,
        )
    except (OSError, ValueError):
        return None
    if proc.returncode != 0:
        return None
    changed = set()
    saw_hunk = False
    for line in proc.stdout.splitlines():
        if not line.startswith("@@"):
            continue
        saw_hunk = True
        m = re.search(r"\+(\d+)(?:,(\d+))?", line)
        if not m:
            continue
        start = int(m.group(1))
        count = int(m.group(2)) if m.group(2) is not None else 1
        for ln in range(start, start + count):
            changed.add(ln)
    if not saw_hunk:
        if _is_tracked_at(file_path, base_ref):
            return set()
        return None
    return changed


def _is_tracked_at(file_path, base_ref):
    try:
        proc = subprocess.run(
            ["git", "cat-file", "-e", f"{base_ref}:{file_path}"],
            capture_output=True, text=True, check=False,
        )
        return proc.returncode == 0
    except (OSError, ValueError):
        return False


# --------------------------------------------------------------------------
# Manifest-set discovery for cross-fragment route resolution.
# --------------------------------------------------------------------------
def _src_dir(path):
    """The app's src/ directory that owns *path*.

    Resolved on the ABSOLUTE path. The runner hands this helper the changed
    files RELATIVE to the app dir (``src/manifest.d/hr-assets.json``), and the
    previous relative ``find("/src/")`` never matched those — a fragment's
    "src dir" came back as ``src/manifest.d``, so ``icons.js`` was looked up at
    ``src/manifest.d/icons.js`` (absent) and every fragment-declared page was
    judged against an EMPTY app icon registry. Measured on hrmq
    feat/manifest-fragment-pipeline: 49 false icon findings on pages whose
    icons are all registered in ``src/icons.js`` — the same false-positive
    class as .github#521, reintroduced one directory level down.
    """
    marker = os.sep + "src" + os.sep
    norm = os.path.normpath(os.path.abspath(path))
    idx = norm.find(marker)
    if idx == -1:
        return os.path.dirname(norm)
    return norm[: idx + len(os.sep + "src")]


_APP_ICONS_CACHE = {}


def _app_registered_icons(path):
    """Icon names the APP registers itself, via `registerIcons()`.

    Rule 8 used to require membership in ICON_REGISTRY alone and told the
    author the icon "must be in BOTH to render". That is not what `CnIcon`
    does. Its resolution order is:

        _registry[name] || DASHBOARD_ICONS[name] || _registry[fallback] || …

    `_registry` is what `registerIcons()` fills from the app's own
    `src/icons.js`, and it is consulted FIRST — so an icon registered by the
    app resolves on branch one and never reaches DASHBOARD_ICONS. EITHER
    registry is sufficient; both are not required.

    Measured on ConductionNL/hrmq#115: the gate reported 70 findings across 41
    distinct icons, every one of them registered in the app's own icons.js. On
    the live page all five icons flagged for `EmployeeDetail` rendered
    correctly, and across 65 icons in that page's widget grid there were zero
    `ViewDashboard` and zero `HelpCircleOutline` fallbacks. See .github#521.

    Parsed from the `import X from 'vue-material-design-icons/…'` lines, which
    is what `registerIcons()` is handed. Returns an empty set when the file is
    absent, so an app that registers nothing is unaffected.
    """
    src = _src_dir(path)
    if src in _APP_ICONS_CACHE:
        return _APP_ICONS_CACHE[src]

    names = set()
    icons_js = os.path.join(src, "icons.js")
    try:
        with open(icons_js, "r", encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        _APP_ICONS_CACHE[src] = names
        return names

    # `import Foo from 'vue-material-design-icons/Bar.vue'` — the LOCAL binding
    # (Foo) is the registry key, exactly as with DASHBOARD_ICONS above: the
    # imported filename is just the glyph chosen for the concept.
    for m in re.finditer(
        r"^\s*import\s+([A-Za-z_$][\w$]*)\s+from\s+['\"]vue-material-design-icons/",
        text,
        re.M,
    ):
        names.add(m.group(1))

    _APP_ICONS_CACHE[src] = names
    return names


def _pages_of(doc):
    if isinstance(doc, dict) and isinstance(doc.get("pages"), list):
        return doc["pages"]
    return []


def _all_page_ids(paths, findings=None):
    ids = set()
    seen = set()
    for p in paths:
        sd = _src_dir(p)
        if sd in seen:
            continue
        seen.add(sd)
        candidates = [os.path.join(sd, "manifest.json")]
        candidates += glob.glob(os.path.join(sd, "manifest.d", "*.json"))
        templated = False
        for c in candidates:
            try:
                with open(c, encoding="utf-8") as fh:
                    doc = json.load(fh)
            except (OSError, ValueError):
                continue
            if isinstance(doc, dict) and (doc.get("pageTemplates") or doc.get("pageInstances")):
                templated = True
            for pg in _pages_of(doc):
                if isinstance(pg, dict):
                    if pg.get("id"):
                        ids.add(pg["id"])
                    if pg.get("route"):
                        ids.add(pg["route"])
        if templated:
            ids |= _expanded_page_ids(sd, findings)
    return ids


def _expanded_page_ids(src_dir, findings):
    """Page ids/routes MATERIALISED by page-template expansion.

    A manifest may declare its entity scaffold once (``pageTemplates[]``) plus
    a per-entity ``pageInstances[]`` list; the runtime pipeline
    (nextcloud-vue ``buildManifest()`` → ``expandPageTemplates()``) turns each
    instantiation into a concrete page as its FINAL step. Those pages are as
    real a ``viewAllRoute``/``rowRoute`` target as any literal ``pages[]``
    entry, so the merged-manifest id universe must include them — without
    this, hrmq's first templated manifest drew 28 false "does not resolve"
    findings on routes that resolve fine at runtime.

    ONE expansion implementation, not two: the ids come from the shared
    vendored builder (``build_effective_manifest.js`` — sync-noted to the
    nextcloud-vue source), invoked via node. Only called when a manifest input
    actually declares templates/instances, so template-free apps never pay for
    (or depend on) node here. A failed builder run on a TEMPLATED app is a
    finding, not a silent fallback: the route universe would be fiction.

    An instantiation that fails to expand contributes NO id — exactly the
    runtime skip semantics — so a reference to it stays a legitimate finding
    (gate-53 additionally names the expansion error itself).
    """
    import subprocess
    import tempfile

    ids = set()
    builder = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "build_effective_manifest.js"
    )
    app_root = os.path.dirname(src_dir)
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        proc = subprocess.run(
            ["node", builder, "--app-dir", app_root,
             "--out", os.devnull, "--expansion-out", tmp],
            capture_output=True, text=True, timeout=120,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"builder exited {proc.returncode}: "
                f"{(proc.stderr or '').strip().splitlines()[-1:] or ['<no output>']}"
            )
        with open(tmp, encoding="utf-8") as fh:
            expansion = json.load(fh)
        for pg in expansion.get("expandedPages") or []:
            if isinstance(pg, dict):
                if pg.get("id"):
                    ids.add(pg["id"])
                if pg.get("route"):
                    ids.add(pg["route"])
    except Exception as exc:  # noqa: BLE001 — every failure mode lands as ONE finding
        if findings is not None:
            findings.append(
                f"{src_dir}: manifest declares pageTemplates/pageInstances but the "
                f"expanded page set could not be computed via "
                f"build_effective_manifest.js ({exc}) — template-instance route "
                f"references are UNVERIFIABLE, refusing to guess (fail-closed)"
            )
    finally:
        if tmp:
            try:
                os.unlink(tmp)
            except OSError:
                pass
    return ids


# --------------------------------------------------------------------------
# Recursive collector for a keyed value anywhere under a node.
# --------------------------------------------------------------------------
def _collect(node, key, out):
    if isinstance(node, dict):
        if key in node:
            out.append(node[key])
        for v in node.values():
            _collect(v, key, out)
    elif isinstance(node, list):
        for v in node:
            _collect(v, key, out)


def _contained_widget_ids(widgets):
    """
    Widget ids that a CONTAINER widget on this page places itself.

    A container renders other widgets inside its own body, so its children are
    correctly absent from `layout` — a grid cell for one would render it twice.
    Three shapes are read, because the catalog has three containers:

      - `tabs`      -> content.tabs[]       (entries are {widgetId} or a bare
                                             id, or {widgetIds: [...]} for a
                                             stack of cards in one tab)
      - `container` -> content.placements[] (entries carry a widgetId)
      - `sections`  -> content.sections[]   (entries carry a widgetId, or an
                                             inline `widget` that is not a
                                             page widget and needs no cell)

    Unknown container types contribute nothing rather than raising: a gate that
    dies on a manifest it has not met yet is worse than one that under-reports.

    :param widgets: The page's config.widgets list.
    :return: Set of widget ids placed by a container.
    """
    contained = set()
    for widget in widgets:
        if not isinstance(widget, dict):
            continue
        content = widget.get("content")
        if not isinstance(content, dict):
            continue
        for key in ("tabs", "placements", "sections"):
            entries = content.get(key)
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if isinstance(entry, str) and entry:
                    contained.add(entry)
                elif isinstance(entry, dict):
                    if isinstance(entry.get("widgetId"), str) and entry["widgetId"]:
                        contained.add(entry["widgetId"])
                    stack = entry.get("widgetIds")
                    if isinstance(stack, list):
                        contained.update(
                            wid for wid in stack if isinstance(wid, str) and wid
                        )
    return contained


def _header_widget_id(cfg):
    """
    The widget id the page places in its header (`config.headerWidget`).

    CnDetailPage draws the declared widget whose id `headerWidget` names in a
    row of the header, under the title, and takes it out of the body grid
    (nextcloud-vue CnDetailPage `headerWidgetDef`). That is a placement, so
    the widget is correctly absent from `layout`, and a grid cell for it would
    render it a second time.

    :param cfg: The page's config object.
    :return: The id, or '' when the page names none.
    """
    value = cfg.get("headerWidget")
    return value if isinstance(value, str) else ""


def _side_column_widget_ids(cfg):
    """
    Widget ids the page places in its side column (`config.sideColumn`).

    A detail page in the v2 shape has two places for a widget: the body grid
    (`config.layout`) and a column of cards beside it (`config.sideColumn`).
    CnDetailPage resolves a STRING entry against `config.widgets[].id`, so that
    widget is placed, and a grid cell for it would render it a second time.
    An OBJECT entry is an inline widget definition: it is not in
    `config.widgets`, so it is no concern of the widgets <-> layout check.

    :param cfg: The page's config object.
    :return: List of widget ids named by sideColumn, in order, duplicates kept.
    """
    entries = cfg.get("sideColumn")
    if not isinstance(entries, list):
        return []
    return [entry for entry in entries if isinstance(entry, str) and entry]


def _band_widget_ids(cfg):
    """
    Widget ids the page places in its band (`config.band`).

    The band is a row of widgets across the whole detail page, above the body
    and the side column. An entry is a declared widget's id, an inline widget
    definition, or `{widgetId, span, chrome}`. The id string and the
    `widgetId` object both place a widget from `config.widgets`; an inline
    definition is not in `config.widgets` and is no concern of this check.

    :param cfg: The page's config object.
    :return: List of widget ids named by the band, in order, duplicates kept.
    """
    entries = cfg.get("band")
    if not isinstance(entries, list):
        return []
    ids = []
    for entry in entries:
        if isinstance(entry, str) and entry:
            ids.append(entry)
        elif isinstance(entry, dict) and isinstance(entry.get("widgetId"), str) and entry["widgetId"]:
            ids.append(entry["widgetId"])
    return ids


_APP_REGISTERS_CACHE = {}


def _app_own_registers(path):
    """The OpenRegister register slugs this app itself ships.

    Read from ``lib/Settings/*register*.json`` — ``components.registers`` — of
    the app that owns *path*. Returns None when the app ships no register file
    at all, which is NOT the same as an empty set: an app we cannot read owns
    an UNKNOWN set of registers, and judging a widget against an empty set
    would flag every widget it has.
    """
    src = _src_dir(path)
    app_root = os.path.dirname(src)
    if app_root in _APP_REGISTERS_CACHE:
        return _APP_REGISTERS_CACHE[app_root]

    files = glob.glob(os.path.join(app_root, "lib", "Settings", "*register*.json"))
    if not files:
        _APP_REGISTERS_CACHE[app_root] = None
        return None

    own = set()
    for f in files:
        try:
            with open(f, encoding="utf-8") as fh:
                doc = json.load(fh)
        except Exception:
            continue
        regs = (doc.get("components") or {}).get("registers")
        if isinstance(regs, dict):
            own.update(str(k) for k in regs)
    _APP_REGISTERS_CACHE[app_root] = own or None
    return _APP_REGISTERS_CACHE[app_root]


def _widget_registers(widget):
    """Every register slug a widget definition reads from.

    Covers the single-source shape (``content.register``) and the multi-entry
    one (``content.entries[].register``), which is what a stats-block uses.
    """
    content = widget.get("content") if isinstance(widget.get("content"), dict) else {}
    out = []
    for src in [content] + [
        e for e in (content.get("entries") or []) if isinstance(e, dict)
    ]:
        reg = src.get("register")
        if isinstance(reg, str) and reg and not reg.startswith("@"):
            out.append(reg)
    return out


def _overlap(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return not (ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay)


# --------------------------------------------------------------------------
# Per-page checks.
# --------------------------------------------------------------------------
def check_page(path, page, page_ids, findings):
    pid = page.get("id", "?")
    cfg = page.get("config") if isinstance(page.get("config"), dict) else {}

    # (a) render-path shadowing.
    if page.get("widgets") and cfg.get("widgets"):
        findings.append(
            f"{path}: page '{pid}' — page-level widgets[] AND config.widgets both "
            f"present (render-path shadowing, ADR-062 rule 1/5)"
        )

    # (b) deprecated summaryAggregates.
    if "summaryAggregates" in cfg:
        findings.append(
            f"{path}: page '{pid}' — config.summaryAggregates is deprecated on "
            f"detail pages (ADR-062 rule 2) — use an in-grid stats-block widget"
        )

    # (c) widgets <-> layout integrity.
    widgets = cfg.get("widgets") if isinstance(cfg.get("widgets"), list) else []
    layout = cfg.get("layout") if isinstance(cfg.get("layout"), list) else []
    if widgets or layout:
        widget_ids = [w.get("id") for w in widgets if isinstance(w, dict) and w.get("id")]
        layout_ids = [
            l.get("widgetId") for l in layout if isinstance(l, dict) and l.get("widgetId")
        ]
        from collections import Counter
        wc = Counter(widget_ids)
        lc = Counter(layout_ids)
        # A CONTAINER WIDGET PLACES ITS OWN CHILDREN, so those children are
        # correctly absent from `layout`. A `tabs` widget names the widgets it
        # holds in `content.tabs[]`; the widget renders them inside its panels,
        # and a layout cell for one would render it TWICE — once in the tab and
        # once loose on the grid. Rule 8 predates container widgets and read
        # every such child as unplaced.
        contained = _contained_widget_ids(widgets)
        # THE SIDE COLUMN IS A PLACEMENT TOO. `config.sideColumn` names page
        # widgets by id and CnDetailPage renders them beside the body, so they
        # are correctly absent from `layout`. Rule 8 predates the side column
        # and read every such widget as unplaced (18 findings on portaliq's
        # five detail pages, 2026-10-12, every one of them rendered).
        side = _side_column_widget_ids(cfg)
        side_count = Counter(side)
        # THE BAND IS A PLACEMENT TOO, with the same two defects as the side
        # column: a band widget that also has a layout cell renders twice, and
        # a band entry naming no declared widget renders nothing.
        band = _band_widget_ids(cfg)
        band_count = Counter(band)
        # THE HEADER IS A PLACEMENT TOO (`config.headerWidget`): one declared
        # widget drawn in the header row and kept out of the body grid.
        header = _header_widget_id(cfg)
        for wid in sorted(set(widget_ids)):
            n = lc.get(wid, 0)
            if header and wid == header:
                if n:
                    findings.append(
                        f"{path}: page '{pid}' — widget '{wid}' is the "
                        f"config.headerWidget AND has {n} layout cell(s), so "
                        f"it renders twice (ADR-062 rule 8)"
                    )
                continue
            if wid in band_count:
                if n:
                    findings.append(
                        f"{path}: page '{pid}' — widget '{wid}' is in "
                        f"config.band AND has {n} layout cell(s), so it "
                        f"renders twice (ADR-062 rule 8)"
                    )
                if band_count[wid] > 1:
                    findings.append(
                        f"{path}: page '{pid}' — widget '{wid}' is named "
                        f"{band_count[wid]} times in config.band, so it "
                        f"renders {band_count[wid]} times (ADR-062 rule 8)"
                    )
                if wid in side_count:
                    findings.append(
                        f"{path}: page '{pid}' — widget '{wid}' is in "
                        f"config.band AND config.sideColumn, so it renders "
                        f"twice (ADR-062 rule 8)"
                    )
                continue
            if wid in side_count:
                # Placed by the side column. Still worth saying: a second
                # placement, which renders the widget twice.
                if n:
                    findings.append(
                        f"{path}: page '{pid}' — widget '{wid}' is in "
                        f"config.sideColumn AND has {n} layout cell(s), so it "
                        f"renders twice (ADR-062 rule 8)"
                    )
                # NOT a finding: the same widget in the side column AND in a
                # tab. pipelinq's ContactDetail and shillinq's CustomerDetail
                # ship a History card beside the body and a History tab, one
                # of the two out of sight at any time. Whether that is wanted
                # is a design call, not an integrity defect.
                if side_count[wid] > 1:
                    findings.append(
                        f"{path}: page '{pid}' — widget '{wid}' is named "
                        f"{side_count[wid]} times in config.sideColumn, so it "
                        f"renders {side_count[wid]} times (ADR-062 rule 8)"
                    )
                continue
            if wid in contained:
                # Placed by its container. The one thing still worth saying is
                # if it ALSO has a grid cell, which is the double-render.
                if n:
                    findings.append(
                        f"{path}: page '{pid}' — widget '{wid}' is held by a "
                        f"container widget AND has {n} layout cell(s), so it "
                        f"renders twice (ADR-062 rule 8)"
                    )
                continue
            if n != 1:
                findings.append(
                    f"{path}: page '{pid}' — widget '{wid}' maps to {n} layout "
                    f"cell(s) (expected exactly 1) (ADR-062 rule 8)"
                )
        for lid in set(layout_ids):
            if wc.get(lid, 0) == 0:
                findings.append(
                    f"{path}: page '{pid}' — layout cell references widgetId "
                    f"'{lid}' with no matching config.widgets[].id"
                )
        # A side column entry that names no declared widget is dropped by
        # CnDetailPage without a word: the card is simply not there.
        for sid in sorted(set(side)):
            if wc.get(sid, 0) == 0:
                findings.append(
                    f"{path}: page '{pid}' — config.sideColumn names widget "
                    f"'{sid}' with no matching config.widgets[].id, so the "
                    f"card is never rendered"
                )
        if header and wc.get(header, 0) == 0:
            findings.append(
                f"{path}: page '{pid}' — config.headerWidget names widget "
                f"'{header}' with no matching config.widgets[].id, so the "
                f"header draws nothing"
            )
        for bid in sorted(set(band)):
            if wc.get(bid, 0) == 0:
                findings.append(
                    f"{path}: page '{pid}' — config.band names widget "
                    f"'{bid}' with no matching config.widgets[].id, so it "
                    f"is never rendered"
                )
        # overlap on the 12-col grid.
        cells = []
        for l in layout:
            if not isinstance(l, dict):
                continue
            try:
                cells.append((
                    (int(l["gridX"]), int(l["gridY"]), int(l["gridWidth"]), int(l["gridHeight"])),
                    l.get("widgetId", "?"),
                ))
            except (KeyError, TypeError, ValueError):
                continue
        for i in range(len(cells)):
            for j in range(i + 1, len(cells)):
                if _overlap(cells[i][0], cells[j][0]):
                    findings.append(
                        f"{path}: page '{pid}' — layout cells overlap: "
                        f"'{cells[i][1]}' {cells[i][0]} vs '{cells[j][1]}' {cells[j][0]}"
                    )

    # (d) sidebar tabs.
    sidebar = cfg.get("sidebar") if isinstance(cfg.get("sidebar"), dict) else {}
    for tab in sidebar.get("tabs", []) if isinstance(sidebar.get("tabs"), list) else []:
        if not isinstance(tab, dict):
            continue
        if tab.get("component") == "CnAuditTrailTab":
            findings.append(
                f"{path}: page '{pid}' — sidebar tab component 'CnAuditTrailTab' "
                f"does not resolve; use widgets:[{{type:'audit'}}] (ADR-062 rule 9)"
            )
        for w in tab.get("widgets", []) if isinstance(tab.get("widgets"), list) else []:
            if isinstance(w, dict) and w.get("type") == "audit-trail":
                findings.append(
                    f"{path}: page '{pid}' — sidebar tab widget type 'audit-trail' "
                    f"— the built-in key is 'audit'"
                )

    # (e) icons — widget defs.
    icons = []
    _collect(widgets, "icon", icons)
    # EITHER registry resolves the name — see _app_registered_icons(). The app's
    # own registration is checked first by CnIcon, so requiring DASHBOARD_ICONS
    # membership alone reported working icons as broken (.github#521).
    resolvable = ICON_REGISTRY | _app_registered_icons(path)
    for ic in icons:
        if isinstance(ic, str) and ic and ic not in resolvable:
            # THE SYMPTOM IS SILENT, NOT A '?' (.github#304).
            #
            # This message used to say the icon "renders the '?' fallback".
            # It does not. Read from nextcloud-vue
            # src/components/CnWidgetGrid/widgetIcons.js:
            #
            #     export const DEFAULT_ICON = 'ViewDashboard'
            #     export function getIconComponent (name) {
            #         …
            #         return DASHBOARD_ICONS[name] || DASHBOARD_ICONS[DEFAULT_ICON]
            #     }
            #
            # An unknown name resolves to ViewDashboard — verified as
            # DEFAULT_ICON in every shipped build checked (1.0.0-beta.197,
            # 1.0.0-beta.220, 2.2.0-vue3.3, 2.2.0-vue3.6). A '?' would at least
            # look broken; a generic dashboard glyph looks deliberate, so the
            # author's intent is lost INVISIBLY. That is worse to triage, and
            # saying it accurately is the difference between "someone will
            # notice this in review" and "nobody ever will".
            findings.append(
                f"{path}: page '{pid}' — widget icon '{ic}' is not in the shared "
                f"icon registry, so it silently renders the DEFAULT icon "
                f"('ViewDashboard') instead — the intent is lost with no visible "
                f"breakage (ADR-062 rule 8). Checked against BOTH registries "
                f"CnIcon consults — the shared widget vocabulary and this app's "
                f"own src/icons.js — so registering it in either one resolves it"
            )

    # (f) viewAllRoute / rowRoute must resolve to a page id.
    for key in ("viewAllRoute", "rowRoute"):
        routes = []
        _collect(cfg, key, routes)
        for r in routes:
            if isinstance(r, str) and r and r not in page_ids:
                findings.append(
                    f"{path}: page '{pid}' — {key} '{r}' does not resolve to an "
                    f"existing page id in the merged manifest"
                )

    # (f2) The OBJECT route form: `"route": {"name": "<pageId>", "query": {...}}`,
    # used by stats-block entries[] to deep-link a KPI. The renderer calls
    # `router.resolve({name, query})` inside a COMPUTED and reads `.href` off the
    # result, so an unresolvable name throws and the page emits console errors on
    # every mount — it does not degrade to a dead link.
    #
    # This form is invisible to (f), which only inspects string values. Observed
    # 2026-08-03 on openconnector: deleting the EventDeliveries page during the
    # ADR-080 dead-letter merge left two ConsumerDetail stats entries pointing at
    # it. A string-only scan reported "no unresolvable route refs" while the E2E
    # suite failed on ConsumerDetail — the check and the symptom disagreed, and
    # the check was wrong.
    objroutes = []
    _collect(cfg, "route", objroutes)
    for r in objroutes:
        if isinstance(r, dict):
            name = r.get("name")
            if isinstance(name, str) and name and name not in page_ids:
                findings.append(
                    f"{path}: page '{pid}' — route object {{name: '{name}'}} does not "
                    f"resolve to an existing page id in the merged manifest "
                    f"(router.resolve() throws inside a computed, so the page emits "
                    f"console errors on mount)"
                )



    # (g) cross-app widgets must declare requiredApp.
    #
    # A widget reading another app's register renders a value whether or not
    # that app is installed: the query 404s and an aggregation shows 0, which
    # is what a real zero shows. dossiq's hours tile did exactly this on every
    # install without humaniq and looked correct doing it. `requiredApp` makes
    # the host render a set-up state instead of asking.
    #
    # Skipped entirely when the app ships no register file — then we do not
    # know which registers are its own, and every widget would be flagged.
    own_registers = _app_own_registers(path)
    if own_registers:
        for w in widgets:
            if not isinstance(w, dict):
                continue
            if w.get("requiredApp") or (
                isinstance(w.get("content"), dict) and w["content"].get("requiredApp")
            ):
                continue
            for reg in _widget_registers(w):
                if reg not in own_registers:
                    findings.append(
                        f"{path}: page '{pid}' — widget '{w.get('id')}' reads register "
                        f"'{reg}', which this app does not ship, but declares no "
                        f"'requiredApp'. Without it the widget queries an app that may "
                        f"not be installed and renders 0 / empty rather than saying so."
                    )
                    break

def check_file(path, page_ids, findings, base_ref):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        doc = _Parser(text).parse()
    except (OSError, ValueError) as exc:
        findings.append(f"{path}: PARSE ERROR — {exc}")
        return

    changed = _changed_lines(path, base_ref) if base_ref else None
    for page in _pages_of(doc):
        if not isinstance(page, dict) or page.get("type") != "detail":
            continue
        if changed is not None:
            span = range(getattr(page, "start_line", 0), getattr(page, "end_line", 0) + 1)
            if not any(ln in changed for ln in span):
                continue  # page untouched by the diff (ADR-020)
        check_page(path, page, page_ids, findings)


_USAGE = (
    "usage: check_detail_page_discipline.py <logfile> <manifest.json>...\n"
    "\n"
    "This helper writes its findings to <logfile> and ALWAYS exits 0 when it\n"
    "runs — the runner decides FAIL by COUNTING LOG LINES, so the exit status\n"
    "is not the verdict and a clean exit proves nothing about the result.\n"
    "To read a verdict, read the log.\n"
    "\n"
    "It takes no options. `--app-dir` in particular is NOT this helper's\n"
    "interface (it is check_visual_coverage.py's): passing it used to make\n"
    "argv[1] the literal string '--app-dir', inspect nothing, print nothing\n"
    "and exit 0 — a perfect silent false green over a tree with real findings.\n"
    "See .github#304.\n"
)


def main(argv):
    # A MALFORMED INVOCATION MUST NOT LOOK CLEAN (.github#304).
    #
    # This used to be `if len(argv) < 3: return 0`, so every wrong call — a
    # missing log path, an option this helper does not take — produced empty
    # output and success. Measured:
    #
    #   check_detail_page_discipline.py --app-dir .
    #     EXIT=0  stdout: 0 lines  stderr: 0 bytes   <- inspected NOTHING
    #
    #   check_detail_page_discipline.py <log> <24 manifests>   (the real contract)
    #     EXIT=0  stderr: 0 bytes  findings written to the log: 28
    #
    # Two indistinguishable clean exits, one of which had opened no file at
    # all. The runner reads `_dpd_rc`, so returning non-zero here surfaces as
    # `SKIPPED (wiring)` — "no verdict was produced" — instead of PASS.
    if len(argv) < 3 or any(a.startswith("-") for a in argv[1:]):
        sys.stderr.write(_USAGE)
        return 2
    log_path = argv[1]
    paths = argv[2:]
    base_ref = os.environ.get("HYDRA_GATE_BASE_REF", "").strip()
    findings = []
    page_ids = _all_page_ids(paths, findings)
    for p in paths:
        check_file(p, page_ids, findings, base_ref)
    with open(log_path, "a", encoding="utf-8") as g:
        for msg in findings:
            g.write(msg + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
