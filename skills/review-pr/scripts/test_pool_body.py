"""Tests for pool-body.py: python3 -m unittest discover -s skills/review-pr/scripts -p 'test_*.py'"""
import importlib.util
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

spec = importlib.util.spec_from_file_location("pool_body", os.path.join(os.path.dirname(__file__), "pool-body.py"))
pb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pb)

HEAD = "a" * 40
FIX = "b" * 40
BASE = "d" * 40


def fake_api(files, runs, required=("gates",), created="2027-01-01T10:00:00Z", head_ref="feature/1/x", base="main",
             base_runs=None):
    pr = {"head": {"sha": HEAD, "ref": head_ref}, "base": {"ref": base, "repo": {"full_name": "ConductionNL/x"}},
          "created_at": created}

    def gh(path):
        if path.endswith("/pulls/7"):
            return pr
        if "/files" in path:
            return files
        if "/rules/branches/" in path:
            return [{"type": "required_status_checks",
                     "parameters": {"required_status_checks": [{"context": c} for c in required]}}]
        if "/branches/" in path:
            if base_runs is None:
                raise RuntimeError("HTTP 403")
            return {"commit": {"sha": BASE}}
        if f"/commits/{BASE}/check-runs" in path:
            return {"check_runs": base_runs}
        if "/check-runs" in path:
            return {"check_runs": runs}
        if path.endswith("/status"):
            return {"statuses": []}
        if "/commits" in path:
            return [{"sha": HEAD}, {"sha": FIX}]
        raise AssertionError(path)
    return gh


def run_(name, conclusion="success", status="completed"):
    return {"name": name, "status": status, "conclusion": conclusion, "started_at": "2027-01-01T10:00:00Z"}


FACTS = {"summary": "Adds a null check to the export service.", "strictness": "Standard", "gates": "ci",
         "spec": "story ConductionNL/x#1",
         "files": [{"path": "lib/A.php", "read": "full"}], "findings": []}
FILES = [{"filename": "lib/A.php", "additions": 10, "deletions": 2},
         {"filename": "composer.lock", "additions": 400, "deletions": 300}]


