#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Prove the diff-scoped linters get their changed files however many there are.

WHY
---
In diff scope the `changes` job lists the changed PHP and frontend files, and
the PHP quality, frontend lint and frontend unit-test steps examine only those.
Passed through `env:`, a list over the kernel's 128 KiB limit for one
environment string stops the step before it starts ("Argument list too long"),
and the job reports red without examining anything. So each step writes the
list to a file with toJSON in a quoted here-document and reads it back.

This suite runs each SHIPPED step's own opening lines, with the expression
filled in the way the runner fills it:

  * large       2,100 changed paths (over 128 KiB) come back exactly.
  * small       a few paths, and `*`, come back unchanged.
  * hostile     paths holding quotes, `$(...)`, backticks and the
                here-document's own terminator come back as text, unrun.
  * wiring      no step passes `php_files` or `frontend_files` through
                `env:` other than in a comparison.

Usage:  test-diff-files-from-file.py [workflow.yml]
Exit:   0 all assertions hold, 1 at least one failed.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS = {"php_files": "PHP_FILES", "frontend_files": "FE_FILES"}
EXPRESSION = r"\$\{\{\s*toJSON\(needs\.changes\.outputs\.(%s)\)\s*\}\}"


def steps(workflow: Path) -> list[tuple[str, dict]]:
    doc = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    jobs = {id(job.get("steps")): (name, job) for name, job in doc["jobs"].items()}.values()
    return [(name, step) for name, job in jobs for step in (job.get("steps") or [])]


def opening(run: str, output: str) -> str | None:
    """The step's script up to the line that reads the list back."""
    var = OUTPUTS[output]
    lines = run.split("\n")
    for i, line in enumerate(lines):
        if line.startswith(f'{var}="$(jq -r . '):
            return "\n".join(lines[: i + 1]) + "\n"
    return None


def roundtrip(script: str, output: str, paths: str, tmp: Path) -> tuple[int, str, str]:
    filled, found = re.subn(EXPRESSION % re.escape(output), lambda _: json.dumps(paths), script)
    if found != 1 or "${{" in filled:
        return -1, "", f"{found} toJSON expression(s) for {output}, or another expression left"
    out = tmp / "read-back"
    out.unlink(missing_ok=True)
    (tmp / "step.sh").write_text(filled + f'printf "%s" "${OUTPUTS[output]}" > "{out}"\n', encoding="utf-8")
    proc = subprocess.run(["bash", "-e", str(tmp / "step.sh")], cwd=tmp, env={"PATH": "/usr/bin:/bin", "RUNNER_TEMP": str(tmp)},
                          capture_output=True, text=True)
    return proc.returncode, out.read_text(encoding="utf-8") if out.is_file() else "", (proc.stdout + proc.stderr)[-1500:]


def main() -> int:
    workflow = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".github" / "workflows" / "quality.yml"
    failures: dict[str, str] = {}
    large = "\n".join(f"lib/Service/Generated/Module{i:05d}/SomeRatherLongGeneratedServiceName.php" for i in range(2100))
    hostile = "\n".join(["lib/A.php", "FILESEOF", "lib/$(touch pwned).php", "lib/`touch pwned2`.php",
                         'lib/"quoted".php', "lib/it's.php", "src/a b.vue"])
    cases = {"large": large, "small": "lib/A.php\nsrc/b.vue", "whole-tree": "*", "empty": "", "hostile": hostile}
    readers = {output: 0 for output in OUTPUTS}
    with tempfile.TemporaryDirectory() as raw:
        tmp = Path(raw)
        for job, step in steps(workflow):
            run = str(step.get("run") or "")
            where = f"{job} / {step.get('name')}"
            for key, value in (step.get("env") or {}).items():
                for output in OUTPUTS:
                    if re.search(rf"outputs\.{output}(?!\s*(==|!=))", str(value)):
                        failures["wiring"] = f"{where}: {key} = {value!r} passes the changed files through the environment"
            for output in OUTPUTS:
                if not re.search(rf"\b{OUTPUTS[output]}\b", run) or not re.search(rf"outputs\.{output}\b", run):
                    continue
                readers[output] += 1
                script = opening(run, output)
                if script is None:
                    failures["wiring"] = f"{where} uses {OUTPUTS[output]} but never reads it back from its file"
                    continue
                for case, paths in cases.items():
                    code, back, log = roundtrip(script, output, paths, tmp)
                    if code != 0 or back != paths:
                        failures[case] = f"{where}: {len(paths)} bytes of {output} came back as {len(back)} bytes, exit {code}\n{log}"
                if (tmp / "pwned").exists() or (tmp / "pwned2").exists():
                    failures["hostile"] = f"{where}: a path in {output} was run as a command"
        bytes_large = len(json.dumps(large).encode())
    for output, count in readers.items():
        if not count:
            failures["wiring"] = f"no step reads {output} back from a file"
    if bytes_large <= 128 * 1024:
        failures["large"] = f"the large case is only {bytes_large} bytes, not past the 128 KiB limit"
    for case, detail in failures.items():
        print(f"::error::{case}: {detail}")
    if failures:
        return 1
    print(f"OK: {readers['php_files']} step(s) read php_files and {readers['frontend_files']} read frontend_files from a file; "
          f"{bytes_large} bytes of paths, `*`, an empty list and hostile paths come back exactly, and none goes through env:.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
