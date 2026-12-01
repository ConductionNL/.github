#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 137 — lib-vocabulary (hydra ADR-130 Decision 2).

The top level of `lib/` is a closed list of directories:

  stock Nextcloud  AppInfo Controller Service Db Migration Settings Listener
                   Event Command BackgroundJob Exception Repair Dashboard
                   Notification Middleware Provider Search Activity
  contracts        Kernel Contract
  fleet            Sections Portal Lifecycle Mcp Resources

One name per role: `lib/EventListener/` is retired for `lib/Listener/`, and
`lib/Cron/` and `lib/Job/` for `lib/BackgroundJob/`.

A second layout is allowed (Ruben, 2026-11-30): an AREA directory,
`lib/<Area>/<Role>/`, as openregister's `lib/Search/<layer>/`. An area
directory holds only role directories (the stock Nextcloud names), plus the
area's `*Registrar.php` (Decision 3: each area registers its own bindings).

FINDINGS, one per top-level directory:
  retired        EventListener, Cron or Job; names the directory to use
  single-class   outside the list and holding exactly one PHP class; the
                 class collapses into Service/
  not-an-area    outside the list, holding role directories AND something
                 else (files, or a directory that is not a role)
  unknown        outside the list and not an area directory

Only top-level directories are judged. Files at the top of `lib/` are not
directories and are not judged.

Exit codes: 0 no findings · 1 findings · 4 no lib/ directory to judge.
"""
from __future__ import annotations

import argparse
import os
import sys

GATE = "[gate-137] lib-vocabulary"

STOCK = ("AppInfo", "Controller", "Service", "Db", "Migration", "Settings", "Listener", "Event", "Command",
         "BackgroundJob", "Exception", "Repair", "Dashboard", "Notification", "Middleware", "Provider", "Search",
         "Activity")
CONTRACTS = ("Kernel", "Contract")
FLEET = ("Sections", "Portal", "Lifecycle", "Mcp", "Resources")
ALLOWED = set(STOCK) | set(CONTRACTS) | set(FLEET)
ROLES = set(STOCK)
RETIRED = {"EventListener": "Listener", "Cron": "BackgroundJob", "Job": "BackgroundJob"}


def _php_count(path: str) -> int:
    n = 0
    for _, _, files in os.walk(path):
        n += sum(1 for f in files if f.endswith(".php"))
    return n


def judge_dir(lib: str, name: str) -> tuple[str, str] | None:
    """(kind, detail) for one top-level lib/ directory, or None when it conforms."""
    if name in ALLOWED:
        return None
    if name in RETIRED:
        return "retired", f"is retired; its classes move to lib/{RETIRED[name]}/"
    path = os.path.join(lib, name)
    entries = sorted(os.listdir(path))
    subdirs = [e for e in entries if os.path.isdir(os.path.join(path, e))]
    # Decision 3: an area registers its own bindings through one registrar,
    # which sits at the area's root beside its role directories.
    files = [e for e in entries if not os.path.isdir(os.path.join(path, e)) and not e.endswith("Registrar.php")]
    roles = [d for d in subdirs if d in ROLES]
    others = [d for d in subdirs if d not in ROLES]
    if roles and not others and not files:
        return None
    if _php_count(path) == 1:
        return "single-class", "holds one PHP class; a single class is not a namespace and collapses into lib/Service/"
    if roles:
        stray = [f"{d}/" for d in others] + files
        shown = ", ".join(stray[:5]) + (f" and {len(stray) - 5} more" if len(stray) > 5 else "")
        return "not-an-area", (f"holds role directories ({', '.join(roles)}) and also {shown}; "
                               "an area directory holds only role directories")
    return "unknown", ("is outside the closed list; move its classes into a role directory, or make it an area "
                       "directory of role directories (lib/<Area>/<Role>/)")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", default=".")
    args = ap.parse_args(argv)
    lib = os.path.join(args.root, "lib")
    dirs = sorted(d for d in os.listdir(lib) if os.path.isdir(os.path.join(lib, d))) if os.path.isdir(lib) else []
    if not dirs:
        print(f"{GATE}: checked 0 top-level lib/ director(y/ies), 0 finding(s): this repo has no lib/ directory")
        return 4
    findings, areas = [], 0
    for name in dirs:
        verdict = judge_dir(lib, name)
        if verdict is None:
            areas += name not in ALLOWED
            continue
        findings.append((name, *verdict))
    for name, kind, detail in findings:
        print(f"  lib/{name}/ [{kind}] {detail}")
    print(f"{GATE}: checked {len(dirs)} top-level lib/ director(y/ies) ({len(dirs) - areas - len(findings)} "
          f"in the list, {areas} area director(y/ies)), {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
