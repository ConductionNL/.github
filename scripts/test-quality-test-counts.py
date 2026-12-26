#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Run quality.yml's SHIPPED test-count steps against real tool output.

WHY
---
The Quality Report shows `passed/run` behind each test row. Four inline
programs in quality.yml produce it: one "Record test counts" step each in the
phpunit, newman and playwright jobs, which parse the tool's own output, and
"Compute test counts" in the report job, which turns the recorded files into
the cell. The same step builds the Hydra gates cell from the gate runner's
gates.json, and "Compute row details" builds the Security, License,
app:check-code, REUSE, lockfile sync and axe cells from the small JSON file
each of those jobs writes. Each one reads a format another project owns, and a misreading is
silent: Newman's `stats.assertions.pending` looks like a skip count and is 0 at
the end of every run, so a skipped assertion read as a passed one.

A fifth program decides how many PHPUnit legs owe a count: the nextcloud-matrix
job's "Resolve the install-only database legs" (`database-legs`). Its list of
install-only legs is subtracted from the matrix size, so a caller that sets
only database-test-matrix, or nothing, must get no legs and the full total.

This suite extracts each program from quality.yml by its step `id:` and runs
THAT, the way run-derive-step.py and test-e2e-shard-partition.py do. There is
no second copy of the logic to drift. Extraction is strict: a missing id, a
missing heredoc or an empty body is a failure, never a skipped case.

FIXTURES (scripts/fixtures/test-counts/), all real tool output:

  phpunit-10.5-junit.xml       PHPUnit 10.5.63 `--log-junit`: 2 passing, 1
                               `markTestSkipped`, 1 failing test. Only the
                               absolute paths in `file=` were shortened.
  newman-6.2.2-export.json     newman 6.2.2 `--reporters json` for
                               newman-skip.postman_collection.json: one passing
                               `pm.test`, one `pm.test.skip`, one failing.
  playwright-report/index.html Playwright 1.63.0 HTML report, cut down to its
                               embedded result blob. Six tests: 1 passed, 1
                               failed, 1 `test.skip(true, reason)`, 1
                               `test.fixme`, and in a serial suite with
                               `globalTimeout: 4000` one test interrupted by the
                               timeout and one never started.

  rows/                        The producers behind the row cells, run on what
                               each tool prints:
    composer-2.10-audit.txt      `composer audit --format=plain
                                 --abandoned=report`, composer 2.10.2: six
                                 advisories, one abandoned package.
    composer-audit-ignored.txt   The same, from an integriq CI run: one
                                 advisory the app ignores on purpose.
    npm-10.8-audit-critical.txt  `npm audit --audit-level=critical --omit=dev`,
                                 npm 10.8.2: "2 critical severity
                                 vulnerabilities".
    npm-11.21-audit-high.txt     The same from an opencatalogi CI run, npm
                                 11.21.3: high and moderate only.
    npm-10.8-audit-clean.txt     "found 0 vulnerabilities".
    npm-10.8-ci-desync.txt       `npm ci --dry-run` on a package.json ahead of
                                 its lockfile. Only npm's debug-log path line
                                 was removed.
    reuse-5.1.1-lint.json        `reuse lint --json` from the pinned
                                 fsfe/reuse:5.1.1 image, on a tree with one file
                                 of each kind: complete, no copyright, no
                                 licence, neither, plus an unused licence text.
    check-code-nc35-not-defined.log
                                 occ on Nextcloud 35, where app:check-code no
                                 longer exists.
    check-code-stable21-format.log
                                 NOT captured: app:check-code last reported
                                 findings in Nextcloud 21, so this is written
                                 from that release's CheckCode.php format
                                 strings ("Analysing <file>", " <n> errors").

--positive-control applies a battery of mutations to the extracted programs,
each one re-introducing a known defect, and requires the case named for it to
go red. A suite whose clean pass survives a mutation is not reading the
programs' output.

The Playwright step carries a copy of hydra-gates' check_e2e_skips.py report
parser. The case `playwright-agrees-with-gate` runs the gate's own collect()
on the same report and requires the two to agree.

