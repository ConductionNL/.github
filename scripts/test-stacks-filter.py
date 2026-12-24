#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Self-test for the `changes` job's stacks step in quality.yml (ADR-145, scope input).

Extracts the shipped `run:` script of step id `stacks` and executes it against
throwaway git repositories, one changed file per case. A pull request into
main answers per stack; every other shape must answer `true` for both.

--positive-control sabotages the fail-safe (a pull request into beta answers
from the diff instead of running both) and expects the suite to FAIL, so a
clean pass is a verdict and not a suite that stopped reading the file.
"""
import os, subprocess, sys, tempfile, shutil
import yaml

args = [a for a in sys.argv[1:] if not a.startswith("--")]
control = "--positive-control" in sys.argv
wf = args[0] if args else ".github/workflows/quality.yml"
steps = yaml.safe_load(open(wf))["jobs"]["changes"]["steps"]
script = next(s["run"] for s in steps if s.get("id") == "stacks")
if control:
    sab = '[ "${BASE_REF:-}" = "main" ] || both'
    assert sab in script, "positive control could not find the base check"
    script = script.replace(sab, ': || both')

def run(path, base_ref="main", event="pull_request", ref="", scope="auto"):
    d = tempfile.mkdtemp()
    try:
        g = lambda *a: subprocess.run(["git", *a], cwd=d, check=True, capture_output=True, text=True).stdout.strip()
        g("init", "-q"); g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "b")
        base = g("rev-parse", "HEAD")
        f = os.path.join(d, path); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w").write("x\n")
        g("add", "-A"); g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c")
        head = g("rev-parse", "HEAD")
        out = os.path.join(tempfile.mkdtemp(), "out")
        env = dict(os.environ, EVENT=event, BASE_REF=base_ref, BASE_SHA=base, HEAD_SHA=head, BEFORE=base, REF=ref, SCOPE_INPUT=scope,
                   GITHUB_OUTPUT=out, GITHUB_STEP_SUMMARY=os.devnull)
        subprocess.run(["bash", "-c", script], cwd=d, env=env, capture_output=True, text=True)
        kv = dict(l.split("=", 1) for l in open(out).read().splitlines() if "=" in l)
        return kv.get("php"), kv.get("frontend")
    finally:
        shutil.rmtree(d, ignore_errors=True)

CASES = [
    ("lib/Service/A.php", "main", "pull_request", ("true", "false")),
    ("composer.lock", "main", "pull_request", ("true", "false")),
    ("appinfo/info.xml", "main", "pull_request", ("true", "false")),
    ("src/views/App.vue", "main", "pull_request", ("false", "true")),
    ("package-lock.json", "main", "pull_request", ("false", "true")),
    ("l10n/nl.js", "main", "pull_request", ("false", "true")),
    ("docs/intro.md", "main", "pull_request", ("false", "false")),
    (".github/workflows/ci.yml", "main", "pull_request", ("true", "true")),
    ("docs/intro.md", "beta", "pull_request", ("true", "true")),
    ("docs/intro.md", "stable32", "pull_request", ("true", "true")),
    ("docs/intro.md", "", "push", ("true", "true")),
]
fails = 0
CASES = [(p, b, e, "", "auto", w) for p, b, e, w in CASES] + [
    # Pushes to main check the diff alone; pushes elsewhere and scope=full run both.
    ("docs/intro.md", "", "push", "refs/heads/main", "auto", ("false", "false")),
    ("lib/Service/A.php", "", "push", "refs/heads/main", "auto", ("true", "false")),
    ("docs/intro.md", "", "push", "refs/heads/stable32", "auto", ("true", "true")),
    ("docs/intro.md", "main", "pull_request", "", "full", ("true", "true")),
    ("docs/intro.md", "beta", "pull_request", "", "diff", ("false", "false")),
    ("docs/intro.md", "main", "pull_request", "", "bogus", ("true", "true")),
]
for path, base, event, ref, scope, want in CASES:
    got = run(path, base, event, ref, scope)
    ok = got == want
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {event} {base or '-':9} {path:28} php/frontend={got} (want {want})")
if control:
    if fails:
        print(f"OK — the control fires: {fails} case(s) failed with a sabotaged fail-safe.")
        sys.exit(0)
    print("::error::Positive control did not fire: the suite passes with a broken fail-safe.")
    sys.exit(1)
print(f"{len(CASES) - fails}/{len(CASES)} passed")
sys.exit(1 if fails else 0)
