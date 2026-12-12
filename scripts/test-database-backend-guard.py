#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V.
"""Prove the PHPUnit job's database guard accepts its own backend and nothing else.

After `maintenance:install`, the `Install Nextcloud` step of the phpunit job
reads `dbtype` back and fails the leg when the server is not on the backend the
leg is named for. Nextcloud records an `--database sqlite` install as `sqlite3`
and a mariadb install as `mysql`, so the guard has to accept those, and still
reject a leg that fell back to another backend.

The step's `run:` script is read from the SHIPPED workflow and executed with a
stub `php` on PATH that reports a chosen `dbtype`, so a change to the guard is
tested, not a copy of it.

--positive-control disables the comparison and requires the mismatch cases to
stop failing, which shows the suite can see a guard that never fires.

Usage:  test-database-backend-guard.py [--positive-control] [workflow.yml]
"""

import os
import subprocess
import sys
import tempfile

import yaml

STEP = "Install Nextcloud"
COMPARISON = '"$(backend "$ACTUAL")" != "$(backend "$DB")"'

STUB_PHP = """#!/bin/sh
if [ "$1 $2 $3" = "occ config:system:get dbtype" ]; then
  echo "$FAKE_DBTYPE"
fi
exit 0
"""

# (leg name, dbtype the server reports, guard should pass)
CASES = [
    ("sqlite", "sqlite3", True),
    ("sqlite", "sqlite", True),
    ("mysql", "mysql", True),
    ("mariadb", "mysql", True),
    ("pgsql", "pgsql", True),
    ("mysql", "sqlite3", False),
    ("mariadb", "sqlite3", False),
    ("pgsql", "sqlite3", False),
    ("sqlite", "pgsql", False),
    ("mysql", "pgsql", False),
    ("pgsql", "mysql", False),
]


def run_case(script, database, dbtype, workdir):
    body = (script
            .replace("${{ matrix.database }}", database)
            .replace("${{ inputs.additional-apps }}", "[]"))
    env = dict(os.environ)
    env["PATH"] = os.path.join(workdir, "bin") + os.pathsep + env["PATH"]
    env["FAKE_DBTYPE"] = dbtype
    proc = subprocess.run(["bash", "-e", "-c", body], cwd=workdir, env=env,
                          capture_output=True, text=True)
    return proc.returncode == 0, (proc.stdout + proc.stderr).strip()


def main(argv):
    positive = "--positive-control" in argv
    paths = [a for a in argv if not a.startswith("--")]
    path = paths[0] if paths else ".github/workflows/quality.yml"
    doc = yaml.safe_load(open(path))

    steps = {s.get("name"): s for s in doc["jobs"]["phpunit"]["steps"]}
    step = steps.get(STEP)
    if step is None:
        print("FAIL: the phpunit job has no %r step" % STEP)
        return 1
    script = step["run"]
    if COMPARISON not in script:
        print("FAIL: the guard's comparison %s is not in the step" % COMPARISON)
        return 1
    if positive:
        script = script.replace(COMPARISON, '"$ACTUAL" != "$ACTUAL"')

    errors = []
    with tempfile.TemporaryDirectory() as workdir:
        os.makedirs(os.path.join(workdir, "bin"))
        os.makedirs(os.path.join(workdir, "server", "config"))
        stub = os.path.join(workdir, "bin", "php")
        with open(stub, "w") as fh:
            fh.write(STUB_PHP)
        os.chmod(stub, 0o755)
        for database, dbtype, want in CASES:
            ok, out = run_case(script, database, dbtype, workdir)
            if ok != want:
                errors.append("leg %r on dbtype %r: guard %s, want %s (%s)" % (
                    database, dbtype, "passed" if ok else "failed",
                    "pass" if want else "fail", out.splitlines()[-1] if out else "no output"))

    if positive:
        if errors:
            print("positive control OK: with the comparison disabled the suite fails:")
            for e in errors:
                print("  " + e)
            return 0
        print("FAIL: the positive control did not make the suite fail")
        return 1
    if errors:
        for e in errors:
            print("FAIL: " + e)
        return 1
    print("OK: the database guard accepts each leg's own backend (sqlite as sqlite3) and rejects a fallback")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