Usage:  test-quality-test-counts.py [--positive-control] [workflow.yml]
Needs:  python3 with PyYAML; bash and jq for the shell producers.
Exit:   0 all assertions hold, 1 at least one failed.
"""

from __future__ import annotations

import argparse
import base64
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "scripts" / "fixtures" / "test-counts"
GATE = ROOT / "hydra-gates" / "scripts" / "lib" / "check_e2e_skips.py"
HEREDOC_OPEN = "<<'PYEOF'"
HEREDOC_CLOSE = "PYEOF"
STEPS = {
    "phpunit": "test-counts-phpunit",
    "newman": "test-counts-newman",
    "playwright": "test-counts-playwright",
    "compute": "test-counts",
    # The report job's cells for Security, License, app:check-code, REUSE,
    # lockfile sync and the axe gate, from each job's small JSON file.
    "rows": "row-details",
    # The nextcloud-matrix job's resolver for database-install-matrix. Its
    # output is the phpunit job's `include:` list and the EXTRA_LEGS the
    # phpunit program subtracts, so it decides every leg's `total`.
    "legs": "database-legs",
    # The producers behind the row cells: they read the tool's own output
    # and write the JSON file "Compute row details" reads. `job/id` where
    # the step id is not unique in the workflow.
    "check_code": "app-check-code/check",
    "reuse_counts": "reuse-counts",
}
# The producers written in shell: (step, the functions it defines, in order).
SHELL_STEPS = {
    "security": ("audit", ["count_of", "composer_counts", "npm_counts"]),
    "lockfile": ("lockfile-sync/check", ["desync_lines"]),
}
BLOB = re.compile(r"(data:application/zip;base64,)([A-Za-z0-9+/=]+)")

# (program, anchor, replacement, case that must go red, what it re-introduces)
MUTATIONS = [
    ("newman", "skipped += skipped_here", 'skipped += int(assertions.get("pending") or 0)',
     "newman-real", "read Newman's in-flight `pending` counter as the skip count"),
    ("compute", "if rows < expected:", "if False:",
     "cell-missing-leg", "no comparison against the recorded matrix size"),
    ("compute", "if n not in numbers:", "if False:",
     "cell-sharded-missing-shard", "a shard that left no file missing from the lines"),
    ("compute", "for g in set(groups) - set(seen)]", "for g in ()]",
     "cell-sharded-missing-leg", "a leg whose every shard left no file not named"),
    ("phpunit", 'shard["groups"] = ', "_ = ",
     "phpunit-sharded-groups", "a shard recorded without the matrix's legs"),
    ("compute", "crashed.append(dict(", "missing.append(str(",
     "cell-sharded-all-crashed", "a crashed shard left out of the lines"),
    ("compute", "lines = shard_lines(legs, crashed, 1, mark=mark, tail=tail)", "lines = []",
     "playwright-sharded-failing", "Playwright's failing shards not named"),
    ("compute", 'lines = [line[len(mark) + 1:] if line.startswith(mark + " ") else line for line in lines]', "pass",
     "cell-end-to-end", "the row's own ❌ repeated on every line below it"),
    ("compute", "head, lines = lines[0], lines[1:]", "pass",
     "cell-sharded-all-crashed", "a cell without counts that starts with an empty line"),
    ("compute", 'failed = [r for r in rows if r.get("shard") and (r["failed"] or r.get("job_failed"))]', "failed = []",
     "cell-sharded-failing-shard", "a failing shard not named in the cell"),
    ("compute", '(r["failed"] or r.get("job_failed"))', 'r["failed"]',
     "cell-sharded-job-failed", "a shard that failed with every test passed not named in the cell"),
    ("phpunit", 'counts["job_failed"] = True', "pass",
     "phpunit-sharded-job-failed", "a shard's failed job not recorded"),
    ("compute", 'elif e.get("failures") is not None and e.get("errored") is not None:', "elif False:",
     "list-one-leg", "a shard's failures and errors read as one number"),
    ("compute", "if not crashed and not groups:", "if True:",
     "cell-sharded-all-crashed", "a cell left blank when every shard crashed"),
    ("compute", "raw, legs = legs, by_leg(legs)", "raw = legs",
     "cell-sharded-green", "a sharded leg's shards read as separate legs"),
    ("phpunit", 'if os.environ.get("SHARDS"):', "if False:",
     "phpunit-sharded", "a shard's count recorded without its shard"),
    ("compute", 'if result == "failure" and not lines:', 'if result == "failure":',
     "cell-missing-leg", "a leg with no file read as every test passing"),
    ("playwright", 'tally["skipped" if deliberate(test) else "not_run"] += 1', 'tally["skipped"] += 1',
     "playwright-real", "every `skipped` outcome counted as a deliberate skip"),
    ("playwright", 'if result.get("status") == "interrupted":', "if False:",
     "playwright-interrupted", "an interrupted result read as a deliberate skip"),
    ("playwright", "except (binascii.Error, zipfile.BadZipFile):", "except ImportError:",
     "playwright-truncated", "a truncated blob crashes the step"),
    ("playwright", 'elif outcome == "skipped":', 'elif outcome in ("skipped", "unexpected"):',
     "playwright-agrees-with-gate", "the copied parser drifts from check_e2e_skips.py on what executed"),
    ("compute", "if missing:", "if False:",
     "cell-null-leg", "a leg recorded without counts is dropped from the cell"),
    ("playwright", 'os.environ.get("SUITE_OUTCOME") == "failure" and ', "",
     "playwright-nonblocking-green", "a passing suite recorded as failed whenever e2e-blocking is false"),
    ("playwright", ' and os.environ.get("E2E_BLOCKING") == "false"', "",
     "playwright-blocking-failure", "a blocking failure also recorded as a non-blocking one"),
    ("playwright", '    if nonblocking:\n        counts["suite_failed"] = True\n    with open(', "    with open(",
     "playwright-nonblocking-no-report", "a failed suite without a report not recorded"),
    ("compute", 'if suite == "playwright" and suite_failed():', "if False:",
     "cell-playwright-nonblocking", "a failed non-blocking suite shown as a green one"),
    ("compute", '.get("suite_failed") is True:', '.get("suite_failed") is not False:',
     "cell-playwright-green", "a shard without a suite_failed mark read as failed"),
    ("compute", 'if os.environ.get("PLAYWRIGHT_RESULT") == "success":', "if True:",
     "cell-playwright-nonblocking-red-job", "a red job's row says its failed suite does not block"),
    ("compute", 'if isinstance(g.get("findings"), int) else ": see its log"', 'if False else ": see its log"',
     "hydra-failing", "a failed gate's finding count not named"),
    ("compute", 'finish(result, f"{len(passed)}/{total}", lines)', 'finish(result, f"{len(passed) + len(warned)}/{total}", lines)',
     "hydra-advisory", "a non-blocking gate counted as passed"),
    ("compute", '("⏭️", "did not run", not_run, name)', '("⏭️", "did not run", [], name)',
     "hydra-coverage", "the gates that did not run not named"),
    ("compute", 'if result == "failure" and not failed and not not_run:', "if False:",
     "hydra-other-reason", "a red gates job with every gate green shown as a plain count"),
    ("compute", 'lines.append(f"• … and {len(items) - 8} more gates")', "pass",
     "hydra-many", "gates past the eighth dropped without a count"),
    ("rows", 'if not audit.get("audited"):', "if False:",
     "rows-security-not-audited", "an audit that never ran shown as a pass"),
    ("rows", 'if audit.get("reason") == "disabled":', "if False:",
     "rows-security-disabled", "a disabled toolchain shown as not audited"),
    ("rows", "if not blocking:", "if False:",
     "rows-reuse-nonblocking", "a non-blocking REUSE finding shown as ❌"),
    ("rows", 'if counts.get("other"):', "if False:",
     "rows-reuse-other", "lint findings outside the counted kinds hidden behind a full count"),
    ("rows", 'word = "critical advisory" if eco == "npm" else "advisory"', 'word = "advisory"',
     "rows-security-npm-critical", "npm's critical-only count read as every advisory"),
    ("rows", 'if os.environ.get("LOCKFILE_BLOCKING") == "true":', "if True:",
     "rows-lockfile-nonblocking", "a non-blocking lockfile desync shown as ❌"),
    ("rows", 'if outcome == "success":\n        return "<br>".join(["✅ not blocking (`check-code',
     'if False:\n        return "<br>".join(["✅ not blocking (`check-code',
     "rows-check-code-nonblocking", "non-blocking check-code findings shown as ❌"),
    ("rows", 'return f"✅ none serious or critical{rest}" if minor else "✅"', 'return "✅"',
     "rows-axe-minor", "minor axe violations dropped from a green cell"),
    ("rows", 'if not isinstance(audit, dict) or outcome not in ("success", "failure"):', "if not isinstance(audit, dict):",
     "rows-security-cancelled", "a superseded Security job shown as a failed audit"),
    ("rows", 'if not isinstance(found, dict) or outcome not in ("success", "failure"):\n        return ""\n'
             '    if found.get("verdict") == "compliant":',
     'if not isinstance(found, dict):\n        return ""\n    if found.get("verdict") == "compliant":',
     "rows-check-code-cancelled", "a cancelled check-code job shown as compliant"),
    ("rows", 'if not isinstance(found, dict) or outcome not in ("success", "failure"):\n        return ""\n'
             '    if not found.get("report"):',
     'if not isinstance(found, dict):\n        return ""\n    if not found.get("report"):',
     "rows-axe-cancelled", "a cancelled axe job shown with its counts"),
    ("rows", 'return re.sub(r"([\\\\`*_\\[\\]|])", r"\\\\\\1", html.escape(str(text), quote=False))', "return str(text)",
     "rows-check-code-escaped", "a `|` from a file name splitting the table cell"),
    ("rows", "why.get(found.get('reason'), 'see the log')", 'why["absent"]',
     "rows-axe-rejected", "a rejected axe report blamed on the Playwright run"),
    ("rows", "if not total:", "if False:",
     "rows-license-empty", "a licence report that read nothing shown as all allowed"),
    ("check_code", r'found = re.match(r"\s*(\d+) errors?\s*$", line)', r'found = re.match(r"(\d+) errors?$", line)',
     "producer-check-code-findings", "occ's indented error count not read"),
    ("reuse_counts", 'int(summary["files_total"]) - len(incomplete)', 'int(summary["files_with_licensing_info"])',
     "producer-reuse", "files with a licence but no copyright counted as complete"),
    ("security", "'Found [0-9]+ security vulnerability advisor'", "'Found [0-9]+ .*security vulnerability advisor'",
     "producer-composer-ignored", "an advisory the app ignores counted as a finding"),
    ("security", """total="$(count_of '^[0-9]+ .*vulnerabilit' "$summary")\"""",
     """total="$(count_of '^[0-9]+ vulnerabilit' "$summary")\"""",
     "producer-npm-critical", "npm's \"2 critical severity vulnerabilities\" summary read as no total"),
    ("lockfile", "| sed -E 's/^npm (error|ERR!) //' ", "",
     "producer-lockfile", "npm's `npm error` prefix kept in the cell's lines"),
    ("phpunit", 'total -= len(json.loads(os.environ.get("EXTRA_LEGS") or "[]"))', "pass",
     "phpunit-extra-database-legs", "install-only database legs counted as legs that owe a count"),
    ("legs", 'os.environ.get("INSTALL_MATRIX", "")', 'os.environ.get("TEST_MATRIX", "")',
     "legs-test-matrix-only", "database-test-matrix entries turned into install-only legs"),
    ("legs", "if both:", "if False:",
     "legs-overlap", "an install-only leg accepted on a database that already runs the full suite"),
    ("legs", 'else [os.environ.get("DATABASE", "").strip()]', "else []",
     "legs-overlap-single-database", "the single `database` input left out of the full-suite databases"),
    ("legs", "if bad:", "if False:",
     "legs-unsupported", "an install-only leg accepted on a database outside the allow-list"),
    ("legs", "if dupes:", "if False:",
     "legs-duplicate", "the same install-only database accepted twice"),
    ("legs", "if dbs is not None and not isinstance(dbs, list):", "if False:",
     "legs-install-string", "a non-array database-install-matrix read as a list"),
    ("legs", "if not isinstance(tests, list):", "if False:",
     "legs-test-matrix-not-array", "a non-array database-test-matrix read as a list"),
    ("legs", "if not single:", "if False:",
     "legs-no-single-server", "install-only legs emitted with no Nextcloud branch to run on"),
    ("legs", "except json.JSONDecodeError as exc:", "except ImportError as exc:",
     "legs-install-invalid-json", "an invalid database-install-matrix crashes the step before extra-legs is written"),
    ("legs", "if dbs is not None and not isinstance(dbs, list):", "if isinstance(dbs, str):",
     "legs-install-object", "a JSON object database-install-matrix read as an empty list"),
    ("legs", "except json.JSONDecodeError:", "except ImportError:",
     "legs-test-matrix-invalid-json", "an invalid database-test-matrix crashes the step before extra-legs is written"),
]


def step_run(workflow: Path, step_id: str) -> str:
    """Return the `run:` of the step with this id, or `job/id` to look in one job only."""
    data = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    job_key, _, step_id = step_id.rpartition("/")
    jobs = data.get("jobs") or {}
    if job_key:
        jobs = {job_key: jobs.get(job_key) or {}}
    matches = [
        step
        # A YAML-aliased steps list (phpunit-canary) is the same object; count it once.
        for job in {id(j.get("steps")): j for j in jobs.values()}.values()
        for step in (job.get("steps") or [])
        if step.get("id") == step_id
    ]
    if len(matches) != 1:
        raise SystemExit(f"FATAL: expected exactly one step with id {step_id!r} in {workflow}, found {len(matches)}.")
    return matches[0].get("run") or ""


def shell_functions(workflow: Path, step_id: str, names: list[str]) -> str:
    """Return these shell functions, as defined in the step's `run:`, one after another."""
    run = step_run(workflow, step_id)
    found = []
    for name in names:
        match = re.findall(rf"^{re.escape(name)}\(\) \{{\n.*?^\}}\n", run, re.M | re.S)
        if len(match) != 1:
            raise SystemExit(f"FATAL: step {step_id!r} defines {name}() {len(match)} times, not once.")
        found.append(match[0])
    return "".join(found)


def extract(workflow: Path, step_id: str) -> str:
    """Return the Python inside the `<<'PYEOF'` heredoc of the step with this id."""
    run = step_run(workflow, step_id)
    if HEREDOC_OPEN not in run:
        raise SystemExit(f"FATAL: step {step_id!r} no longer opens a {HEREDOC_OPEN} heredoc.")
    lines = run.split(HEREDOC_OPEN, 1)[1].split("\n", 1)[1].split("\n")
    if HEREDOC_CLOSE not in lines:
        raise SystemExit(f"FATAL: step {step_id!r} has no {HEREDOC_CLOSE} terminator in column 0.")
    body = "\n".join(lines[: lines.index(HEREDOC_CLOSE)]).strip()
    if not body:
        raise SystemExit(f"FATAL: step {step_id!r} has an empty program.")
    return body + "\n"


