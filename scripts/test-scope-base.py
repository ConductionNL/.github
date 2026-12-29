#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Self-test for the base the `changes` job's stacks step in quality.yml resolves.

Extracts the shipped `run:` script of step id `stacks` and runs it against
throwaway git repositories. A prerelease is judged against the newest earlier
release tag in its history (unstable `-dev.` tags skipped), per line and with
the whole PHPUnit suite; a stable release and a first release run in full, a push diffs from its previous tip or, without a usable
one, from the head's first parent, and a scheduled run stays full.

--positive-control lets the release arm accept a `-dev.` tag as its base and
expects the suite to FAIL, so a clean pass is a verdict and not a suite that
stopped reading the file.
"""
import os, shutil, subprocess, sys, tempfile
import yaml

args = [a for a in sys.argv[1:] if not a.startswith("--")]
control = "--positive-control" in sys.argv
wf = args[0] if args else ".github/workflows/quality.yml"
steps = yaml.safe_load(open(wf))["jobs"]["changes"]["steps"]
script = next(s["run"] for s in steps if s.get("id") == "stacks")
if control:
    sab = "grep -E '^v?[0-9]+\\.[0-9]+\\.[0-9]+(-(alpha|beta|rc)(\\.?[0-9]+)?)?$'"
    assert sab in script, "positive control could not find the release tag filter"
    script = script.replace(sab, "grep -E '^v'")

ZERO = "0" * 40


def repo(commits):
    """A repository with one commit per entry: (file, [tags]). Returns (dir, [sha per commit])."""
    d = tempfile.mkdtemp()
    g = lambda *a: subprocess.run(["git", *a], cwd=d, check=True, capture_output=True, text=True).stdout.strip()
    g("init", "-q")
    shas = []
    for i, (path, tags) in enumerate(commits):
        f = os.path.join(d, path)
        os.makedirs(os.path.dirname(f) or d, exist_ok=True)
        open(f, "a").write("%d\n" % i)
        g("add", "-A")
        date = "2026-01-%02dT00:00:00" % (i + 1)
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c%d" % i],
                       cwd=d, check=True, capture_output=True,
                       env=dict(os.environ, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date))
        shas.append(g("rev-parse", "HEAD"))
        for t in tags:
            # Lightweight, as a GitHub release creates them: dated by the commit.
            g("tag", t)
    return d, shas


def run(d, **env):
    out = os.path.join(tempfile.mkdtemp(), "out")
    e = dict(os.environ, SCOPE_INPUT="auto", BASE_REF="", BASE_SHA="", REF="", BEFORE="", RELEASE_TAG="",
             GITHUB_OUTPUT=out, GITHUB_STEP_SUMMARY=os.devnull)
    e.update(env)
    subprocess.run(["bash", "-c", script], cwd=d, env=e, capture_output=True, text=True)
    kv, lines = {}, iter(open(out).read().splitlines())
    for line in lines:
        if "<<" in line and "=" not in line:
            key, mark = line.split("<<", 1)
            body = []
            for b in lines:
                if b == mark:
                    break
                body.append(b)
            kv[key] = "\n".join(body)
        elif "=" in line:
            k, v = line.split("=", 1)
            kv[k] = v
    return kv


fails = 0


def check(name, kv, scope, base=None):
    global fails
    got = (kv.get("scope"), kv.get("diff_base") if scope == "diff" else None)
    want = (scope, base if scope == "diff" else None)
    ok = got == want
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {name:62} scope/base={got[0]}/{(got[1] or '-')[:12]} (want {want[0]}/{(want[1] or '-')[:12]})")
    if not ok:
        print("        reason: " + kv.get("scope_reason", "<none>"))


# A release with an earlier beta, dev tags in between: judged against the beta.
d, s = repo([("README.md", []), ("lib/A.php", ["v1.0.0-beta.1"]), ("lib/B.php", ["v1.0.0-dev.20260103"]),
             ("src/App.vue", ["v1.0.0-dev.20260104"]), ("lib/C.php", ["v1.0.0-beta.2"])])
check("release beta.2, previous beta.1, dev tags between", run(d, EVENT="release", REF="refs/tags/v1.0.0-beta.2",
      RELEASE_TAG="v1.0.0-beta.2", HEAD_SHA=s[4]), "diff", s[1])
check("release beta.2 also names the base tag", {"scope": "diff" if "v1.0.0-beta.1" in run(
      d, EVENT="release", RELEASE_TAG="v1.0.0-beta.2", HEAD_SHA=s[4]).get("diff_base_name", "") else "missing",
      "diff_base": s[1]}, "diff", s[1])
shutil.rmtree(d, ignore_errors=True)

# Two release tags on one commit: the search starts at the parent, so the
# diff reaches back to the previous release and is not empty.
d, s = repo([("README.md", ["v1.0.0"]), ("lib/A.php", []), ("lib/B.php", ["v1.1.0-rc.1", "v1.1.0-rc.2"])])
check("release rc.2 on rc.1's commit, previous v1.0.0", run(d, EVENT="release", RELEASE_TAG="v1.1.0-rc.2",
      HEAD_SHA=s[2]), "diff", s[0])
# A stable release is judged on the full tree, whatever came before it.
check("stable release v1.1.0 is full scope", run(d, EVENT="release", RELEASE_TAG="v1.1.0", HEAD_SHA=s[2]), "full")
shutil.rmtree(d, ignore_errors=True)

# Tags without the v prefix count too.
d, s = repo([("README.md", ["0.9.0"]), ("lib/A.php", ["0.9.1-beta.1"])])
check("release 0.9.1-beta.1, previous 0.9.0 (no v prefix)", run(d, EVENT="release", RELEASE_TAG="0.9.1-beta.1",
      HEAD_SHA=s[1]), "diff", s[0])
shutil.rmtree(d, ignore_errors=True)

# A prerelease runs the whole PHPUnit suite with the configured shards, and
# is judged per line; a pull request is not.
d, s = repo([("README.md", ["v1.0.0"]), ("lib/A.php", ["v1.1.0-beta.1"])])
kv = run(d, EVENT="release", RELEASE_TAG="v1.1.0-beta.1", HEAD_SHA=s[1], SHARDS_INPUT="4")
check("  ... prerelease: whole PHPUnit suite, 4 shards, per line",
      {"scope": "diff" if (kv.get("phpunit_tests"), kv.get("shards"), kv.get("per_line")) == ("*", "4", "true")
       else "got %r" % ((kv.get("phpunit_tests"), kv.get("shards"), kv.get("per_line")),), "diff_base": s[0]}, "diff", s[0])
kv = run(d, EVENT="pull_request", BASE_REF="main", BASE_SHA=s[0], HEAD_SHA=s[1])
check("  ... pull request into main: per line, one shard",
      {"scope": "diff" if (kv.get("per_line"), kv.get("shards")) == ("true", "1") else "got %r" % ((kv.get("per_line"), kv.get("shards")),),
       "diff_base": kv.get("diff_base")}, "diff", s[0])
kv = run(d, EVENT="push", REF="refs/heads/main", BEFORE=s[0], HEAD_SHA=s[1])
check("  ... push to main: per line",
      {"scope": "diff" if kv.get("per_line") == "true" else "per_line=%r" % kv.get("per_line"),
       "diff_base": kv.get("diff_base")}, "diff", s[0])
shutil.rmtree(d, ignore_errors=True)

# A first release: only dev tags before it, so no base and the full suite.
d, s = repo([("README.md", ["v0.1.0-dev.20260101"]), ("lib/A.php", ["v0.1.0-beta.1"])])
check("first release (only dev tags before it)", run(d, EVENT="release", RELEASE_TAG="v0.1.0-beta.1", HEAD_SHA=s[1]), "full")
shutil.rmtree(d, ignore_errors=True)

# scope=full still wins on a release.
d, s = repo([("README.md", ["v1.0.0"]), ("lib/A.php", ["v1.0.1-beta.1"])])
check("prerelease with scope full", run(d, EVENT="release", RELEASE_TAG="v1.0.1-beta.1", HEAD_SHA=s[1], SCOPE_INPUT="full"),
      "full")

# Pushes to main.
check("push with a previous tip", run(d, EVENT="push", REF="refs/heads/main", BEFORE=s[0], HEAD_SHA=s[1]),
      "diff", s[0])
check("push with a zero previous tip: first parent", run(d, EVENT="push", REF="refs/heads/main", BEFORE=ZERO,
      HEAD_SHA=s[1]), "diff", s[0])
check("push with an empty previous tip: first parent", run(d, EVENT="push", REF="refs/heads/main", BEFORE="",
      HEAD_SHA=s[1]), "diff", s[0])
check("push whose previous tip is not in the clone: first parent", run(d, EVENT="push", REF="refs/heads/main",
      BEFORE="1" * 40, HEAD_SHA=s[1]), "diff", s[0])
check("push of a root commit with a zero previous tip", run(d, EVENT="push", REF="refs/heads/main", BEFORE=ZERO,
      HEAD_SHA=s[0]), "full")
check("push to a stable branch stays full", run(d, EVENT="push", REF="refs/heads/stable1", BEFORE=s[0],
      HEAD_SHA=s[1]), "full")
check("nightly (schedule) stays full", run(d, EVENT="schedule", REF="refs/heads/main", HEAD_SHA=s[1]), "full")
check("manual run stays full", run(d, EVENT="workflow_dispatch", REF="refs/heads/main", HEAD_SHA=s[1]), "full")
shutil.rmtree(d, ignore_errors=True)

# A release whose range changed phpmd.xml and a workflow: the static tools
# examine the changed files, not the whole tree. A push widens, as before.
d, s = repo([("README.md", ["v1.0.0"]), ("phpmd.xml", []), (".github/workflows/ci.yml", []),
             ("lib/A.php", ["v1.0.1-beta.1"])])
kv = run(d, EVENT="release", RELEASE_TAG="v1.0.1-beta.1", HEAD_SHA=s[3])
check("release with tool and CI config changes", kv, "diff", s[0])
check("  ... examines the changed PHP files, not the whole tree",
      {"scope": "diff" if kv.get("php_files") == "lib/A.php" else "php_files=%r" % kv.get("php_files"),
       "diff_base": s[0]}, "diff", s[0])
kv = run(d, EVENT="push", REF="refs/heads/main", BEFORE=s[0], HEAD_SHA=s[3])
check("  ... a push with the same change widens to the whole tree",
      {"scope": "diff" if kv.get("php_files") == "*" else "php_files=%r" % kv.get("php_files"),
       "diff_base": kv.get("diff_base")}, "diff", s[0])
shutil.rmtree(d, ignore_errors=True)

# A pull request whose target moved on after it branched: the changed lines
# come from the merge base, so the target's own change is not the PR's.
d = tempfile.mkdtemp()
g = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True).stdout.strip()
g("init", "-q", "-b", "main")
os.makedirs(os.path.join(d, "lib"))
open(os.path.join(d, "lib/A.php"), "w").write("1\n2\n3\n4\n")
g("add", "-A"); g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")
g("checkout", "-q", "-b", "feature")
open(os.path.join(d, "lib/A.php"), "w").write("1\n2\nTHREE\n4\n")
g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-am", "pr")
pr_head = g("rev-parse", "HEAD")
g("checkout", "-q", "main")
open(os.path.join(d, "lib/A.php"), "w").write("ONE\n2\n3\n4\n")
g("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-am", "main moved")
main_tip = g("rev-parse", "HEAD")
g("checkout", "-q", pr_head)
pkg = os.path.join(d, ".diff-lines-pkg/hydra-gates/scripts/lib")
os.makedirs(pkg)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../hydra-gates/scripts/lib/diff_lines.py"), pkg)
lines_script = next(s["run"] for s in steps if s.get("id") == "lines")
tmp = tempfile.mkdtemp()
subprocess.run(["bash", "-c", lines_script], cwd=d, capture_output=True, text=True,
               env=dict(os.environ, BASE=main_tip, HEAD_SHA=pr_head, RUNNER_TEMP=tmp,
                        GITHUB_OUTPUT=os.path.join(tmp, "out"), GITHUB_STEP_SUMMARY=os.devnull))
import json as _json
got = _json.load(open(os.path.join(tmp, "changed-lines", "changed-lines.json")))
check("pull request into a moved main: changed lines from the merge base",
      {"scope": "diff" if got == {"lib/A.php": [[3, 3]]} else "lines=%r" % got, "diff_base": "x"}, "diff", "x")
shutil.rmtree(d, ignore_errors=True); shutil.rmtree(tmp, ignore_errors=True)

if control:
    if fails:
        print(f"OK: the control fires, {fails} case(s) failed with a dev tag accepted as a release base.")
        sys.exit(0)
    print("::error::Positive control did not fire: the suite passes with a dev tag accepted as a release base.")
    sys.exit(1)
print("all cases passed" if not fails else f"{fails} case(s) failed")
sys.exit(1 if fails else 0)
