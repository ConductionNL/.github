#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""Gate 126: pr-size.

A pull request changes at most 1,000 hand-written lines (additions plus
deletions). Ruben, 30 Dec 2026: "As a rule we should not have PRs (including
promotions) of more than 1000 lines, it makes them very hard to review".

Counted: the three-dot diff of HEAD against the base. Not counted: the paths in
pr-size-exclusions.txt (lock files, generated files, quality baselines,
snapshots, build output), the same list promo-cut.py uses.

Passes without counting against the limit:
  * a promotion snapshot (head branch feature/promote/*), because promo-cut.py
    keeps it within the limit;
  * a PR created before the cutoff 2026-12-30T20:00:00Z (grandfathered); the
    size is printed as information.

Usage: check_pr_size.py [repo-dir]
Environment:
  HYDRA_GATE_BASE_REF         base to diff against (required)
  HYDRA_GATE_PR_CREATED_AT    ISO time the PR was opened (unset: not grandfathered)
  HYDRA_GATE_HEAD_REF         head branch name (default: current branch)
  HYDRA_GATE_PR_SIZE_LIMIT    limit override (default 1000)
Exit: 0 within the limit or exempt, 1 above the limit, 4 not applicable (no base).
The last line is always `checked N hand-written line(s) in M file(s)` so the
runner can tell a finished run from a crash.
"""
import fnmatch
import os
import subprocess
import sys
from datetime import datetime, timezone

CUTOFF = datetime(2026, 12, 30, 20, 0, 0, tzinfo=timezone.utc)
EXCLUSIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pr-size-exclusions.txt")


def load_globs(path=EXCLUSIONS):
    globs = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line and not line.startswith("#"):
                globs.append(line)
    return globs


def is_excluded(path, globs):
    parts = path.split("/")
    for glob in globs:
        if glob.endswith("/"):
            if glob[:-1] in parts[:-1]:
                return True
        elif fnmatch.fnmatch(path, glob) or fnmatch.fnmatch(parts[-1], glob):
            return True
    return False


def parse_numstat(text, globs):
    """Return [(lines, path)] for the counted files, largest first."""
    rows = []
    for line in text.splitlines():
        fields = line.split("\t")
        if len(fields) != 3 or fields[0] == "-":
            continue  # binary files carry no line count
        path = fields[2]
        if "=>" in path:  # a rename prints `old => new` or `dir/{old => new}/f`
            path = path.replace("{", "").replace("}", "")
            path = path.split(" => ")[-1].replace("//", "/")
        if is_excluded(path, globs):
            continue
        rows.append((int(fields[0]) + int(fields[1]), path))
    return sorted(rows, key=lambda row: (-row[0], row[1]))


def parse_time(value):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def head_branch(repo):
    forced = os.environ.get("HYDRA_GATE_HEAD_REF", "")
    if forced:
        return forced
    out = subprocess.run(["git", "-C", repo, "rev-parse", "--abbrev-ref", "HEAD"],
                         capture_output=True, text=True)
    return out.stdout.strip()


def main(argv):
    repo = argv[1] if len(argv) > 1 else "."
    base = os.environ.get("HYDRA_GATE_BASE_REF", "")
    if not base:
        print("no base ref, so there is no diff to count")
        print("checked 0 hand-written line(s) in 0 file(s)")
        return 4
    limit = int(os.environ.get("HYDRA_GATE_PR_SIZE_LIMIT", "1000"))
    diff = subprocess.run(["git", "-C", repo, "diff", "--numstat", base + "...HEAD"],
                          capture_output=True, text=True)
    if diff.returncode != 0:
        print("git diff failed: " + diff.stderr.strip()[:200])
        return 2
    rows = parse_numstat(diff.stdout, load_globs())
    total = sum(count for count, _ in rows)
    print("changed hand-written lines: %d (limit %d)" % (total, limit))
    exempt = ""
    if head_branch(repo).startswith("feature/promote/"):
        exempt = "a promotion snapshot, cut to fit by promo-cut.py"
    created = parse_time(os.environ.get("HYDRA_GATE_PR_CREATED_AT", ""))
    if not exempt and created is not None and created < CUTOFF:
        exempt = "opened before 2026-12-30T20:00:00Z, so grandfathered"
    if total > limit and not exempt:
        print("FAIL the diff changes %d hand-written lines, above %d. Five largest files:" % (total, limit))
        for count, path in rows[:5]:
            print("  %6d  %s" % (count, path))
        print("Split it into PRs that are each a reviewable step.")
        print("checked %d hand-written line(s) in %d file(s)" % (total, len(rows)))
        return 1
    if total > limit:
        print("INFO above the limit, not failed: " + exempt)
    print("checked %d hand-written line(s) in %d file(s)" % (total, len(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
