#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""NEW or INHERITED: which findings sit on a line a change touched.

The classification of hydra `scripts/diff-check.py`, the check run while
building, as a package helper so CI judges a range the same way:

    NEW        on a line the range added or modified   -> counts
    INHERITED  on a line the range did not touch       -> reported, does not count

`hunks_added_lines`, `is_new` and `split` are that script's functions. One
difference: a finding in a repository file the range did not change (a trait
phpstan analyses alongside the changed files) is INHERITED, since none of its
lines was touched. A path that is no file of the repository at all is a
path-mapping defect and still counts as NEW, labelled `unmapped-path`.

    diff_lines.py lines BASE HEAD [--repo DIR]
        print {path: [[first, last], ...]} for the lines HEAD added or
        modified relative to BASE, as JSON

    diff_lines.py classify TOOL REPORT --lines FILE [--repo DIR] [--prefix P] [--rc N]
        TOOL is phpcs, phpstan, psalm, phpmd, eslint or stylelint; REPORT is
        the tool's report (JSON, text for phpmd). Prints the NEW and the
        INHERITED findings. --prefix is prepended to report paths that are
        relative to a subdirectory (the frontend path). --rc is the tool's
        exit code: a non-zero exit with no finding in the report is a tool
        that did not run, not a pass.

Exit codes of `classify`: 0 no NEW finding (or the tool exited 0 with no
report), 1 at least one NEW finding, 99 the report could not be read after a
non-zero exit (not a pass).
"""

import argparse
import json
import os
import re
import subprocess
import sys

INFRA = 99


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError("git %s exited %d: %s" % (" ".join(args), p.returncode, p.stderr.strip()[:400]))
    return p.stdout


def hunks_added_lines(diff_text):
    """Map path -> set of line numbers (in the new tree) that the diff added
    or modified. `diff_text` is `git diff -U0` output."""
    added = {}
    path = None
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            path = line[4:]
            path = path[2:] if path.startswith("b/") else path
            if path == "/dev/null":
                path = None
            continue
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if m and path:
            start = int(m.group(1))
            count = int(m.group(2)) if m.group(2) is not None else 1
            if count == 0:
                continue
            added.setdefault(path, set()).update(range(start, start + count))
    return added


def to_ranges(lines):
    out, run = [], None
    for n in sorted(lines):
        if run and n == run[1] + 1:
            run[1] = n
        else:
            run = [n, n]
            out.append(run)
    return out


def from_ranges(data):
    return {p: {n for a, b in r for n in range(a, b + 1)} for p, r in data.items()}


def is_new(added, path, line):
    lines = added.get(path)
    if lines is None:
        return False
    if lines == "*":
        return True
    return line in lines


def rel(repo, path):
    """Repo-relative form of a tool-reported path (absolute, or phpcs's
    absolute path with the leading slash stripped)."""
    path = os.path.normpath(path)
    if not os.path.isabs(path) and ("/" + path).startswith(repo.rstrip("/") + "/"):
        path = "/" + path
    if os.path.isabs(path):
        try:
            return os.path.relpath(path, repo)
        except ValueError:
            return path
    return path


def split(findings, added, repo):
    """NEW if on a touched line, INHERITED otherwise. A finding whose path is
    no file of the repository counts as NEW and is labelled unmapped."""
    new, old = [], []
    for f in findings:
        path = rel(repo, f["file"]) if f["file"] else ""
        f = dict(f, file=path)
        if not path:
            new.append(f)
        elif path not in added and not os.path.isfile(os.path.join(repo, path)):
            new.append(dict(f, rule=("unmapped-path " + f.get("rule", "")).strip()))
        elif is_new(added, path, f["line"]):
            new.append(f)
        else:
            old.append(f)
    return new, old


def _json_after(text, opener):
    i = text.find(opener)
    if i < 0:
        raise ValueError("no JSON in the report")
    return json.loads(text[i:])


def _json_docs(text):
    """Every JSON object in `text`, for reports that concatenate several."""
    dec, i, docs = json.JSONDecoder(), 0, []
    while True:
        i = text.find("{", i)
        if i < 0:
            return docs
        try:
            doc, end = dec.raw_decode(text, i)
        except ValueError:
            i += 1
            continue
        docs.append(doc)
        i = end


def parse(tool, text, prefix=""):
    """Findings [{file, line, rule, msg}] from a tool report. Errors only:
    a warning does not fail the tool, so it is not a finding here."""
    out = []

    def add(path, line, rule, msg):
        if path and prefix and not os.path.isabs(path):
            path = os.path.join(prefix, path)
        out.append({"file": path or "", "line": int(line or 0), "rule": rule or "", "msg": msg or ""})

    if tool == "phpcs":
        data = _json_after(text, "{")
        for path, info in (data.get("files") or {}).items():
            for m in info.get("messages", []):
                if m.get("type") == "ERROR":
                    add(path, m.get("line"), m.get("source"), m.get("message"))
    elif tool == "phpstan":
        data = _json_after(text, "{")
        for path, info in (data.get("files") or {}).items():
            for m in info.get("messages", []):
                add(path, m.get("line"), m.get("identifier"), m.get("message"))
        for e in data.get("errors") or []:
            add("", 0, "phpstan", str(e))
    elif tool == "psalm":
        for m in _json_after(text, "["):
            if m.get("severity") == "error":
                add(m.get("file_path") or m.get("file_name"), m.get("line_from"), m.get("type"), m.get("message"))
    elif tool == "phpmd":
        docs = _json_docs(text)
        if docs:
            for doc in docs:
                for f in doc.get("files") or []:
                    for v in f.get("violations") or []:
                        add(f.get("file"), v.get("beginLine"), v.get("rule"), v.get("description"))
                for e in doc.get("errors") or []:
                    add(e.get("fileName", ""), 0, "phpmd-error", e.get("message"))
        else:
            # The text renderer: `path:line<whitespace>[rule<whitespace>]message`.
            seen = False
            for line in text.splitlines():
                m = re.match(r"^(\S+?\.php):(\d+)\s+(.*)$", line.strip())
                if m:
                    seen = True
                    add(m.group(1), m.group(2), "phpmd", m.group(3))
                elif re.match(r"^- (\S+\.php)", line.strip()):
                    seen = True
                    add("", 0, "phpmd-error", line.strip())
            if not seen and re.search(r"\S", text) and not re.search(r"(?i)no (violations|mess)", text):
                raise ValueError("phpmd output has neither violations nor a clean result")
    elif tool == "eslint":
        for f in _json_after(text, "["):
            for m in f.get("messages", []):
                if m.get("severity") == 2:
                    add(f.get("filePath"), m.get("line"), m.get("ruleId") or "parse", m.get("message"))
    elif tool == "stylelint":
        for f in _json_after(text, "["):
            for w in f.get("warnings", []):
                if w.get("severity", "error") == "error":
                    add(f.get("source"), w.get("line"), w.get("rule"), w.get("text"))
            for w in f.get("parseErrors", []) or []:
                add(f.get("source"), w.get("line"), "parse", w.get("text"))
    else:
        raise ValueError("unknown tool %r" % tool)
    return out


def cmd_lines(a):
    diff = git(a.repo, "diff", "-U0", "--no-color", "--diff-filter=ACMR", a.base, a.head)
    added = hunks_added_lines(diff)
    json.dump({p: to_ranges(s) for p, s in sorted(added.items())}, sys.stdout, separators=(",", ":"))
    return 0


def cmd_classify(a):
    repo = os.path.abspath(a.repo)
    try:
        with open(a.lines) as fh:
            added = from_ranges(json.load(fh))
        text = ""
        if os.path.exists(a.report):
            with open(a.report, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        findings = parse(a.tool, text, a.prefix) if text.strip() or a.tool != "phpmd" else []
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as e:
        if a.rc == 0:
            # The tool exited 0 and wrote no report: it had nothing to examine.
            print("%s: exited 0 with no report to classify (%s)." % (a.tool, e))
            return 0
        print("::error::%s: the report could not be read (%s), so no finding could be classified. This is not a pass." % (a.tool, e))
        return INFRA
    if a.rc not in (None, 0) and not findings:
        print("::error::%s exited %d and its report names no finding, so it failed to run. This is not a pass." % (a.tool, a.rc))
        return INFRA
    new, old = split(findings, added, repo)
    for f in new:
        print("NEW        %s:%s  %s  %s" % (f["file"] or "<no file>", f["line"], f["rule"], f["msg"]))
    for f in old[: a.max_list]:
        print("INHERITED  %s:%s  %s  %s" % (f["file"], f["line"], f["rule"], f["msg"]))
    if len(old) > a.max_list:
        print("INHERITED  ... and %d more" % (len(old) - a.max_list))
    print("%s: %d NEW finding(s) on lines this range changed, %d INHERITED on lines it did not (reported, not counted)." % (a.tool, len(new), len(old)))
    if new:
        print("::error::%s: %d NEW finding(s) on lines this range changed." % (a.tool, len(new)))
    elif old:
        print("::notice::%s: %d inherited finding(s) on untouched lines of the changed files; they do not count." % (a.tool, len(old)))
    return 1 if new else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("lines")
    pl.add_argument("base")
    pl.add_argument("head")
    pl.add_argument("--repo", default=".")
    pc = sub.add_parser("classify")
    pc.add_argument("tool")
    pc.add_argument("report")
    pc.add_argument("--lines", required=True)
    pc.add_argument("--repo", default=".")
    pc.add_argument("--prefix", default="")
    pc.add_argument("--max-list", type=int, default=200)
    pc.add_argument("--rc", type=int, default=None, help="the tool's exit code")
    a = p.parse_args(argv)
    return cmd_lines(a) if a.cmd == "lines" else cmd_classify(a)


if __name__ == "__main__":
    sys.exit(main())
