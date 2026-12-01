#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Gate 138 frontend-bundle-hygiene (hydra ADR-131 frontend platform and build).

Four rules about what an app's production bundle carries:

devtool
    The production build sets ``devtool: 'hidden-source-map'`` (webpack) or
    ``build.sourcemap: 'hidden'`` (vite): maps are built but not referenced
    from the shipped bundle. ``'source-map'`` publishes the sources, ``false``
    leaves nothing to debug a production stack trace with, and a config that
    sets nothing inherits ``'source-map'`` from @nextcloud/webpack-vue-config.
    In a ternary such as ``isDev ? 'cheap-source-map' : 'hidden-source-map'``
    the production branch is judged; the last assignment wins.
unused-dependency
    Every package under ``dependencies`` in package.json is imported somewhere:
    ``src/``, a root build config (``*.config.*``, ``.babelrc``), or named by
    package.json itself (``browserslist``, scripts). A package that is a
    ``peerDependency`` of another declared dependency (read from
    package-lock.json, then node_modules) is exempt: ADR-131 has apps declare
    exactly the peers nc-vue lists. ``@types/*`` is exempt.
lodash-barrel
    lodash is imported per function (``lodash/cloneDeep``), never as the full
    ``lodash`` barrel.
vue-apexcharts
    Charts use nc-vue's ``CnChartWidget``; no file imports ``vue-apexcharts``
    or ``vue3-apexcharts``.

Scope (ADR-020): with ``--changed-files-file`` only what the diff touched is
judged. The devtool rule runs when a build config changed, the dependency rule
when package.json changed (and with ``--base``, only for dependencies the diff
added), the import rules on changed files under ``src/``.

Exit codes: 0 pass, 1 findings, 2 error, 4 not applicable. Every finished run
prints ``[gate-138] frontend-bundle-hygiene: checked ...`` or ``FAIL: N
finding(s)``; a run without that line did not finish.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from source_scope import js_comment_mask, mask_html_comments  # noqa: E402

TAG = "[gate-138] frontend-bundle-hygiene:"
SOURCE_EXT = (".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx", ".vue", ".css", ".scss", ".sass", ".less")
WEBPACK_CONFIGS = ("webpack.config.js", "webpack.config.cjs", "webpack.config.mjs", "webpack.config.ts")
VITE_CONFIGS = ("vite.config.js", "vite.config.cjs", "vite.config.mjs", "vite.config.ts")
SKIP_DIRS = {"node_modules", "vendor", "dist", "custom_apps", ".git"}

# An import specifier: ES import/export-from, dynamic import(), require(),
# CSS @import, and the bare side-effect import.
_SPECIFIER = re.compile(
    r"""(?:\bfrom\s*|\bimport\s*\(\s*|\bimport\s+|\brequire(?:\.resolve)?\s*\(\s*|@import\s+(?:url\(\s*)?|@use\s+)"""
    r"""['"]~?([^'"\s]+)['"]"""
)
_DEVTOOL = re.compile(r"""(?:\.devtool\s*=|\bdevtool\s*:)\s*([^\n;,]+(?:\?[^\n;]+)?)""")
_SOURCEMAP = re.compile(r"""\bsourcemap\s*:\s*([^\n,}]+)""")
_LITERAL = re.compile(r"""^\s*(?:(['"`])([^'"`]*)\1|(false|true))\s*$""")
_TERNARY = re.compile(r"""^(.*?)\?(.*):(.*)$""", re.S)
_DEV_COND = re.compile(r"""isDev|isDevelopment|['"]development['"]\s*===|===\s*['"]development['"]|!==\s*['"]production['"]|!\s*isProd""")
_PROD_COND = re.compile(r"""isProd|isProduction|===\s*['"]production['"]|['"]production['"]\s*===|!\s*isDev""")
_APEX = ("vue-apexcharts", "vue3-apexcharts")


def package_name(spec: str) -> str | None:
    """The npm package a bare specifier resolves to, or None for a relative/aliased path."""
    if spec.startswith((".", "/", "@/", "~/", "#")) or ":" in spec:
        return None
    parts = spec.split("/")
    if spec.startswith("@"):
        return "/".join(parts[:2]) if len(parts) >= 2 else None
    return parts[0]


def code_view(path: str, text: str) -> str:
    """The text with comments blanked, string literals kept (the evidence is a specifier)."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".vue":
        return mask_html_comments(text)
    if ext in (".css", ".scss", ".sass", ".less"):
        return re.sub(r"/\*.*?\*/", lambda m: " " * len(m.group(0)), text, flags=re.S)
    return js_comment_mask(text)


