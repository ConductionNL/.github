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

Each list is written by a small step of its own (the linter steps sit close to
the size limit for one `run:` block) and read back by the step that uses it.
This suite runs the SHIPPED writer step, with the expression filled in the way
the runner fills it, then the reader's line:

  * large       2,100 changed paths (over 128 KiB) come back exactly.
  * small       a few paths, and `*`, come back unchanged.
  * hostile     paths holding quotes, `$(...)`, backticks and the
                here-document's own terminator come back as text, unrun.
  * full scope  outside diff scope the reader leaves the list unset.
  * wiring      every reader follows a writer of the same list in its job,
                and no step passes `php_files`, `frontend_files` or
                `phpunit_tests` through `env:` other than in a comparison.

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


WRITE = re.compile(r'cat > "\$RUNNER_TEMP/([a-z-]+)\.json" <<\'FILESEOF\'\n\$\{\{ toJSON\(needs\.changes\.outputs\.([a-z_]+)\) \}\}\nFILESEOF')
READ = re.compile(r'^if \[ "\$\{SCOPE:-full\}" = "diff" \]; then ([A-Z_]+)="\$\(jq -r \. "\$RUNNER_TEMP/([a-z-]+)\.json"\)"; fi$', re.M)


def jobs(workflow: Path) -> list[tuple[str, list[dict]]]:
    doc = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    return list({id(job.get("steps")): (name, job.get("steps") or []) for name, job in doc["jobs"].items()}.values())


def roundtrip(writer: str, reader: str, var: str, paths: str, scope: str, tmp: Path) -> tuple[int, str | None, str]:
    """Run the writer step with the expression filled in as the runner fills it, then the reader's line."""
    filled = re.sub(EXPRESSION % "[a-z_]+", lambda _: json.dumps(paths), writer)
    out = tmp / "read-back"
    out.unlink(missing_ok=True)
    (tmp / "write.sh").write_text(filled, encoding="utf-8")
    (tmp / "read.sh").write_text(reader + f'\n[ -z "${{{var}+set}}" ] || printf "%s" "${var}" > "{out}"\n', encoding="utf-8")
    env = {"PATH": "/usr/bin:/bin", "RUNNER_TEMP": str(tmp), "SCOPE": scope}
    log = ""
    for script in ("write.sh", "read.sh"):
        proc = subprocess.run(["bash", "-e", str(tmp / script)], cwd=tmp, env=env, capture_output=True, text=True)
        log += proc.stdout + proc.stderr
        if proc.returncode != 0:
            return proc.returncode, None, log[-1500:]
    return 0, out.read_text(encoding="utf-8") if out.is_file() else None, log[-1500:]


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
        for job, steps in jobs(workflow):
            written: dict[str, tuple[str, str]] = {}
            for step in steps:
                run = str(step.get("run") or "")
                where = f"{job} / {step.get('name')}"
                for key, value in (step.get("env") or {}).items():
                    for output in (*OUTPUTS, "phpunit_tests"):
                        if re.search(rf"outputs\.{output}(?!\s*(==|!=))", str(value)):
                            failures.setdefault("wiring", f"{where}: {key} = {value!r} passes the changed files through the environment")
                for name, output in WRITE.findall(run):
                    written[name] = (output, run)
                for var, name in READ.findall(run):
                    output = next((o for o, v in OUTPUTS.items() if v == var), None)
                    if output is None or name not in written or written[name][0] != output:
                        failures.setdefault("wiring", f"{where} reads {var} from {name}.json, which no earlier step of the job writes from {output}")
                        continue
                    readers[output] += 1
                    reader = READ.search(run).group(0) if len(READ.findall(run)) == 1 else ""
                    for case, paths in cases.items():
                        code, back, log = roundtrip(written[name][1], reader, var, paths, "diff", tmp)
                        if code != 0 or back != paths:
                            failures.setdefault(case, f"{where}: {len(paths)} bytes of {output} came back as {None if back is None else len(back)} bytes, exit {code}\n{log}")
                    code, back, log = roundtrip(written[name][1], reader, var, large, "full", tmp)
                    if code != 0 or back is not None:
                        failures.setdefault("full-scope", f"{where}: outside diff scope {var} must stay unset, got exit {code}\n{log}")
                    if (tmp / "pwned").exists() or (tmp / "pwned2").exists():
                        failures["hostile"] = f"{where}: a path in {output} was run as a command"
                for output, var in OUTPUTS.items():
                    # The `changes` job builds the list (`list <output> ...`); every other user reads it back.
                    if re.search(rf"\b{var}\b", run) and not READ.search(run) and f"list {output} " not in run:
                        failures.setdefault("wiring", f"{where} uses {var} but never reads it back from its file")
        bytes_large = len(json.dumps(large).encode())
    for output, count in readers.items():
        if not count:
            failures.setdefault("wiring", f"no step reads {output} back from a file")
    if bytes_large <= 128 * 1024:
        failures["large"] = f"the large case is only {bytes_large} bytes, not past the 128 KiB limit"
    for case, detail in failures.items():
        print(f"::error::{case}: {detail}")
    if failures:
        return 1
    print(f"OK: {readers['php_files']} step(s) read php_files and {readers['frontend_files']} read frontend_files from the "
          f"file an earlier step wrote; {bytes_large} bytes of paths, `*`, an empty list and hostile paths come back exactly, "
          "outside diff scope nothing is read, and no list goes through env:.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
