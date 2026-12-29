#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Self-test for the per-line verdict in quality.yml's PHP Quality and Vue Quality legs.

Extracts the shipped `Run ${{ matrix.tool }}` scripts and runs them against a
throwaway app whose phpcs and eslint are stubs that report one error on a
chosen line of lib/A.php or src/a.js. The range changed line 3 of each file.

    per line, finding on line 3 (changed)       -> the leg fails
    per line, finding on line 2 (untouched)     -> the leg passes, INHERITED
    file level (a pull request), finding line 2 -> the leg fails, as before

--positive-control drops the per-line switch and expects the suite to FAIL.
"""
import json, os, shutil, stat, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
control = "--positive-control" in sys.argv
wf = args[0] if args else ".github/workflows/quality.yml"
jobs = yaml.safe_load(open(wf))["jobs"]
CLASSIFIER = os.path.join(HERE, "..", "hydra-gates", "scripts", "lib", "diff_lines.py")


def step(job):
    return next(s["run"] for s in jobs[job]["steps"] if s.get("name") == "Run ${{ matrix.tool }}")


def fill(script, tool):
    for k, v in {"${{ matrix.tool }}": tool, "${{ inputs.frontend-path }}": ".",
                 "${{ inputs.enable-phpcs }}": "true", "${{ inputs.enable-phpmd }}": "true",
                 "${{ inputs.enable-psalm }}": "true", "${{ inputs.enable-phpstan }}": "true",
                 "${{ inputs.enable-phpmetrics }}": "true", "${{ inputs.enable-eslint }}": "true",
                 "${{ inputs.enable-stylelint }}": "true"}.items():
        script = script.replace(k, v)
    if control:
        script = script.replace('[ "${PER_LINE:-}" = true ] && PL=true', ':')
    return script


def stub(path, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write("#!/bin/bash\n" + body)
    os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)


def app():
    d = tempfile.mkdtemp()
    g = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip()
    g("init", "-q")
    for p in ("lib/A.php", "src/a.js"):
        os.makedirs(os.path.join(d, os.path.dirname(p)), exist_ok=True)
        open(os.path.join(d, p), "w").write("1\n2\nthree\n4\n")
    json.dump({"scripts": {"phpcs": "./vendor/bin/phpcs --standard=phpcs.xml"}}, open(os.path.join(d, "composer.json"), "w"))
    g("add", "-A"); g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")
    base = g("rev-parse", "HEAD")
    for p in ("lib/A.php", "src/a.js"):
        open(os.path.join(d, p), "w").write("1\n2\nTHREE\n4\n")
    g("add", "-A"); g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "head")
    head = g("rev-parse", "HEAD")
    # phpcs: one ERROR on $FINDING_LINE of lib/A.php, as JSON with --report=json.
    stub(os.path.join(d, "vendor/bin/phpcs"), r'''
if [ "${1:-}" = "--version" ]; then echo "PHP_CodeSniffer version 3.13.6 (stable)"; exit 0; fi
F="$PWD/lib/A.php"
if printf '%s\n' "$@" | grep -qx -- '--report=json'; then
  printf '{"files":{"%s":{"messages":[{"type":"ERROR","line":%s,"source":"S","message":"m"}]}}}' "$F" "$FINDING_LINE"
else
  echo "FILE: $F"; echo " $FINDING_LINE | ERROR | m"
fi
exit 1
''')
    # eslint via npx: one error on $FINDING_LINE of src/a.js; -o FILE writes JSON there.
    stub(os.path.join(d, ".bin/npx"), r'''
shift; shift
out=""; while [ $# -gt 0 ]; do case "$1" in -o) out="$2"; shift 2 ;; *) shift ;; esac; done
J=$(printf '[{"filePath":"%s","messages":[{"severity":2,"line":%s,"ruleId":"r","message":"m"}]}]' "$PWD/src/a.js" "$FINDING_LINE")
if [ -n "$out" ]; then printf '%s' "$J" > "$out"; else echo "src/a.js:$FINDING_LINE error m"; fi
exit 1
''')
    pkg = os.path.join(d, ".diff-lines-pkg/hydra-gates/scripts/lib")
    os.makedirs(pkg)
    shutil.copy(CLASSIFIER, pkg)
    tmp = tempfile.mkdtemp()
    os.makedirs(os.path.join(tmp, "changed-lines"))
    lines = subprocess.run([sys.executable, CLASSIFIER, "lines", base, head, "--repo", d], capture_output=True, text=True, check=True).stdout
    open(os.path.join(tmp, "changed-lines", "changed-lines.json"), "w").write(lines)
    return d, tmp


fails = 0


def run(job, tool, files_var, files, per_line, line):
    d, tmp = app()
    try:
        env = dict(os.environ, SCOPE="diff", PER_LINE=per_line, FINDING_LINE=str(line), RUNNER_TEMP=tmp,
                   GITHUB_WORKSPACE=d, PATH=os.path.join(d, ".bin") + os.pathsep + os.environ["PATH"])
        # As the "Write the changed ... files to a file" step leaves them.
        name = "php-files.json" if files_var == "PHP_FILES" else "frontend-files.json"
        with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
            fh.write(json.dumps(files) + "\n")
        env["PHP_RUN" if job == "php-quality" else "FE_RUN"] = "true"
        p = subprocess.run(["bash", "-e", "-c", fill(step(job), tool)], cwd=d, env=env, capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(d, ignore_errors=True)
        shutil.rmtree(tmp, ignore_errors=True)


for job, tool, var, files in [("php-quality", "phpcs", "PHP_FILES", "lib/A.php"), ("vue-quality", "eslint", "FE_FILES", "src/a.js")]:
    for per_line, line, want_fail, name in [("true", 3, True, "per line, finding on the changed line fails"),
                                            ("true", 2, False, "per line, finding on an untouched line is inherited"),
                                            ("false", 2, True, "file level, finding on an untouched line fails")]:
        rc, out = run(job, tool, var, files, per_line, line)
        ok = (rc != 0) == want_fail and (want_fail or "INHERITED" in out)
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {tool:6} {name} (exit {rc})")
        if not ok:
            print("        " + out[-1500:].replace("\n", "\n        "))

if control:
    if fails:
        print(f"OK: the control fires, {fails} case(s) failed without the per-line switch.")
        sys.exit(0)
    print("::error::Positive control did not fire.")
    sys.exit(1)
print("all cases passed" if not fails else f"{fails} case(s) failed")
sys.exit(1 if fails else 0)