class Runner:
    def __init__(self, programs: dict[str, str], tmp: Path) -> None:
        self.programs = programs
        self.tmp = tmp
        self.n = 0

    def case_dir(self, name: str) -> Path:
        self.n += 1
        d = self.tmp / f"{self.n:02d}-{name}"
        (d / "test-counts").mkdir(parents=True)
        return d

    def run(self, program: str, cwd: Path, args: list[str] | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        script = cwd / f"{program}.py"
        script.write_text(self.programs[program], encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(script), *(args or [])],
            cwd=cwd, env={"PATH": "/usr/bin:/bin", **(env or {})}, capture_output=True, text=True,
        )

    def shell(self, program: str, call: str, fixture: Path) -> subprocess.CompletedProcess:
        """Call one of a shell program's functions on a fixture's text, stricter than the job runs it."""
        d = self.case_dir(f"{program}-{fixture.stem}")
        script = d / f"{program}.sh"
        script.write_text(self.programs[program] + f'{call} "$(cat "$1")"\n', encoding="utf-8")
        # The caller's PATH, for jq.
        return subprocess.run(["bash", "-euo", "pipefail", str(script), str(fixture)],
                              cwd=d, capture_output=True, text=True)


def read_counts(d: Path) -> dict:
    files = sorted((d / "test-counts").glob("*.json"))
    if len(files) != 1:
        return {"_error": f"expected one count file, found {[f.name for f in files]}"}
    return json.loads(files[0].read_text(encoding="utf-8"))


def compute(r: Runner, name: str, files: dict[str, dict], results: dict[str, str]) -> tuple[int, dict[str, str], str]:
    d = r.case_dir(name)
    for fname, payload in files.items():
        (d / "test-counts" / fname).write_text(json.dumps(payload), encoding="utf-8")
    env = {"GITHUB_ENV": str(d / "github-env")}
    env.update({f"{k.upper()}_RESULT": v for k, v in results.items()})
    proc = r.run("compute", d, env=env)
    cells: dict[str, str] = {}
    if (d / "github-env").is_file():
        for line in (d / "github-env").read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            cells[key] = value
    return proc.returncode, cells, proc.stdout + proc.stderr


def row_cells(r: Runner, name: str, files: dict[str, object], env: dict[str, str] | None = None) -> tuple[int, dict[str, str], str]:
    """Run "Compute row details" over result files laid out as the report job downloads them."""
    d = r.case_dir(name)
    for rel, payload in files.items():
        path = d / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload if isinstance(payload, str) else json.dumps(payload), encoding="utf-8")
    proc = r.run("rows", d, env={"GITHUB_ENV": str(d / "github-env"), **(env or {})})
    cells: dict[str, str] = {}
    if (d / "github-env").is_file():
        for line in (d / "github-env").read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            cells[key] = value
    return proc.returncode, cells, proc.stdout + proc.stderr


def report_html(mutate=None, blob_text: str | None = None) -> str:
    """The fixture report, optionally with its zip's per-file JSON rewritten."""
    html = (FIXTURES / "playwright-report" / "index.html").read_text(encoding="utf-8")
    if blob_text is not None:
        return BLOB.sub(lambda m: m.group(1) + blob_text, html)
    if mutate is None:
        return html
    src = zipfile.ZipFile(io.BytesIO(base64.b64decode(BLOB.search(html).group(2))))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for name in src.namelist():
            data = src.read(name)
            if name.endswith(".json") and name != "report.json":
                payload = json.loads(data)
                for test in payload.get("tests") or []:
                    mutate(test)
                data = json.dumps(payload).encode()
            out.writestr(name, data)
    return BLOB.sub(lambda m: m.group(1) + base64.b64encode(buf.getvalue()).decode(), html)


def playwright(r: Runner, name: str, html: str | None, shard: str = "1", total: str = "1",
               env: dict[str, str] | None = None) -> tuple[int, dict, str]:
    d = r.case_dir(name)
    app = d / "app"
    if html is not None:
        (app / "playwright-report").mkdir(parents=True)
        (app / "playwright-report" / "index.html").write_text(html, encoding="utf-8")
    else:
        app.mkdir()
    proc = r.run("playwright", d, env={"SHARD": shard, "TOTAL": total, "APP_DIR": str(app), **(env or {})})
    return proc.returncode, read_counts(d) if proc.returncode == 0 else {}, proc.stdout + proc.stderr