class PoolBody(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = pb.gh

    def tearDown(self):
        pb.gh = self.saved
        self.tmp.cleanup()

    def go(self, facts, files=FILES, runs=(run_("gates"),), extra=(), **api):
        pb.gh = fake_api(list(files), list(runs), **api)
        path = os.path.join(self.tmp.name, "facts.json")
        with open(path, "w") as f:
            json.dump(facts, f)
        out = os.path.join(self.tmp.name, "out")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = pb.main(["--ref", "ConductionNL/x#7", "--head", HEAD[:12], "--facts", path, "--out", out,
                            "--version", "abc1234", *extra])
        result, body = None, ""
        if code == 0:
            with open(os.path.join(out, "result.json")) as f:
                result = json.load(f)
            for name in ("body.md", "hold.md"):
                if os.path.exists(os.path.join(out, name)):
                    with open(os.path.join(out, name)) as f:
                        body = f.read()
        return code, buf.getvalue(), result, body

    def test_clean_small_pr_approves_with_marker_and_lists_what_was_read(self):
        code, _, result, body = self.go(FACTS)
        self.assertEqual(code, 0)
        self.assertEqual(result["verdict"], "APPROVE")
        self.assertIn("Full diff of 1 file(s): `lib/A.php`", body)
        self.assertIn("Left out by rule", body)
        self.assertIn("- green: `gates`", body)
        self.assertTrue(body.rstrip().endswith("review-pr abc1234: strictness Standard, 0 findings inline, gates ci"))
        self.assertEqual(result["hand_lines"], 12)

    def test_unread_hand_written_file_never_approves(self):
        files = FILES + [{"filename": "lib/B.php", "additions": 50, "deletions": 0}]
        code, _, result, body = self.go(FACTS, files=files)
        self.assertEqual(result["verdict"], "HOLD")
        self.assertFalse(result["post"])
        self.assertIn("Not opened in this session: `lib/B.php`", body)

    def test_partial_read_over_the_split_size_asks_for_a_split(self):
        files = FILES + [{"filename": "lib/Big.php", "additions": 1500, "deletions": 0}]
        facts = dict(FACTS, files=[{"path": "lib/A.php", "read": "full"},
                                   {"path": "lib/Big.php", "read": "partial", "hunks": ["@@ -1,0 +1,400 @@"],
                                    "reason": "time ran out at line 400"}])
        code, _, result, body = self.go(facts, files=files)
        self.assertEqual(result["verdict"], "CHANGES")
        self.assertIn("split", result["reason"])
        self.assertIn("Part of `lib/Big.php`: hunks @@ -1,0 +1,400 @@ only (time ran out at line 400)", body)

    def test_old_pr_read_partly_becomes_progress_without_marker(self):
        files = FILES + [{"filename": "lib/B.php", "additions": 50, "deletions": 0}]
        code, _, result, body = self.go(FACTS, files=files, created="2026-12-20T10:00:00Z")
        self.assertEqual(result["verdict"], "PROGRESS")
        self.assertTrue(body.startswith("Review progress (head aaaaaaaaaaaa)"))
        self.assertNotIn("review-pr abc1234", body)

    def test_snapshot_promotion_accepts_promo_check_and_approves(self):
        promo = os.path.join(self.tmp.name, "promo.txt")
        with open(promo, "w") as f:
            f.write("ConductionNL/x#7: 2 merged PRs into feature/refactoring: #1 #2\n")
        files = FILES + [{"filename": "lib/B.php", "additions": 50, "deletions": 0}]
        facts = dict(FACTS, strictness="Quick")
        code, out, result, body = self.go(facts, files=files, extra=("--promo-check", promo),
                                          head_ref="feature/promote/refactoring-20270102-0740")
        self.assertEqual(code, 0, out)
        self.assertEqual(result["verdict"], "APPROVE")
        self.assertIn("promo-check", body)

    def test_promo_check_on_a_feature_branch_is_refused(self):
        promo = os.path.join(self.tmp.name, "promo.txt")
        with open(promo, "w") as f:
            f.write("ConductionNL/x#7: 1 merged PR\n")
        code, out, _, _ = self.go(FACTS, extra=("--promo-check", promo), head_ref="feature/promote/other-20270102-0740")
        self.assertEqual(code, 2)
        self.assertIn("promotion PRs only", out)

    def test_red_required_check_holds_instead_of_approving(self):
        code, _, result, _ = self.go(dict(FACTS, gates="ran"), runs=[run_("gates", "timed_out")])
        self.assertEqual(result["verdict"], "HOLD")
        self.assertIn("gates", result["reason"])

    def test_red_check_also_red_on_the_base_head_approves_and_shows_the_source(self):
        code, _, result, body = self.go(dict(FACTS, gates="ran"), runs=[run_("gates", "failure")],
                                        base_runs=[run_("gates", "failure")])
        self.assertEqual(result["verdict"], "APPROVE")
        self.assertEqual(result["inherited_red"], ["gates"])
        self.assertEqual(result["base_head"], BASE)
        self.assertIn(f"`gates` on the base head `main` {BASE[:12]}: red (conclusion `failure`, "
                      f"GET repos/ConductionNL/x/commits/{BASE}/check-runs)", body)
        self.assertIn("red on the base head too", body)

    def test_red_check_green_on_the_base_head_holds(self):
        code, _, result, body = self.go(dict(FACTS, gates="ran"), runs=[run_("gates", "failure")],
                                        base_runs=[run_("gates", "success")])
        self.assertEqual(result["verdict"], "HOLD")
        self.assertIn("not red on the base head", result["reason"])
        self.assertIn(f"`gates` on the base head `main` {BASE[:12]}: green", body)

    def test_red_check_with_an_unreadable_base_holds(self):
        code, _, result, body = self.go(dict(FACTS, gates="ran"), runs=[run_("gates", "failure")])
        self.assertEqual(result["verdict"], "HOLD")
        self.assertIn("could not be read", result["reason"])
        self.assertIn("could not be read (HTTP 403)", body)

    def test_red_check_missing_on_the_base_head_holds(self):
        code, _, result, _ = self.go(dict(FACTS, gates="ran"), runs=[run_("gates", "failure")], base_runs=[])
        self.assertEqual(result["verdict"], "HOLD")

    def test_red_check_with_a_blocker_is_changes(self):
        facts = dict(FACTS, gates="ran", findings=[{"severity": "🔴", "text": "Null dereference in export()."}])
        code, _, result, _ = self.go(facts, runs=[run_("gates", "failure")])
        self.assertEqual(result["verdict"], "CHANGES")

    def test_gates_ci_is_refused_when_a_check_is_not_green(self):
        code, out, _, _ = self.go(FACTS, runs=[run_("gates", None, "in_progress")])
        self.assertEqual(code, 2)
        self.assertIn("gates ci needs every required check green", out)

    def test_global_claims_are_refused(self):
        for text in ("I reviewed the whole diff.", "All good.", "Main is unchanged since the PR.",
                     "Read all changed files.", "LGTM"):
            code, out, _, _ = self.go(dict(FACTS, summary=text))
            self.assertEqual(code, 2, text)
            self.assertIn("summary", out)

    def test_base_fact_with_source_is_rendered(self):
        facts = dict(FACTS, base_facts=[{"text": "lib/A.php differs from main in one hunk",
                                         "source": "gh api repos/ConductionNL/x/compare/main...aaaaaaa"}])
        code, _, result, body = self.go(facts)
        self.assertEqual(code, 0)
        self.assertIn("Measured on the base: lib/A.php differs", body)

    def test_a_file_the_pr_does_not_change_is_refused(self):
        facts = dict(FACTS, files=[{"path": "lib/A.php", "read": "full"}, {"path": "lib/Other.php", "read": "full"}])
        code, out, _, _ = self.go(facts)
        self.assertEqual(code, 2)
        self.assertIn("lib/Other.php is not a file this PR changes", out)

    def test_fixed_lists_verified_commits(self):
        facts = dict(FACTS, findings=[{"severity": "🔴", "text": "Missing test for export().", "fixed_by": FIX[:8]}])
        code, _, result, body = self.go(facts, extra=("--fixed", FIX[:8]))
        self.assertEqual(result["verdict"], "FIXED")
        self.assertIn("Fixed in bbbbbbbbbbbb.", body)
        code, out, _, _ = self.go(facts, extra=("--fixed", "c" * 8))
        self.assertEqual(code, 2)
        self.assertIn("not a commit of this PR", out)

    def test_stale_head_stops(self):
        pb.gh = fake_api(FILES, [run_("gates")])
        path = os.path.join(self.tmp.name, "f.json")
        with open(path, "w") as f:
            json.dump(FACTS, f)
        with redirect_stdout(io.StringIO()):
            code = pb.main(["--ref", "ConductionNL/x#7", "--head", "ffff", "--facts", path, "--out", self.tmp.name,
                            "--version", "v"])
        self.assertEqual(code, 4)


if __name__ == "__main__":
    unittest.main()
