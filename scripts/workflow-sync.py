#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Render an app's workflow callers from templates/app-workflows (ADR-141).

An app's settings live in its `.github/workflow-sync.yml`:

    quality: |          # the `with:` block of the quality call, verbatim
      app-name: planninq
      enable-psalm: true
    fleet: |            # extra inputs for the orchestrator (ci.yml here)
      enable-l10n-parity: true
    release: |          # extra inputs for the release calls
      verify-vendor-deps: true
    keep:               # workflow files the sync must leave alone
      - container-image.yml

The blocks are literal text, so the comments that explain an app's settings
survive the sync. When an app has no `.github/workflow-sync.yml` yet, it is
bootstrapped from the app's current workflow files, and the bootstrap is part
of the sync pull request, so a reviewer sees exactly what was carried over.

Usage:
  workflow-sync.py apply <app-dir> --app <id> --pin <sha> [--pin-note <text>]

`apply` writes the synced files into <app-dir>, deletes every other workflow
file that is not on the keep list, and prints a summary. It exits 2 (and
changes nothing) when the app has workflow jobs the sync does not know how to
carry over: those apps are migrated by hand first.
"""
import argparse
import os
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "templates" / "app-workflows"
SYNCED = ("ci.yml", "release.yml", "mirror.yml")
CONFIG = ".github/workflow-sync.yml"

# Files the canonical set replaces, with the jobs each may hold. A file with a
# job outside its set carries something the sync would silently drop.
ABSORBED = {
    "code-quality.yml": {"quality", "l10n-parity"},
    "branch-protection.yml": {"branch-protection"},
    "codeql.yml": {"analyze"},
    "scorecard.yml": {"analysis"},
    "documentation.yml": {"deploy"},
    "mirror-to-codeberg.yml": {"mirror"},
    "release.yml": {"unstable", "release"},
    "merge-hygiene.yml": {"hygiene"},
    "spec-validation.yml": {"validate"},
    "backport.yml": {"backport"},
    "issue-triage.yml": {"triage"},
    "ci.yml": None,
    "mirror.yml": None,
}
RELEASE_OWN_KEYS = ("release-type", "branch-model", "app-name")


class NeedsHandMigration(Exception):
    pass


def workflow_files(app_dir):
    wf = Path(app_dir) / ".github" / "workflows"
    if not wf.is_dir():
        return []
    return sorted(p.name for p in wf.iterdir() if p.suffix in (".yml", ".yaml") and p.is_file())


def read_workflow(app_dir, name):
    return (Path(app_dir) / ".github" / "workflows" / name).read_text()


def with_block(text, uses_pattern, drop_keys=()):
    """The literal `with:` block of the first job whose `uses:` matches.

    Returned dedented to column 0, comments kept, trailing blanks dropped.
    Top-level keys in drop_keys (single-line ones) are removed.
    """
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^\s+uses:\s*" + uses_pattern, line):
            start = i
            break
    if start is None:
        return ""
    # The job's key line is the nearest line above with a smaller indent.
    uses_indent = len(lines[start]) - len(lines[start].lstrip())
    j = start
    while j > 0 and not (lines[j - 1].strip() and not lines[j - 1].lstrip().startswith("#")
                         and len(lines[j - 1]) - len(lines[j - 1].lstrip()) < uses_indent):
        j -= 1
    job_end = len(lines)
    for k in range(start + 1, len(lines)):
        s = lines[k]
        if s.strip() and not s.lstrip().startswith("#") and len(s) - len(s.lstrip()) < uses_indent:
            job_end = k
            break
    w = None
    for k in range(j, job_end):
        if re.match(r"^\s{%d}with:\s*$" % uses_indent, lines[k]):
            w = k
            break
    if w is None:
        return ""
    body = []
    for k in range(w + 1, job_end):
        s = lines[k]
        if s.strip() and len(s) - len(s.lstrip()) <= uses_indent:
            if s.lstrip().startswith("#"):
                # A comment at job level ends the block only if code follows at
                # that level; keep reading otherwise.
                nxt = next((x for x in lines[k + 1:job_end] if x.strip() and not x.lstrip().startswith("#")), "")
                if nxt and len(nxt) - len(nxt.lstrip()) <= uses_indent:
                    break
                continue
            break
        body.append(s)
    while body and not body[-1].strip():
        body.pop()
    ind = min((len(s) - len(s.lstrip()) for s in body if s.strip()), default=0)
    out = [s[ind:] if s.strip() else "" for s in body]
    if drop_keys:
        out = [s for s in out if not any(re.match(r"^%s:\s" % re.escape(k), s) for k in drop_keys)]
    return "\n".join(out).strip("\n")


def check_known_jobs(app_dir):
    """Raise when an absorbed file holds a job the sync would drop."""
    problems = []
    for name in workflow_files(app_dir):
        allowed = ABSORBED.get(name)
        if allowed is None:
            continue
        doc = yaml.safe_load(read_workflow(app_dir, name)) or {}
        extra = sorted(set((doc.get("jobs") or {}).keys()) - allowed)
        if name == "release.yml" and extra:
            continue  # handled: release.yml with extra jobs is kept as is
        if extra:
            problems.append(f"{name}: jobs {', '.join(extra)}")
    if problems:
        raise NeedsHandMigration("; ".join(problems))


def bootstrap(app_dir, app):
    """A workflow-sync.yml carried over from the app's current files."""
    files = workflow_files(app_dir)
    check_known_jobs(app_dir)
    quality = ""
    if "code-quality.yml" in files:
        quality = with_block(read_workflow(app_dir, "code-quality.yml"), r"ConductionNL/\.github/\.github/workflows/quality\.yml@")
    if not quality:
        quality = f"app-name: {app}"
    fleet = []
    fleet.append(f"enable-codeql: {'true' if 'codeql.yml' in files else 'false'}")
    if "scorecard.yml" in files:
        fleet.append("enable-scorecard: true")
    if "spec-validation.yml" in files:
        fleet.append("enable-spec-validation: true")
    if "code-quality.yml" in files:
        jobs = (yaml.safe_load(read_workflow(app_dir, "code-quality.yml")) or {}).get("jobs") or {}
        if "l10n-parity" in jobs:
            fleet.append("enable-l10n-parity: true")
    if "documentation.yml" in files:
        doc = yaml.safe_load(read_workflow(app_dir, "documentation.yml")) or {}
        w = ((doc.get("jobs") or {}).get("deploy") or {}).get("with") or {}
        for src, dst in (("cname", "docs-cname"), ("docs-hosts", "docs-hosts"), ("worker-name", "docs-worker-name")):
            if w.get(src):
                fleet.append(f"{dst}: {w[src]}")
    release = ""
    keep = []
    if "release.yml" in files:
        rel_text = read_workflow(app_dir, "release.yml")
        jobs = set(((yaml.safe_load(rel_text) or {}).get("jobs") or {}).keys())
        if jobs - ABSORBED["release.yml"]:
            keep.append("release.yml")
        release = with_block(rel_text, r"ConductionNL/\.github/\.github/workflows/release\.yml@", RELEASE_OWN_KEYS)
    keep += [f for f in files if f not in ABSORBED]

    def block(key, text):
        if not text.strip():
            return f"{key}: ''\n"
        return f"{key}: |\n" + "".join(("  " + s if s else "") + "\n" for s in text.splitlines())

    out = [
        "# Settings for ConductionNL/.github workflow-sync (ADR-141).\n",
        "# `quality` is the with: block of the quality call, `fleet` extra inputs\n",
        "# for the orchestrator, `release` extra inputs for the release calls,\n",
        "# `keep` the workflow files the sync leaves alone. Carried over from this\n",
        "# app's workflow files by the first sync; edit here, not in ci.yml.\n",
        block("quality", quality),
        block("fleet", "\n".join(fleet)),
        block("release", release),
    ]
    if keep:
        out.append("keep:\n" + "".join(f"  - {k}\n" for k in keep))
    else:
        out.append("keep: []\n")
    return "".join(out)