def assertions(programs: dict[str, str], tmp: Path) -> dict[str, str]:
    """Return {case: failure} for every case that does not hold."""
    r = Runner(programs, tmp)
    failures: dict[str, str] = {}

    def check(case: str, ok: bool, detail: str) -> None:
        if not ok:
            failures[case] = detail

    # ── PHPUnit ────────────────────────────────────────────────────────────
    d = r.case_dir("phpunit-real")
    out = d / "test-counts" / "phpunit-leg.json"
    proc = r.run("phpunit", d, [str(FIXTURES / "phpunit-10.5-junit.xml")], {"LEG": "PHP 8.3", "TOTAL": "4", "OUT": str(out)})
    got = read_counts(d) if proc.returncode == 0 else {}
    want = {"leg": "PHP 8.3", "run": 3, "passed": 2, "failed": 1, "skipped": 1, "total": 4}
    check("phpunit-real", got == want, f"want {want}, got exit {proc.returncode} {got}\n{proc.stderr}")
    phpunit_real = got

    d = r.case_dir("phpunit-no-junit")
    out = d / "test-counts" / "phpunit-leg.json"
    proc = r.run("phpunit", d, [str(d / "absent.xml")], {"LEG": "PHP 8.4", "TOTAL": "2", "OUT": str(out)})
    got = read_counts(d) if proc.returncode == 0 else {}
    check("phpunit-no-junit", got == {"leg": "PHP 8.4", "run": None, "total": 2},
          f"want run null with total 2, got exit {proc.returncode} {got}\n{proc.stderr}")

    # Install-only extra database legs record nothing, so a counted leg must
    # not expect them: 6 legs in the job, 2 of them extra, 4 to count.
    extra = json.dumps([{"php-version": "8.3", "nextcloud-ref": "stable34", "database": db, "extra-database": True}
                        for db in ("mysql", "mariadb")])
    d = r.case_dir("phpunit-extra-database-legs")
    out = d / "test-counts" / "phpunit-leg.json"
    proc = r.run("phpunit", d, [str(FIXTURES / "phpunit-10.5-junit.xml")],
                 {"LEG": "PHP 8.3", "TOTAL": "6", "EXTRA_LEGS": extra, "OUT": str(out)})
    got = read_counts(d) if proc.returncode == 0 else {}
    check("phpunit-extra-database-legs", got.get("total") == 4,
          f"want total 4 (6 legs minus 2 install-only), got exit {proc.returncode} {got}\n{proc.stderr}")

    # ── database-install-matrix legs, and the `total` they leave ───────────
    def legs(case: str, env: dict[str, str]) -> tuple[int, object, str]:
        d = r.case_dir(case)
        out = d / "github-output"
        proc = r.run("legs", d, env={"GITHUB_OUTPUT": str(out), "PHP_VERSION": "8.3", "SINGLE": "stable34",
                                     "DATABASE": "pgsql", **env})
        value = None
        if out.is_file():
            for line in out.read_text(encoding="utf-8").splitlines():
                if line.startswith("extra-legs="):
                    value = json.loads(line.partition("=")[2])
        return proc.returncode, value, proc.stdout + proc.stderr

    def total_after(case: str, extra: object, job_total: int) -> object:
        d = r.case_dir(case + "-total")
        out = d / "test-counts" / "phpunit-leg.json"
        proc = r.run("phpunit", d, [str(FIXTURES / "phpunit-10.5-junit.xml")],
                     {"LEG": "PHP 8.3", "TOTAL": str(job_total), "EXTRA_LEGS": json.dumps(extra), "OUT": str(out)})
        return read_counts(d).get("total") if proc.returncode == 0 else f"exit {proc.returncode}"

    # A caller that sets nothing: no legs, and every leg owes a count, as on
    # main (2 PHP x 3 Nextcloud on pgsql).
    code, got, log = legs("legs-nothing-set", {})
    total = total_after("legs-nothing-set", got, 6)
    check("legs-nothing-set", code == 0 and got == [] and total == 6,
          f"want exit 0, [] and total 6, got exit {code}, {got}, total {total}\n{log}")

    # A caller that sets only database-test-matrix, as openregister, launchpad
    # and keepiq do: every listed database runs the full suite, so there are
    # no install legs and `total` is the whole matrix (2 x 3 x 3 = 18).
    code, got, log = legs("legs-test-matrix-only", {"TEST_MATRIX": '["pgsql", "mysql", "sqlite"]'})
    total = total_after("legs-test-matrix-only", got, 18)
    check("legs-test-matrix-only", code == 0 and got == [] and total == 18,
          f"want exit 0, [] and total 18, got exit {code}, {got}, total {total}\n{log}")

    # One install-only leg on the primary PHP and newest Nextcloud; the 6
    # pgsql legs owe a count, the mariadb leg does not (7 - 1).
    code, got, log = legs("legs-install-one", {"INSTALL_MATRIX": '["mariadb"]'})
    want = [{"php-version": "8.3", "nextcloud-ref": "stable34", "database": "mariadb", "extra-database": True}]
    total = total_after("legs-install-one", got, 7)
    check("legs-install-one", code == 0 and got == want and total == 6,
          f"want exit 0, {want} and total 6, got exit {code}, {got}, total {total}\n{log}")

    # A database in both lists would merge into its full-suite leg through
    # `include:`. Refused, and no legs are written.
    code, got, log = legs("legs-overlap", {"INSTALL_MATRIX": '["mysql"]', "TEST_MATRIX": '["pgsql", "mysql"]'})
    check("legs-overlap", code == 1 and got == []
          and "already run the full test suite through database-test-matrix" in log,
          f"want exit 1, [] and the overlap error naming database-test-matrix, got exit {code}, {got}\n{log}")

    # Every other refusal: exit 1, still `extra-legs=[]` (written before the
    # exit, so the phpunit matrix expands without install legs), and the
    # error that names the problem. DATABASE is pgsql unless a case says so.
    refusals = [
        # No database-test-matrix, so the single `database` input runs the
        # full suite; an install-only leg on it is the same overlap.
        ("legs-overlap-single-database", {"INSTALL_MATRIX": '["pgsql"]'},
         "already run the full test suite through the `database` input"),
        ("legs-unsupported", {"INSTALL_MATRIX": '["oci"]'}, "unsupported entries ['oci']"),
        ("legs-duplicate", {"INSTALL_MATRIX": '["mariadb", "mariadb"]'}, "lists ['mariadb'] more than once"),
        ("legs-install-invalid-json", {"INSTALL_MATRIX": '["mariadb"'}, "database-install-matrix is not valid JSON"),
        ("legs-install-string", {"INSTALL_MATRIX": '"mariadb"'}, "database-install-matrix is not a JSON array"),
        ("legs-install-object", {"INSTALL_MATRIX": '{}'}, "database-install-matrix is not a JSON array"),
        ("legs-test-matrix-not-array", {"INSTALL_MATRIX": '["mariadb"]', "TEST_MATRIX": '"pgsql"'},
         "database-test-matrix is not a JSON array"),
        ("legs-test-matrix-invalid-json", {"INSTALL_MATRIX": '["mariadb"]', "TEST_MATRIX": '["pgsql"'},
         "database-test-matrix is not a JSON array"),
        ("legs-no-single-server", {"INSTALL_MATRIX": '["mariadb"]', "SINGLE": ""}, "no newest Nextcloud branch was resolved"),
    ]
    for case, env, error in refusals:
        code, got, log = legs(case, env)
        check(case, code == 1 and got == [] and error in log,
              f"want exit 1, [] and {error!r}, got exit {code}, {got}\n{log}")

    # ── Newman ─────────────────────────────────────────────────────────────
    def newman(case: str, exports: int, ran: str) -> tuple[int, dict, str]:
        d = r.case_dir(case)
        (d / "json").mkdir()
        for i in range(1, exports + 1):
            shutil.copy(FIXTURES / "newman-6.2.2-export.json", d / "json" / f"{i}.json")
        (d / "ran").write_text(ran, encoding="utf-8")
        proc = r.run("newman", d, [str(d / "json"), str(d / "ran")])
        return proc.returncode, read_counts(d) if proc.returncode == 0 else {}, proc.stdout + proc.stderr

    code, got, log = newman("newman-real", 1, "1\n")
    want = {"leg": "newman", "run": 2, "passed": 1, "failed": 1, "skipped": 1, "errors": 0, "reported": 1, "expected": 1}
    check("newman-real", got == want, f"want {want}, got exit {code} {got}\n{log}")
    newman_real = got

    code, got, log = newman("newman-missing-export", 1, "2\n")
    check("newman-missing-export", got.get("reported") == 1 and got.get("expected") == 2,
          f"want reported 1 of expected 2, got exit {code} {got}\n{log}")

    code, got, log = newman("newman-none", 0, "1\n")
    check("newman-none", got == {"leg": "newman", "run": None}, f"want run null, got exit {code} {got}\n{log}")

    # ── Playwright ─────────────────────────────────────────────────────────
    code, got, log = playwright(r, "playwright-real", report_html())
    want = {"leg": "shard 1", "run": 2, "passed": 1, "failed": 1, "skipped": 2, "not_run": 2, "total": 1}
    check("playwright-real", got == want, f"want {want}, got exit {code} {got}\n{log}")
    playwright_real = got

    # Playwright 1.63 reports the globalTimeout victim as a `skipped` result;
    # older runs and a Ctrl-C write `interrupted`. Give the annotated skip an
    # `interrupted` result so only the status check can tell it apart.
    def interrupt_the_skip(test: dict) -> None:
        if test.get("title") == "skipped with a reason":
            for result in test.get("results") or []:
                result["status"] = "interrupted"
    code, got, log = playwright(r, "playwright-interrupted", report_html(mutate=interrupt_the_skip))
    check("playwright-interrupted", got.get("skipped") == 1 and got.get("not_run") == 3,
          f"want skipped 1, not_run 3, got exit {code} {got}\n{log}")

    blob = BLOB.search(report_html()).group(2)
    cut = blob[: len(blob) // 2]
    while len(cut) % 4 == 0:
        cut = cut[:-1]
    for case, text in (("playwright-truncated", cut), ("playwright-not-a-zip", base64.b64encode(b"not a zip").decode())):
        code, got, log = playwright(r, case, report_html(blob_text=text), shard="2", total="2")
        check(case, code == 0 and got == {"leg": "shard 2", "run": None, "total": 2},
              f"want exit 0 and run null, got exit {code} {got}\n{log}")

    # The shard step carries a copy of check_e2e_skips.py's report parser.
    # Run the gate's own collect() on the same report: the two must agree on
    # what executed and on what did not (the copy splits the gate's skipped
    # into deliberate skips and tests that did not run).
    if not GATE.is_file():
        failures["playwright-agrees-with-gate"] = f"{GATE} is missing, so the copy cannot be compared."
    else:
        spec = importlib.util.spec_from_file_location("check_e2e_skips", GATE)
        gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gate)
        files = gate.collect(gate._load_report(FIXTURES / "playwright-report"))
        executed = sum(f["executed"] for f in files.values())
        skipped = sum(f["skipped"] for f in files.values())
        ours = (playwright_real.get("run"), (playwright_real.get("skipped") or 0) + (playwright_real.get("not_run") or 0))
        check("playwright-agrees-with-gate", files and ours == (executed, skipped),
              f"gate executed {executed}, skipped {skipped}; shard step run, skipped + not_run = {ours}")

    code, got, log = playwright(r, "playwright-no-report", None)
    check("playwright-no-report", code == 0 and got.get("run", "x") is None, f"want run null, got exit {code} {got}\n{log}")

    # `e2e-blocking: false` makes only the test step non-fatal, so the job is
    # green and the count file is the one place the failed suite is recorded:
    # with a report and without one, and only when the step was non-blocking.
    nonblocking = {"SUITE_OUTCOME": "failure", "E2E_BLOCKING": "false"}
    code, got, log = playwright(r, "playwright-nonblocking-no-report", None, env=nonblocking)
    want = {"leg": "shard 1", "run": None, "total": 1, "suite_failed": True}
    check("playwright-nonblocking-no-report", code == 0 and got == want, f"want {want}, got exit {code} {got}\n{log}")

    code, got, log = playwright(r, "playwright-nonblocking-report", report_html(), env=nonblocking)
    want = {**playwright_real, "suite_failed": True}
    check("playwright-nonblocking-report", code == 0 and got == want, f"want {want}, got exit {code} {got}\n{log}")
    playwright_nonblocking = got

    code, got, log = playwright(r, "playwright-nonblocking-green", report_html(),
                                env={"SUITE_OUTCOME": "success", "E2E_BLOCKING": "false"})
    check("playwright-nonblocking-green", code == 0 and got == playwright_real,
          f"want {playwright_real} (a passing suite is not marked), got exit {code} {got}\n{log}")

    code, got, log = playwright(r, "playwright-blocking-failure", report_html(),
                                env={"SUITE_OUTCOME": "failure", "E2E_BLOCKING": "true"})
    check("playwright-blocking-failure", code == 0 and got == playwright_real,
          f"want {playwright_real} (a blocking failure is the job's own red), got exit {code} {got}\n{log}")

    # ── Compute test counts: cell() ────────────────────────────────────────
    leg = lambda name, run, passed, failed=0, skipped=0, total=2, **kw: {  # noqa: E731
        "leg": name, "run": run, "passed": passed, "failed": failed, "skipped": skipped, "total": total, **kw}

    code, cells, log = compute(r, "cell-end-to-end",
                               {"phpunit-a.json": phpunit_real, "newman.json": newman_real,
                                "playwright-shard-1.json": playwright_real},
                               {"phpunit": "failure", "newman": "failure", "playwright": "failure"})
    # Line 1 is passed of everything meant to run, skipped and did-not-run
    # included; the row's own ❌ is never repeated on a line below it.
    want = {"PHPUNIT_COUNTS": "2/4 · 1 skipped<br>1 failed test<br>no test report from 3 of 4 legs",
            "NEWMAN_COUNTS": "1/3 · 1 skipped<br>1 failed assertion",
            "PLAYWRIGHT_COUNTS": "1/6 · 2 skipped<br>1 failed test<br>⏭️ 2 did not run",
            "HYDRA_COUNTS": ""}
    check("cell-end-to-end", code == 0 and cells == want, f"want {want}, got exit {code} {cells}\n{log}")

    # A green Playwright job whose suite failed under `e2e-blocking: false`
    # keeps the job's ✅ and puts the failures on a ⚠️ line, with or without
    # counts, and sets the flag the census reads. A green suite sets nothing.
    code, cells, log = compute(r, "cell-playwright-nonblocking",
                               {"playwright-shard-1.json": playwright_nonblocking}, {"playwright": "success"})
    want = "1/6 · 2 skipped<br>⚠️ 1 failed test, not blocking<br>⏭️ 2 did not run"
    check("cell-playwright-nonblocking",
          cells.get("PLAYWRIGHT_NONBLOCKING") == "true" and cells.get("PLAYWRIGHT_COUNTS") == want,
          f"want the flag and {want!r}, got exit {code} {cells}\n{log}")

    code, cells, log = compute(r, "cell-playwright-nonblocking-no-counts",
                               {"playwright-shard-1.json": {"leg": "shard 1", "run": None, "total": 1, "suite_failed": True}},
                               {"playwright": "success"})
    want = "not blocking (`e2e-blocking: false`)<br>⚠️ suite failed — no test report"
    check("cell-playwright-nonblocking-no-counts",
          cells.get("PLAYWRIGHT_NONBLOCKING") == "true" and cells.get("PLAYWRIGHT_COUNTS") == want,
          f"want the flag and {want!r}, got exit {code} {cells}\n{log}")

    # A job red for another reason (the coverage threshold, skip discipline)
    # blocks: the failures read as failures, nothing says "not blocking".
    code, cells, log = compute(r, "cell-playwright-nonblocking-red-job",
                               {"playwright-shard-1.json": playwright_nonblocking}, {"playwright": "failure"})
    want = "1/6 · 2 skipped<br>1 failed test<br>⏭️ 2 did not run"
    check("cell-playwright-nonblocking-red-job",
          "PLAYWRIGHT_NONBLOCKING" not in cells and cells.get("PLAYWRIGHT_COUNTS") == want,
          f"want {want!r} and no flag, got exit {code} {cells}\n{log}")

    code, cells, log = compute(r, "cell-playwright-green",
                               {"playwright-shard-1.json": leg("shard 1", 10, 10, total=1)}, {"playwright": "success"})
    check("cell-playwright-green", "PLAYWRIGHT_NONBLOCKING" not in cells and cells.get("PLAYWRIGHT_COUNTS") == "10/10",
          f"want '10/10' and no flag, got exit {code} {cells}\n{log}")

    code, cells, log = compute(r, "cell-missing-leg", {"phpunit-a.json": leg("PHP 8.3", 412, 412)}, {"phpunit": "failure"})
    cell = cells.get("PHPUNIT_COUNTS", "")
    check("cell-missing-leg", "1 of 2 legs" in cell and "no test failed" not in cell,
          f"want '1 of 2 legs' and no 'no test failed' note, got {cell!r}\n{log}")

    # Neither leg records the matrix size, so only the leg recorded without
    # counts can tell the cell that a leg is missing.
    code, cells, log = compute(r, "cell-null-leg",
                               {"phpunit-a.json": leg("PHP 8.3", 412, 412, total=0),
                                "phpunit-b.json": {"leg": "PHP 8.4", "run": None}},
                               {"phpunit": "failure"})
    cell = cells.get("PHPUNIT_COUNTS", "")
    check("cell-null-leg", cell == "412/412<br>no test report from 1 of 2 legs",
          f"want the leg without counts counted and no 'no test failed' line, got {cell!r}\n{log}")

    code, cells, log = compute(r, "cell-differing-legs",
                               {"phpunit-a.json": leg("PHP 8.3", 400, 400), "phpunit-b.json": leg("PHP 8.4", 412, 412)},
                               {"phpunit": "success"})
    check("cell-differing-legs", cells.get("PHPUNIT_COUNTS") == "412/412 · 2 legs",
          f"got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "cell-worst-leg",
                               {"phpunit-a.json": leg("PHP 8.3", 412, 412), "phpunit-b.json": leg("PHP 8.4", 412, 409, failed=3)},
                               {"phpunit": "failure"})
    check("cell-worst-leg",
          cells.get("PHPUNIT_COUNTS") == "409/412 · worst of 2 legs<br>1 leg failed (3 tests):<br>• PHP 8.4: 3 failed tests",
          f"got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "cell-failed-job-green-tests",
                               {"phpunit-a.json": leg("PHP 8.3", 412, 412, total=1)}, {"phpunit": "failure"})
    check("cell-failed-job-green-tests",
          cells.get("PHPUNIT_COUNTS") == "412/412<br>no test failed — another step failed, see the log",
          f"got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "cell-cancelled", {"phpunit-a.json": leg("PHP 8.3", 412, 412, total=1)}, {"phpunit": "cancelled"})
    check("cell-cancelled", code == 0 and cells.get("PHPUNIT_COUNTS", "x") == "", f"want an empty cell, got {cells}\n{log}")

    code, cells, log = compute(r, "cell-no-files", {}, {"phpunit": "failure", "newman": "success", "playwright": "failure",
                                                         "hydra": "failure"})
    check("cell-no-files", code == 0 and set(cells.values()) == {""} and len(cells) == 4, f"want four empty cells, got {cells}\n{log}")

    code, cells, log = compute(r, "cell-missing-shard",
                               {"playwright-shard-1.json": leg("shard 1", 10, 10, total=3)}, {"playwright": "success"})
    # Under a green row a problem line keeps its ❌: it differs from the row's icon.
    check("cell-missing-shard", cells.get("PLAYWRIGHT_COUNTS")
          == "10/10<br>❌ 2 of 3 shards failed:<br>• Shard 2: no test report<br>• Shard 3: no test report",
          f"got {cells.get('PLAYWRIGHT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "cell-not-run",
                               {"playwright-shard-1.json": leg("shard 1", 10, 10, total=1, not_run=4)}, {"playwright": "failure"})
    check("cell-not-run", cells.get("PLAYWRIGHT_COUNTS") == "10/14<br>⏭️ 4 did not run",
          f"got {cells.get('PLAYWRIGHT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "cell-newman-missing-export",
                               {"newman.json": {"leg": "newman", "run": 5, "passed": 5, "failed": 0, "skipped": 0,
                                                "errors": 0, "reported": 1, "expected": 2}},
                               {"newman": "failure"})
    check("cell-newman-missing-export", cells.get("NEWMAN_COUNTS") == "5/5<br>no test report from 1 of 2 collections",
          f"got {cells.get('NEWMAN_COUNTS')!r}\n{log}")

    # ── phpunit-shards: one row per shard, the leg is their sum ───────────
    d = r.case_dir("phpunit-sharded")
    out = d / "test-counts" / "phpunit-leg.json"
    proc = r.run("phpunit", d, [str(FIXTURES / "phpunit-10.5-junit.xml")],
                 {"LEG": "PHP 8.3, NC stable35, pgsql, shard 2 of 3", "GROUP": "PHP 8.3, NC stable35, pgsql",
                  "SHARD": "2", "SHARDS": "3", "TOTAL": "3", "OUT": str(out)})
    got = read_counts(d)
    check("phpunit-sharded", got.get("group") == "PHP 8.3, NC stable35, pgsql" and got.get("shard") == 2
          and got.get("shards") == 3 and got.get("run") == phpunit_real.get("run")
          and got.get("failures") == 1 and got.get("errored") == 0 and "job_failed" not in got,
          f"want the counts with group, shard 2 and shards 3, got exit {proc.returncode} {got}\n{proc.stderr}")

    for case, status, want in (("phpunit-sharded-job-failed", "failure", True),
                               ("phpunit-sharded-job-failed", "success", None)):
        d = r.case_dir(f"{case}-{status}")
        out = d / "test-counts" / "phpunit-leg.json"
        proc = r.run("phpunit", d, [str(FIXTURES / "phpunit-10.5-junit.xml")],
                     {"LEG": "PHP 8.3, NC stable35, pgsql, shard 1 of 3", "GROUP": "PHP 8.3, NC stable35, pgsql",
                      "SHARD": "1", "SHARDS": "3", "TOTAL": "3", "OUT": str(out), "JOB_STATUS": status})
        got = read_counts(d)
        check(case, got.get("job_failed") is want,
              f"job status {status}: want job_failed {want}, got exit {proc.returncode} {got}\n{proc.stderr}")

    d = r.case_dir("phpunit-sharded-no-junit")
    out = d / "test-counts" / "phpunit-leg.json"
    proc = r.run("phpunit", d, [str(d / "absent.xml")],
                 {"LEG": "PHP 8.3, NC stable35, pgsql, shard 3 of 3", "GROUP": "PHP 8.3, NC stable35, pgsql",
                  "SHARD": "3", "SHARDS": "3", "TOTAL": "3", "OUT": str(out)})
    got = read_counts(d)
    check("phpunit-sharded-no-junit", got.get("run", "x") is None and got.get("shard") == 3,
          f"want run null on shard 3, got exit {proc.returncode} {got}\n{proc.stderr}")

    # Every shard lists all legs of the matrix, built from its three vectors.
    d = r.case_dir("phpunit-sharded-groups")
    out = d / "test-counts" / "phpunit-leg.json"
    proc = r.run("phpunit", d, [str(d / "absent.xml")],
                 {"LEG": "PHP 8.3, NC stable35, pgsql, shard 1 of 2", "GROUP": "PHP 8.3, NC stable35, pgsql",
                  "SHARD": "1", "SHARDS": "2", "TOTAL": "8", "OUT": str(out),
                  "GROUP_PHP": '["8.3","8.4"]', "GROUP_NEXTCLOUD": '["stable34","stable35"]', "GROUP_DATABASE": '["pgsql"]'})
    got = read_counts(d)
    want = ["PHP 8.3, NC stable34, pgsql", "PHP 8.3, NC stable35, pgsql", "PHP 8.4, NC stable34, pgsql", "PHP 8.4, NC stable35, pgsql"]
    check("phpunit-sharded-groups", got.get("groups") == want,
          f"want every leg of the matrix {want}, got exit {proc.returncode} {got}\n{proc.stderr}")

    shard = lambda n, run, passed, failed=0, of=3, group="PHP 8.3, NC stable35, pgsql": leg(  # noqa: E731
        f"{group}, shard {n} of {of}", run, passed, failed, total=of, group=group, shard=n, shards=of)

    code, cells, log = compute(r, "cell-sharded-green",
                               {"phpunit-1.json": shard(1, 100, 100), "phpunit-2.json": shard(2, 150, 150),
                                "phpunit-3.json": shard(3, 162, 162)},
                               {"phpunit": "success"})
    check("cell-sharded-green", cells.get("PHPUNIT_COUNTS") == "412/412",
          f"want the three shards added up to one leg, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    # Failed with every test passed (risky tests, or the merge-base step after
    # the suite): named, and sent to its log.
    risky = dict(shard(1, 100, 100), failures=0, errored=0, job_failed=True)
    code, cells, log = compute(r, "cell-sharded-job-failed",
                               {"phpunit-1.json": risky, "phpunit-2.json": shard(2, 150, 150),
                                "phpunit-3.json": shard(3, 162, 162)},
                               {"phpunit": "failure"})
    want = "412/412<br>1 of 3 shards failed:<br>• Shard 1: no test failed, the shard failed for another reason — see its log"
    check("cell-sharded-job-failed", cells.get("PHPUNIT_COUNTS") == want,
          f"want {want!r}, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "cell-sharded-failing-shard",
                               {"phpunit-1.json": shard(1, 100, 100), "phpunit-2.json": shard(2, 150, 147, failed=3),
                                "phpunit-3.json": shard(3, 162, 162)},
                               {"phpunit": "failure"})
    check("cell-sharded-failing-shard", cells.get("PHPUNIT_COUNTS") == "409/412<br>1 of 3 shards failed (3 tests):<br>• Shard 2: 3 failed tests",
          f"got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    other = "PHP 8.4, NC stable35, pgsql"
    code, cells, log = compute(r, "cell-sharded-two-legs",
                               {"phpunit-a1.json": shard(1, 200, 200, of=2), "phpunit-a2.json": shard(2, 212, 212, of=2),
                                "phpunit-b1.json": shard(1, 200, 200, of=2, group=other),
                                "phpunit-b2.json": shard(2, 212, 211, failed=1, of=2, group=other)},
                               {"phpunit": "failure"})
    want = f"411/412 · worst of 2 legs<br>1 of 4 shards failed (1 test):<br>• {other}, shard 2: 1 failed test"
    check("cell-sharded-two-legs", cells.get("PHPUNIT_COUNTS") == want,
          f"want {want!r}, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "cell-sharded-several-shards",
                               {"phpunit-1.json": shard(1, 100, 99, failed=1), "phpunit-2.json": shard(2, 150, 150),
                                "phpunit-3.json": shard(3, 162, 160, failed=2)},
                               {"phpunit": "failure"})
    check("cell-sharded-several-shards", cells.get("PHPUNIT_COUNTS") == "409/412<br>2 of 3 shards failed (3 tests):<br>• Shard 1: 1 failed test<br>• Shard 3: 2 failed tests",
          f"got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    many = {}
    for v, version in enumerate(("stable31", "stable32", "stable33", "stable34", "stable35")):
        for n in (1, 2):
            many[f"phpunit-{v}-{n}.json"] = shard(n, 206, 205, failed=1, of=2, group=f"PHP 8.3, NC {version}, pgsql")
            many[f"phpunit-{v}-{n}.json"]["total"] = 10
    code, cells, log = compute(r, "cell-sharded-many-legs", many, {"phpunit": "failure"})
    cell = cells.get("PHPUNIT_COUNTS", "")
    check("cell-sharded-many-legs", cell.count("<br>• ") == 9 and "<br>10 of 10 shards failed (10 tests):<br>" in cell and cell.endswith("<br>• … and 2 more shards"),
          f"want eight shards named and the other two counted, got {cell!r}\n{log}")

    # One line per failed shard in the cell, failures and errors apart, the
    # leg named only when there is more than one.
    errored = shard(2, 150, 143, failed=7)
    errored.update(failures=0, errored=7)
    failing = shard(3, 162, 161, failed=1)
    failing.update(failures=1, errored=0)
    code, cells, log = compute(r, "list-one-leg", {"phpunit-1.json": shard(1, 100, 100), "phpunit-2.json": errored,
                                                   "phpunit-3.json": failing}, {"phpunit": "failure"})
    want = "404/412<br>2 of 3 shards failed (8 tests):<br>• Shard 2: 7 errors<br>• Shard 3: 1 failure"
    check("list-one-leg", cells.get("PHPUNIT_COUNTS") == want, f"want {want!r}, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    mixed = shard(1, 206, 203, failed=3, of=2, group=other)
    mixed.update(failures=2, errored=1)
    code, cells, log = compute(r, "list-two-legs",
                               {"phpunit-a1.json": shard(1, 206, 206, of=2), "phpunit-a2.json": shard(2, 206, 206, of=2),
                                "phpunit-b1.json": mixed, "phpunit-b2.json": shard(2, 206, 206, of=2, group=other)},
                               {"phpunit": "failure"})
    want = f"409/412 · worst of 2 legs<br>1 of 4 shards failed (3 tests):<br>• {other}, shard 1: 2 failures, 1 error"
    check("list-two-legs", cells.get("PHPUNIT_COUNTS") == want, f"want {want!r}, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "cell-sharded-missing-shard",
                               {"phpunit-1.json": shard(1, 100, 100), "phpunit-2.json": shard(2, 150, 150)},
                               {"phpunit": "failure"})
    cell = cells.get("PHPUNIT_COUNTS", "")
    want = "250/250<br>1 of 3 shards failed:<br>• Shard 3: no test report"
    check("cell-sharded-missing-shard", cell == want, f"want {want!r}, got {cell!r}\n{log}")

    code, cells, log = compute(r, "cell-sharded-null-shard",
                               {"phpunit-1.json": shard(1, 100, 100), "phpunit-2.json": shard(2, 150, 150),
                                "phpunit-3.json": {"leg": "PHP 8.3, NC stable35, pgsql, shard 3 of 3", "run": None, "total": 3,
                                                   "group": "PHP 8.3, NC stable35, pgsql", "shard": 3, "shards": 3}},
                               {"phpunit": "failure"})
    cell = cells.get("PHPUNIT_COUNTS", "")
    want = "250/250<br>1 of 3 shards failed:<br>• Shard 3: no test report"
    check("cell-sharded-null-shard", cell == want, f"want the shard without counts as a line, {want!r}, got {cell!r}\n{log}")

    # A whole leg whose every shard died before uploading: only the matrix's
    # list of legs, recorded by the other leg's shards, can name it.
    both = ["PHP 8.3, NC stable35, pgsql", other]
    alone = {f"phpunit-a{n}.json": dict(shard(n, 206, 206, of=2), total=4, groups=both) for n in (1, 2)}
    code, cells, log = compute(r, "cell-sharded-missing-leg", alone, {"phpunit": "failure"})
    want = f"412/412<br>2 of 4 shards failed:<br>• {other}: no test report from any shard"
    check("cell-sharded-missing-leg", cells.get("PHPUNIT_COUNTS") == want,
          f"want the leg that left no file named, {want!r}, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    # Every shard crashed before PHPUnit counted a test: no counts, but the
    # cell still names each shard.
    null = lambda n, of=3, group="PHP 8.3, NC stable35, pgsql", total=3: {  # noqa: E731
        "leg": f"{group}, shard {n} of {of}", "run": None, "total": total, "group": group, "shard": n, "shards": of}
    code, cells, log = compute(r, "cell-sharded-all-crashed",
                               {f"phpunit-{n}.json": null(n) for n in (1, 2, 3)}, {"phpunit": "failure"})
    # No counts for line 1: the header moves up beside the row's icon.
    want = "3 of 3 shards failed:<br>• Shard 1: no test report<br>• Shard 2: no test report<br>• Shard 3: no test report"
    check("cell-sharded-all-crashed", cells.get("PHPUNIT_COUNTS") == want,
          f"want every crashed shard named, {want!r}, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    both_crashed = {f"phpunit-{g}{n}.json": dict(null(n, of=2, group=group, total=4), groups=both)
                    for g, group in (("a", both[0]), ("b", other)) for n in (1, 2)}
    code, cells, log = compute(r, "cell-sharded-all-crashed", both_crashed, {"phpunit": "failure"})
    want = (f"4 of 4 shards failed:<br>• {both[0]}, shard 1: no test report<br>• {both[0]}, shard 2: no test report"
            f"<br>• {other}, shard 1: no test report<br>• {other}, shard 2: no test report")
    check("cell-sharded-all-crashed", cells.get("PHPUNIT_COUNTS") == want,
          f"want every crashed shard of both legs named, {want!r}, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    # A leg whose shards all crashed, beside a green leg: that leg is named.
    beside = {f"phpunit-a{n}.json": dict(shard(n, 206, 206, of=2), total=4, groups=both) for n in (1, 2)}
    beside.update({f"phpunit-b{n}.json": dict(null(n, of=2, group=other, total=4), groups=both) for n in (1, 2)})
    code, cells, log = compute(r, "cell-sharded-crashed-leg", beside, {"phpunit": "failure"})
    want = (f"412/412<br>2 of 4 shards failed:<br>• {other}, shard 1: no test report"
            f"<br>• {other}, shard 2: no test report")
    check("cell-sharded-crashed-leg", cells.get("PHPUNIT_COUNTS") == want,
          f"want the crashed leg's shards named, {want!r}, got {cells.get('PHPUNIT_COUNTS')!r}\n{log}")

    # Playwright gets the same lines; it records no failure/error split.
    pw = lambda n, run, passed: leg(f"shard {n}", run, passed, run - passed, total=6)  # noqa: E731
    code, cells, log = compute(r, "playwright-sharded-failing",
                               {f"playwright-shard-{n}.json": pw(n, 70, 70 - {2: 2, 5: 1}.get(n, 0)) for n in range(1, 7)},
                               {"playwright": "failure"})
    want = "417/420<br>2 of 6 shards failed (3 tests):<br>• Shard 2: 2 failed tests<br>• Shard 5: 1 failed test"
    check("playwright-sharded-failing", cells.get("PLAYWRIGHT_COUNTS") == want,
          f"want {want!r}, got {cells.get('PLAYWRIGHT_COUNTS')!r}\n{log}")

    code, cells, log = compute(r, "playwright-crashed-shard",
                               {"playwright-shard-1.json": leg("shard 1", 70, 70, total=2),
                                "playwright-shard-2.json": {"leg": "shard 2", "run": None, "total": 2}},
                               {"playwright": "failure"})
    want = "70/70<br>1 of 2 shards failed:<br>• Shard 2: no test report"
    check("playwright-crashed-shard", cells.get("PLAYWRIGHT_COUNTS") == want,
          f"want {want!r}, got {cells.get('PLAYWRIGHT_COUNTS')!r}\n{log}")

    # The Hydra gates row reads the runner's gates.json, in the shape
    # hydra-gates/scripts/lib/write_gates_json.py writes it.
    def gates(*records: tuple[int, str, str, object]) -> dict[str, dict]:
        return {"hydra-gates.json": {"schema": 1, "gates": [
            {"gate": g, "name": name, "verdict": verdict, "findings": findings} for g, name, verdict, findings in records]}}

    def gates_case(case: str, records: dict[str, dict], result: str, want: str) -> None:
        code, cells, log = compute(r, case, records, {"hydra": result})
        check(case, cells.get("HYDRA_COUNTS") == want, f"want {want!r}, got {cells.get('HYDRA_COUNTS')!r}\n{log}")

    # Passed of the gates that ran or should have; not-applicable gates stay
    # out of the cell. A header per kind, an icon only where it differs from
    # the row's.
    gates_case("hydra-green", gates((1, "license", "pass", 0), (2, "spdx", "pass", 0), (16, "spec-coverage", "pass", 0),
                                    (4, "composer-audit", "not-applicable", None), (33, "axe", "not-applicable", None)),
               "success", "3/3")
    gates_case("hydra-failing", gates((1, "license", "pass", 0), (16, "spec-coverage", "fail", 3),
                                      (46, "spec-anchor-existence", "fail", None), (2, "spdx", "pass", 0),
                                      (33, "axe", "not-applicable", None), (24, "deptrac", "not-run", None)),
               "failure", "2/5<br>2 gates failed:<br>• Gate 16 (spec-coverage): 3 findings"
               "<br>• Gate 46 (spec-anchor-existence): see its log<br>⏭️ 1 gate did not run:<br>• Gate 24 (deptrac)")
    gates_case("hydra-advisory", gates((1, "license", "pass", 0), (122, "sig-maintainability", "warning", 4)),
               "success", "1/2<br>⚠️ 1 gate not blocking:<br>• Gate 122 (sig-maintainability): 4 findings")
    gates_case("hydra-failed-and-advisory", gates((1, "license", "pass", 0), (16, "spec-coverage", "fail", 3),
                                                  (122, "sig-maintainability", "warning", 4)),
               "failure", "1/3<br>1 gate failed:<br>• Gate 16 (spec-coverage): 3 findings"
               "<br>⚠️ 1 gate not blocking:<br>• Gate 122 (sig-maintainability): 4 findings")
    gates_case("hydra-coverage", gates((1, "license", "pass", 0), (4, "composer-audit", "skipped", None),
                                       (24, "deptrac", "not-run", None)),
               "failure", "1/3<br>⏭️ 2 gates did not run:<br>• Gate 4 (composer-audit)<br>• Gate 24 (deptrac)")
    gates_case("hydra-green-not-run", gates((1, "license", "pass", 0), (24, "deptrac", "not-run", None)),
               "success", "1/2<br>⏭️ 1 gate did not run:<br>• Gate 24 (deptrac)")
    gates_case("hydra-other-reason", gates((1, "license", "pass", 0)),
               "failure", "1/1<br>no gate failed — another step failed, see the log")
    gates_case("hydra-many", gates(*((g, f"gate-{g}", "fail", 1) for g in range(1, 11))),
               "failure", "0/10<br>10 gates failed:" + "".join(f"<br>• Gate {g} (gate-{g}): 1 finding" for g in range(1, 9))
               + "<br>• … and 2 more gates")
    # A forced full run where every gate found no subject fails on purpose.
    gates_case("hydra-nothing-applied", gates((4, "composer-audit", "not-applicable", None), (33, "axe", "not-applicable", None)),
               "failure", "no gate applied (2 not applicable)")

    # ── Compute row details: the cells outside the Tests column ───────────
    def row_case(case: str, files: dict[str, object], key: str, want: str, env: dict[str, str] | None = None) -> None:
        code, cells, log = row_cells(r, case, files, env)
        check(case, code == 0 and cells.get(key) == want, f"want {key}={want!r}, got exit {code} {cells}\n{log}")

    sec = "results/result-security-composer/composer"
    npm = "results/result-security-npm/npm"
    # Whether the audit ran says more than its exit code: a feed that did not
    # answer is not a pass, and a disabled toolchain is a skip.
    row_case("rows-security-not-audited",
             {f"{sec}.txt": "success", f"{sec}-audit.json": {"audited": False, "reason": "the Packagist advisory feed was unavailable"}},
             "SECURITY_COMPOSER_CELL", "⏭️ not audited — the Packagist advisory feed was unavailable")
    row_case("rows-security-disabled", {f"{sec}.txt": "success", f"{sec}-audit.json": {"audited": False, "reason": "disabled"}},
             "SECURITY_COMPOSER_CELL", "⏭️")
    row_case("rows-security-install-failed",
             {f"{sec}.txt": "failure", f"{sec}-audit.json": {"audited": False, "reason": "composer install failed"}},
             "SECURITY_COMPOSER_CELL", "❌ not audited — composer install failed")
    # Counts only: the cell never names a package.
    row_case("rows-security-advisories", {f"{sec}.txt": "failure", f"{sec}-audit.json": {"audited": True, "advisories": 2, "abandoned": 0}},
             "SECURITY_COMPOSER_CELL", "❌ 2 advisories")
    row_case("rows-security-abandoned", {f"{sec}.txt": "success", f"{sec}-audit.json": {"audited": True, "advisories": 0, "abandoned": 1}},
             "SECURITY_COMPOSER_CELL", "✅ no advisories<br>⚠️ 1 abandoned package, not blocking")
    # npm audits at the critical bar, so its cell names that bar; with no count
    # before it, the count below the bar needs no leading separator.
    row_case("rows-security-below-bar", {f"{npm}.txt": "success", f"{npm}-audit.json": {"audited": True, "advisories": 0, "below_bar": 4}},
             "SECURITY_NPM_CELL", "✅ 4 below critical")
    row_case("rows-security-npm-critical", {f"{npm}.txt": "failure", f"{npm}-audit.json": {"audited": True, "advisories": 1, "below_bar": 4}},
             "SECURITY_NPM_CELL", "❌ 1 critical advisory · 4 below critical")
    row_case("rows-security-clean", {f"{npm}.txt": "success", f"{npm}-audit.json": {"audited": True, "advisories": 0, "below_bar": 0}},
             "SECURITY_NPM_CELL", "✅")

    licence = lambda n, status="ALLOWED", override="": {  # noqa: E731
        "package": f"vendor/package-{n}", "version": "1.0.0", "license": "GPL-3.0-only" if status == "DENIED" else "MIT",
        "status": status, "override": override, "ecosystem": "composer"}
    denied = [licence(n, "DENIED" if n < 2 else "ALLOWED") for n in range(143)]
    code, cells, log = row_cells(r, "rows-license-denied", {"license-reports/composer-licenses.json": denied})
    cell = cells.get("LICENSE_COMPOSER_CELL", "")
    check("rows-license-denied", cell == "❌ 141/143 · 2 denied" and "vendor/" not in cell,
          f"want '❌ 141/143 · 2 denied' and no package name, got {cell!r}\n{log}")
    row_case("rows-license-override",
             {"license-reports/composer-licenses.json": [licence(n, override="accepted: dual licence" if n < 2 else "") for n in range(143)]},
             "LICENSE_COMPOSER_CELL", "✅ 143/143 · 2 by override")

    code_files = {"verdict": "findings", "findings": 6, "files": [["lib/Service/ExportService.php", 4], ["lib/Db/ItemMapper.php", 2]]}
    found = "6 findings in 2 files:<br>• lib/Service/ExportService.php: 4<br>• lib/Db/ItemMapper.php: 2"
    row_case("rows-check-code-nonblocking",
             {"results/result-app-check-code/app-check-code.txt": "success", "results/result-app-check-code/app-check-code.json": code_files},
             "CHECK_CODE_CELL", f"✅ not blocking (`check-code-blocking: false`)<br>⚠️ {found}")
    row_case("rows-check-code-blocking",
             {"results/result-app-check-code/app-check-code.txt": "failure", "results/result-app-check-code/app-check-code.json": code_files},
             "CHECK_CODE_CELL", f"❌ {found}")

    counts = lambda files, complete, licensed, copyrighted, missing=(), other=0: {  # noqa: E731
        "files": files, "complete": complete, "licensed": licensed, "copyrighted": copyrighted,
        "missing_licenses": list(missing), "bad_licenses": 0, "other": other}
    # Line 1 counts files with both copyright and licence information. A
    # non-blocking finding keeps the job's ✅; the findings are on ⚠️ lines.
    row_case("rows-reuse-nonblocking",
             {"results/result-reuse/reuse.txt": "failure",
              "results/result-reuse/reuse.json": counts(4941, 1696, 1697, 1696, ["AGPL-3.0-or-later", "EUPL-1.2"])},
             "REUSE_CELL", "✅ 1696/4941 files<br>⚠️ not blocking:<br>• 3244 files without licence information"
             "<br>• 3245 files without copyright information<br>• 2 licence texts missing: AGPL-3.0-or-later, EUPL-1.2",
             {"REUSE_BLOCKING": "false"})
    row_case("rows-reuse-blocking",
             {"results/result-reuse/reuse.txt": "failure", "results/result-reuse/reuse.json": counts(130, 118, 118, 130)},
             "REUSE_CELL", "❌ 118/130 files<br>12 files without licence information", {"REUSE_BLOCKING": "true"})
    # Every file complete, the lint still red (an unused or deprecated licence,
    # a read error): the cell says why instead of a bare full count.
    row_case("rows-reuse-other",
             {"results/result-reuse/reuse.txt": "failure", "results/result-reuse/reuse.json": counts(130, 130, 130, 130, other=2)},
             "REUSE_CELL", "❌ 130/130 files<br>2 other findings, see the log", {"REUSE_BLOCKING": "true"})
    row_case("rows-reuse-clean",
             {"results/result-reuse/reuse.txt": "success", "results/result-reuse/reuse.json": counts(130, 130, 130, 130)},
             "REUSE_CELL", "✅ 130/130 files")

    lock = {"results/result-lockfile-sync/lockfile-sync.txt": "failure",
            "results/result-lockfile-sync/lockfile-sync.json": {"lines": ["Missing: @nextcloud/vue@9.1.0 from lock file"]}}
    row_case("rows-lockfile-nonblocking", lock, "LOCKFILE_CELL",
             "✅ not blocking (`lockfile-sync-blocking: false`)<br>⚠️ out of sync — npm ci will fail:"
             "<br>• Missing: @nextcloud/vue@9.1.0 from lock file", {"LOCKFILE_BLOCKING": "false"})
    row_case("rows-lockfile-blocking", lock, "LOCKFILE_CELL",
             "❌ out of sync — npm ci will fail:<br>• Missing: @nextcloud/vue@9.1.0 from lock file", {"LOCKFILE_BLOCKING": "true"})

    axe = "results/result-hydra-gates-axe/hydra-gates-axe.json"
    axe_txt = "results/result-hydra-gates-axe/hydra-gates-axe.txt"
    row_case("rows-axe-serious",
             {axe_txt: "failure",
              axe: {"report": True, "violations": 6, "serious": [["color-contrast", "serious", 12], ["label", "critical", 2]]}},
             "AXE_CELL", "❌ 2 serious or critical · 4 minor or moderate:<br>• color-contrast: serious, 12 elements"
             "<br>• label: critical, 2 elements")
    row_case("rows-axe-minor", {axe_txt: "success", axe: {"report": True, "violations": 4, "serious": []}},
             "AXE_CELL", "✅ none serious or critical · 4 minor or moderate")
    # The judge step records why there is no report: none reached the job,
    # the check step rejected it, or the helper could not read it.
    row_case("rows-axe-no-report", {axe_txt: "failure", axe: {"report": False, "reason": "absent"}},
             "AXE_CELL", "❌ no axe report — the Playwright run did not produce one")
    row_case("rows-axe-rejected", {axe_txt: "failure", axe: {"report": False, "reason": "rejected"}},
             "AXE_CELL", "❌ no axe report — the report was rejected, see the log")
    row_case("rows-axe-unreadable", {axe_txt: "failure", axe: {"report": False, "reason": "unreadable"}},
             "AXE_CELL", "❌ no axe report — the report is not a readable axe result")

    # A cancelled job keeps icon()'s ⏹️ superseded / ❌ cancelled, whatever
    # its detail file says: the Security record step writes a "stopped
    # before the audit ran" note for every job that did not succeed.
    row_case("rows-security-cancelled",
             {f"{npm}.txt": "cancelled", f"{npm}-audit.json": {"audited": False, "reason": "the job stopped before the audit ran"}},
             "SECURITY_NPM_CELL", "")
    row_case("rows-check-code-cancelled",
             {"results/result-app-check-code/app-check-code.txt": "cancelled",
              "results/result-app-check-code/app-check-code.json": {"verdict": "compliant", "findings": 0, "files": []}},
             "CHECK_CODE_CELL", "")
    row_case("rows-axe-cancelled", {axe_txt: "cancelled", axe: {"report": True, "violations": 0, "serious": []}}, "AXE_CELL", "")

    # Paths, licence ids and npm lines come from the pull request's own
    # files: a `|` must not split the cell, HTML and emphasis must stay text.
    row_case("rows-check-code-escaped",
             {"results/result-app-check-code/app-check-code.txt": "failure",
              "results/result-app-check-code/app-check-code.json": {
                  "verdict": "findings", "findings": 2, "files": [["lib/a|b.php", 1], ["lib/<b>x</b>_y.php", 1]]}},
             "CHECK_CODE_CELL", "❌ 2 findings in 2 files:<br>• lib/a\\|b.php: 1<br>• lib/&lt;b&gt;x&lt;/b&gt;\\_y.php: 1")

    # The license job writes [] when its tool fails: nothing read is not a pass.
    row_case("rows-license-empty", {"license-reports/npm-licenses.json": []}, "LICENSE_NPM_CELL", "⏭️ no dependencies read")

    # ── The producers, on real tool output (scripts/fixtures/test-counts/rows/) ─
    def producer(case: str, proc: subprocess.CompletedProcess, want: object) -> None:
        try:
            got = json.loads(proc.stdout)
        except ValueError:
            got = None
        check(case, proc.returncode == 0 and got == want, f"want {want}, got exit {proc.returncode} {proc.stdout!r}\n{proc.stderr}")

    rows = FIXTURES / "rows"
    for case, log, want in (
            ("producer-check-code-findings", "check-code-stable21-format.log",
             {"verdict": "findings", "findings": 6,
              "files": [["lib/Service/ExportService.php", 4], ["lib/Db/Item_Mapper.php", 2]]}),
            ("producer-check-code-not-defined", "check-code-nc35-not-defined.log", {"verdict": "none", "findings": 0, "files": []})):
        d = r.case_dir(case)
        shutil.copy(rows / log, d / "check-code.log")
        producer(case, r.run("check_code", d, ["myapp"]), want)
    producer("producer-reuse", r.run("reuse_counts", r.case_dir("producer-reuse"), [str(rows / "reuse-5.1.1-lint.json")]),
             {"files": 4, "complete": 1, "licensed": 2, "copyrighted": 2, "missing_licenses": ["EUPL-1.2"],
              "bad_licenses": 0, "other": 1})
    for case, call, fixture, want in (
            ("producer-composer-advisories", "composer_counts", "composer-2.10-audit.txt",
             {"audited": True, "advisories": 6, "abandoned": 1}),
            # An advisory the app ignores on purpose is not a finding.
            ("producer-composer-ignored", "composer_counts", "composer-audit-ignored.txt",
             {"audited": True, "advisories": 0, "abandoned": 0}),
            ("producer-npm-critical", "npm_counts", "npm-10.8-audit-critical.txt",
             {"audited": True, "advisories": 2, "below_bar": 0}),
            ("producer-npm-high", "npm_counts", "npm-11.21-audit-high.txt",
             {"audited": True, "advisories": 0, "below_bar": 3}),
            ("producer-npm-clean", "npm_counts", "npm-10.8-audit-clean.txt",
             {"audited": True, "advisories": 0, "below_bar": 0}),
            ("producer-lockfile", "desync_lines", "npm-10.8-ci-desync.txt",
             {"lines": ["Missing: is-number@7.0.0 from lock file"]})):
        producer(case, r.shell("lockfile" if call == "desync_lines" else "security", call, rows / fixture), want)

    # No files at all (an older run, or every job skipped): every row keeps its plain icon.
    code, cells, log = row_cells(r, "rows-no-files", {})
    check("rows-no-files", code == 0 and len(cells) == 8 and set(cells.values()) == {""},
          f"want eight empty cells, got exit {code} {cells}\n{log}")
    # A pin older than gates.json writes nothing: the row keeps its bare icon.
    gates_case("hydra-no-file", {}, "failure", "")
    gates_case("hydra-cancelled", gates((16, "spec-coverage", "fail", 3)), "cancelled", "")

    return failures


def groups_match_matrix(workflow: Path) -> dict[str, str]:
    """The phpunit counts step lists every leg from copies of the matrix's three vectors; they must not drift."""
    job = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]["phpunit"]
    matrix = job["strategy"]["matrix"]
    env = next(s for s in job["steps"] if s.get("id") == STEPS["phpunit"])["env"]
    failures = {}
    for key, vector in (("GROUP_PHP", "php-version"), ("GROUP_NEXTCLOUD", "nextcloud-ref"), ("GROUP_DATABASE", "database")):
        want = "${{ toJSON(" + str(matrix[vector]).removeprefix("${{ ").removesuffix(" }}") + ") }}"
        if str(env.get(key)) != want:
            failures[f"groups-match-matrix ({key})"] = f"want the matrix's {vector} expression {want!r}, got {env.get(key)!r}"
    return failures


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("workflow", nargs="?", default=str(ROOT / ".github" / "workflows" / "quality.yml"))
    ap.add_argument("--positive-control", action="store_true")
    args = ap.parse_args()

    programs = {name: extract(Path(args.workflow), step_id) for name, step_id in STEPS.items()}
    programs.update({name: shell_functions(Path(args.workflow), step_id, names)
                     for name, (step_id, names) in SHELL_STEPS.items()})

    with tempfile.TemporaryDirectory() as raw:
        tmp = Path(raw)
        if args.positive_control:
            baseline = assertions(programs, tmp / "baseline")
            if baseline:
                for case, failure in baseline.items():
                    print(f"::error::{case} fails before any mutation, so no control can be read: {failure}")
                return 1
            bad = 0
            for i, (program, anchor, replacement, case, what) in enumerate(MUTATIONS):
                if programs[program].count(anchor) != 1:
                    print(f"::error::mutation {what!r}: anchor {anchor!r} is not in the {program} program exactly once.")
                    bad += 1
                    continue
                mutated = dict(programs, **{program: programs[program].replace(anchor, replacement)})
                failures = assertions(mutated, tmp / f"mutation-{i}")
                if case not in failures:
                    print(f"::error::mutation {what!r} left case {case!r} green. This suite is not reading that branch.")
                    bad += 1
                else:
                    print(f"OK: {what} -> {case} goes red.")
            if bad:
                return 1
            print(f"OK: all {len(MUTATIONS)} mutations turn their named case red. The clean pass is a verdict.")
            return 0

        failures = assertions(programs, tmp)
    failures.update(groups_match_matrix(Path(args.workflow)))

    for case, failure in failures.items():
        print(f"::error::{case}: {failure}")
    if failures:
        return 1
    print("OK: the four test-count steps read real PHPUnit, Newman and Playwright output and render every cell as asserted, the row-details step renders the other rows as asserted, and the install-only leg resolver leaves every total as asserted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
