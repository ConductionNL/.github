#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Unit tests for check-issue-keywords.py (keyword variants, cross-repo refs, own vs other)."""
import importlib.util, sys

spec = importlib.util.spec_from_file_location("cik", __file__.replace("test-check-issue-keywords", "check-issue-keywords"))
cik = importlib.util.module_from_spec(spec); spec.loader.exec_module(cik)
cik.fleet_authors = lambda: set()  # no network in the tests; the fleet is passed where a test needs it

fails = 0
def eq(name, got, want):
    global fails
    if got != want:
        fails += 1
        print(f"FAIL {name}: got {got!r}, want {want!r}")

for kw in ["close", "closes", "closed", "fix", "fixes", "fixed", "resolve", "resolves", "resolved",
           "Closes", "FIXES", "Resolved", "fixes:"]:
    eq(f"keyword {kw}", cik.find_refs(f"{kw} #12"), ["#12"])
eq("cross-repo", cik.find_refs("Fixes ConductionNL/thematiq#3545"), ["ConductionNL/thematiq#3545"])
eq("refs is fine", cik.find_refs("Refs #12 and see #13"), [])
eq("prefix word", cik.find_refs("prefixes #12"), [])
eq("several", cik.find_refs("Fixes #1, closes #2"), ["#1", "#2"])

authors = {"#1": "ruben", "#2": "robert", "o/r#3": "dependabot[bot]", "o/r#4": "robert"}
look = lambda ref, repo: authors.get(ref)
eq("own issue passes", cik.check(["Closes #1"], "ruben", "o/r", look), [])
eq("other issue fails", cik.check(["Fixes #2"], "ruben", "o/r", look),
   ["Use Refs #2: #2 was opened by robert; they close it."])
eq("bot issue passes", cik.check(["Closes o/r#3"], "ruben", "o/r", look), [])
eq("cross-repo other fails", len(cik.check(["resolved o/r#4"], "ruben", "o/r", look)), 1)
eq("commit message fails", len(cik.check(["body", "fix: thing\n\nFixes #2"], "ruben", "o/r", look)), 1)
eq("unknown issue passes", cik.check(["Closes #99"], "ruben", "o/r", look), [])
eq("duplicate reported once", len(cik.check(["Fixes #2", "fixes #2"], "ruben", "o/r", look)), 1)
eq("Refs only passes", cik.check(["Refs #2"], "ruben", "o/r", look), [])
fleet = {"ruben", "algorithm-conduction"}
eq("fleet story closed by another fleet account passes",
   cik.check(["Closes #5"], "ruben", "o/r", lambda ref, repo: "Algorithm-Conduction", fleet), [])
eq("reporter issue still fails for a fleet author", len(cik.check(["Fixes #2"], "ruben", "o/r", look, fleet)), 1)
eq("fleet story by an outside author fails",
   len(cik.check(["Closes #5"], "robert", "o/r", lambda ref, repo: "algorithm-conduction", fleet)), 1)
eq("no fleet list means no fleet exemption",
   len(cik.check(["Closes #5"], "ruben", "o/r", lambda ref, repo: "algorithm-conduction", set())), 1)
if fails:
    sys.exit(1)
print("ok")