def specifiers(path: str, text: str):
    """Yield (line, specifier) for every import in a source file."""
    view = code_view(path, text)
    for m in _SPECIFIER.finditer(view):
        yield view.count("\n", 0, m.start()) + 1, m.group(1)


def walk_sources(root: Path, sub: str) -> list[str]:
    out = []
    base = root / sub
    if not base.is_dir():
        return out
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name.endswith(SOURCE_EXT):
                out.append(os.path.relpath(os.path.join(dirpath, name), root))
    return sorted(out)


def read(root: Path, rel: str) -> str:
    try:
        return (root / rel).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


# --------------------------------------------------------------------------
# devtool
# --------------------------------------------------------------------------

def production_value(expr: str) -> str | None:
    """The literal a devtool expression yields in production, or None when unreadable."""
    expr = expr.strip().rstrip(",").strip()
    lit = _LITERAL.match(expr)
    if lit:
        return lit.group(2) if lit.group(2) is not None else lit.group(3)
    tern = _TERNARY.match(expr)
    if tern:
        cond, a, b = tern.group(1), tern.group(2), tern.group(3)
        if _DEV_COND.search(cond):
            return production_value(b)
        if _PROD_COND.search(cond):
            return production_value(a)
    return None


def check_devtool(root: Path) -> tuple[str | None, list[str]]:
    """(config judged, findings). No webpack or vite config: (None, [])."""
    for name in WEBPACK_CONFIGS:
        if (root / name).is_file():
            view = js_comment_mask(read(root, name))
            hits = list(_DEVTOOL.finditer(view))
            if not hits:
                return name, [f"{name}: no devtool is set, so production inherits 'source-map' from "
                              "@nextcloud/webpack-vue-config and publishes the sources; set "
                              "`webpackConfig.devtool = isDev ? 'cheap-source-map' : 'hidden-source-map'`"]
            last = hits[-1]
            line = view.count("\n", 0, last.start()) + 1
            value = production_value(last.group(1))
            if value == "hidden-source-map":
                return name, []
            if value is None and "hidden-source-map" in last.group(1):
                return name, []
            shown = repr(value) if value is not None else f"`{last.group(1).strip()}`"
            return name, [f"{name}:{line}: production devtool is {shown}, expected 'hidden-source-map' "
                          "(maps are built but not referenced from the shipped bundle)"]
    for name in VITE_CONFIGS:
        if (root / name).is_file():
            view = js_comment_mask(read(root, name))
            hits = list(_SOURCEMAP.finditer(view))
            if not hits:
                return name, [f"{name}: build.sourcemap is not set, so production ships no source map; "
                              "set `sourcemap: 'hidden'`"]
            last = hits[-1]
            line = view.count("\n", 0, last.start()) + 1
            value = production_value(last.group(1))
            if value == "hidden" or (value is None and "'hidden'" in last.group(1)):
                return name, []
            shown = repr(value) if value is not None else f"`{last.group(1).strip()}`"
            return name, [f"{name}:{line}: production build.sourcemap is {shown}, expected 'hidden'"]
    return None, []


# --------------------------------------------------------------------------
# declared dependencies
# --------------------------------------------------------------------------

def peer_names(root: Path, deps: set[str]) -> set[str]:
    """Every package that is a peerDependency of a declared dependency."""
    peers: set[str] = set()
    lock = root / "package-lock.json"
    if lock.is_file():
        try:
            data = json.loads(lock.read_text(encoding="utf-8"))
            for dep in deps:
                entry = data.get("packages", {}).get(f"node_modules/{dep}", {})
                peers.update(entry.get("peerDependencies", {}) or {})
        except (OSError, ValueError):
            pass
    for dep in deps:
        manifest = root / "node_modules" / dep / "package.json"
        if manifest.is_file():
            try:
                peers.update(json.loads(manifest.read_text(encoding="utf-8")).get("peerDependencies", {}) or {})
            except (OSError, ValueError):
                pass
    return peers


