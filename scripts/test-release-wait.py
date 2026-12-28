#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Self-test for release.yml's "Wait for a green quality run" step.

Extracts the shipped Python of that step and runs it against a fake `gh` that
serves one completed quality run. A green run passes and prints the scope and
base its "Changed paths" job announced; a red run fails and names the failed
job; a run whose scope notice cannot be read still decides on its conclusion.

--positive-control makes the step read the wrong job for the scope notice and
expects the suite to FAIL.
"""
import json, os, stat, subprocess, sys, tempfile
import yaml

args = [a for a in sys.argv[1:] if not a.startswith("--")]
control = "--positive-control" in sys.argv
wf = args[0] if args else ".github/workflows/release.yml"
steps = yaml.safe_load(open(wf))["jobs"]["release"]["steps"]
run_block = next(s["run"] for s in steps if s.get("name", "").startswith("Wait for a green quality run"))
code = run_block.split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
if control:
    sab = 'j["name"].endswith("Changed paths")'
    assert sab in code, "positive control could not find the Changed paths lookup"
    code = code.replace(sab, 'j["name"].endswith("PHP Quality (lint)")')

NOTICE = "Diff scope — diff against the previous release tag v2.2.0-beta.13 at 2f829e4df97c, over 2f829e4..d55c282: PHP files=29"


def case(conclusion, annotations):
    d = tempfile.mkdtemp()
    data = {
        "runs": {"workflow_runs": [{"id": 7, "status": "completed", "conclusion": conclusion, "html_url": "https://run/7"}]},
        "jobs": {"jobs": [
            {"id": 11, "name": "quality / Changed paths", "conclusion": "success"},
            {"id": 12, "name": "quality / PHP Quality (lint)", "conclusion": "success" if conclusion == "success" else "failure"},
        ]},
        "annotations": annotations,
    }
    json.dump(data, open(os.path.join(d, "data.json"), "w"))
    gh = os.path.join(d, "gh")
    open(gh, "w").write(
        "#!/usr/bin/env python3\n"
        "import json, sys\n"
        "d = json.load(open(%r))\n"
        "p = sys.argv[2]\n"
        "if '/check-runs/11/annotations' in p: print(json.dumps(d['annotations']))\n"
        "elif '/check-runs/' in p: print('[]')\n"
        "elif '/jobs' in p: print(json.dumps(d['jobs']))\n"
        "else: print(json.dumps(d['runs']))\n" % os.path.join(d, "data.json"))
    os.chmod(gh, os.stat(gh).st_mode | stat.S_IEXEC)
    env = dict(os.environ, PATH=d + os.pathsep + os.environ["PATH"], REPO="o/r", SHA="d55c282f8e94",
               QUALITY_WORKFLOW="ci.yml", WAIT_MINUTES="1")
    p = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


fails = 0


def check(name, ok, out):
    global fails
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        print("        " + out.replace("\n", "\n        "))


rc, out = case("success", [{"message": NOTICE}, {"message": "other"}])
check("green run passes and names its base", rc == 0 and "judged on: " + NOTICE in out, out)
rc, out = case("failure", [{"message": NOTICE}])
check("red run fails and names the failed job", rc == 1 and "PHP Quality (lint)" in out and "v2.2.0-beta.13" in out, out)
rc, out = case("success", [])
check("green run without a readable scope still passes, with a warning", rc == 0 and "::warning::" in out, out)

if control:
    if fails:
        print(f"OK: the control fires, {fails} case(s) failed with the wrong job read.")
        sys.exit(0)
    print("::error::Positive control did not fire.")
    sys.exit(1)
print("all cases passed" if not fails else f"{fails} case(s) failed")
sys.exit(1 if fails else 0)