def indent(text, n):
    pad = " " * n
    return "\n".join((pad + s) if s.strip() else "" for s in text.splitlines())


def render(config, app, pin, pin_note):
    """{file name: content} for the synced files not on the keep list."""
    keep = set(config.get("keep") or [])
    values = {
        "APP": app,
        "PIN": pin,
        "PIN_NOTE": pin_note,
        "QUALITY_WITH": indent(config.get("quality") or f"app-name: {app}", 6),
        "FLEET_WITH": indent(config.get("fleet") or "", 6),
        "RELEASE_WITH": indent(config.get("release") or "", 6),
    }
    out = {}
    for name in SYNCED:
        if name in keep:
            continue
        text = (TEMPLATES / name).read_text()
        for k, v in values.items():
            text = text.replace("{{%s}}" % k, v)
        # An empty block leaves a blank line inside `with:`; drop it.
        text = re.sub(r"\n\n(?=    secrets:)", "\n", text)
        text = re.sub(r"\n\n(?=\n  [a-z])", "\n", text)
        if re.search(r"\{\{[A-Z_]+\}\}", text):
            raise ValueError(f"{name}: unrendered placeholder")
        yaml.safe_load(text)  # must stay valid YAML
        out[name] = text
    return out


def plan(app_dir, app, pin, pin_note):
    """(writes, deletes, bootstrapped) for one app."""
    cfg_path = Path(app_dir) / CONFIG
    bootstrapped = None
    if cfg_path.is_file():
        cfg_text = cfg_path.read_text()
    else:
        cfg_text = bootstrap(app_dir, app)
        bootstrapped = cfg_text
    config = yaml.safe_load(cfg_text) or {}
    writes = render(config, app, pin, pin_note)
    keep = set(config.get("keep") or [])
    deletes = [f for f in workflow_files(app_dir) if f not in writes and f not in keep]
    return writes, deletes, bootstrapped


def apply(app_dir, app, pin, pin_note):
    writes, deletes, bootstrapped = plan(app_dir, app, pin, pin_note)
    wf = Path(app_dir) / ".github" / "workflows"
    wf.mkdir(parents=True, exist_ok=True)
    if bootstrapped is not None:
        (Path(app_dir) / CONFIG).write_text(bootstrapped)
        print(f"bootstrapped {CONFIG}")
    for name, text in writes.items():
        (wf / name).write_text(text)
        print(f"wrote .github/workflows/{name}")
    for name in deletes:
        os.remove(wf / name)
        print(f"deleted .github/workflows/{name}")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["apply"])
    ap.add_argument("app_dir")
    ap.add_argument("--app", required=True)
    ap.add_argument("--pin", required=True)
    ap.add_argument("--pin-note", default="ConductionNL/.github main, written by workflow-sync")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"[0-9a-f]{40}", a.pin):
        ap.error("--pin must be a full commit sha")
    try:
        apply(a.app_dir, a.app, a.pin, a.pin_note)
    except NeedsHandMigration as e:
        print(f"needs hand migration: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