def base_dependencies(root: Path, base: str | None) -> set[str] | None:
    """The dependency names of package.json at the base ref, or None when unreadable."""
    if not base:
        return None
    try:
        out = subprocess.run(["git", "-c", "safe.directory=*", "-C", str(root), "show", f"{base}:package.json"],
                             capture_output=True, text=True, check=True).stdout
        return set((json.loads(out).get("dependencies") or {}).keys())
    except (subprocess.CalledProcessError, OSError, ValueError):
        return None


def check_dependencies(root: Path, pkg: dict, only: set[str] | None) -> tuple[int, list[str]]:
    deps = set((pkg.get("dependencies") or {}).keys())
    judged = {d for d in deps if not d.startswith("@types/")}
    if only is not None:
        judged &= only
    if not judged:
        return 0, []
    used: set[str] = set()
    files = walk_sources(root, "src")
    for name in sorted(os.listdir(root)):
        if (re.match(r".*\.config\.(c|m)?[jt]s$", name) or name in (".babelrc", ".babelrc.js")) \
                and (root / name).is_file():
            files.append(name)
    for rel in files:
        for _, spec in specifiers(rel, read(root, rel)):
            name = package_name(spec)
            if name:
                used.add(name)
    rest = {k: v for k, v in pkg.items() if k not in ("dependencies", "devDependencies", "peerDependencies",
                                                       "optionalDependencies", "overrides", "name")}
    rest_text = json.dumps(rest)
    peers = peer_names(root, deps)
    findings = []
    for dep in sorted(judged):
        named = re.search(r"(?<![\w@/.-])" + re.escape(dep) + r"(?![\w-])", rest_text)
        if dep in used or dep in peers or named:
            continue
        findings.append(f"package.json: dependency '{dep}' is declared and imported nowhere in src/ or the "
                        "build config, and no other dependency lists it as a peer; remove it")
    return len(judged), findings


# --------------------------------------------------------------------------
# imports
# --------------------------------------------------------------------------

def check_imports(root: Path, files: list[str]) -> list[str]:
    findings = []
    for rel in files:
        for line, spec in specifiers(rel, read(root, rel)):
            if spec == "lodash":
                findings.append(f"{rel}:{line}: imports the full lodash barrel; import per function "
                                "(`import cloneDeep from 'lodash/cloneDeep'`)")
            elif package_name(spec) in _APEX:
                findings.append(f"{rel}:{line}: imports '{spec}' directly; charts use nc-vue's CnChartWidget")
    return findings


# --------------------------------------------------------------------------

def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("root")
    ap.add_argument("--changed-files-file", help="diff scope: one changed path per line")
    ap.add_argument("--base", help="base ref, to judge only dependencies the diff added")
    args = ap.parse_args(argv)
    root = Path(args.root)

    if not (root / "package.json").is_file():
        print(f"{TAG} no package.json, so this repo builds no frontend bundle to judge.")
        return 4
    try:
        pkg = json.loads((root / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"{TAG} package.json is not valid JSON: {exc}")
        return 2

    changed: list[str] | None = None
    if args.changed_files_file:
        changed = [ln.strip() for ln in Path(args.changed_files_file).read_text(encoding="utf-8").splitlines()
                   if ln.strip()]

    findings: list[str] = []
    census = []

    judge_devtool = changed is None or any(c in WEBPACK_CONFIGS + VITE_CONFIGS for c in changed)
    if judge_devtool:
        config, found = check_devtool(root)
        if config:
            census.append(config)
            findings += found

    if changed is None or "package.json" in changed:
        only = None
        if changed is not None:
            before = base_dependencies(root, args.base)
            if before is not None:
                only = set((pkg.get("dependencies") or {}).keys()) - before
        n, found = check_dependencies(root, pkg, only)
        if n:
            census.append(f"{n} dependenc{'y' if n == 1 else 'ies'}")
        findings += found

    if changed is None:
        src_files = walk_sources(root, "src")
    else:
        src_files = [c for c in changed if c.startswith("src/") and c.endswith(SOURCE_EXT) and (root / c).is_file()]
    if src_files:
        census.append(f"{len(src_files)} source file(s)")
        findings += check_imports(root, src_files)

    if not census:
        print(f"{TAG} the diff touched no build config, no new dependency and no file under src/, "
              "so nothing was judged.")
        return 4
    for f in findings:
        print(f"  {f}")
    if findings:
        print(f"{TAG} FAIL: {len(findings)} finding(s) in {', '.join(census)}")
        return 1
    print(f"{TAG} checked {', '.join(census)}: 0 findings")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
