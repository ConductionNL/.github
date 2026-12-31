#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
"""Tests for gate 124 (check_perf_budget.py): the gate on real app trees, the
injected Newman test, and the per-request time table.

Run: python3 scripts/lib/test_check_perf_budget.py
"""
import contextlib
import datetime as dt
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_perf_budget as perf  # noqa: E402

TODAY = "2026-11-24"
SPEC = (
    "import { test } from '@playwright/test'\n"
    "import { definePerformanceSpec } from '@conduction/nextcloud-vue/testing/performance'\n"
    "definePerformanceSpec(test)\n"
)
CALLER = (
    "jobs:\n  quality:\n    uses: ConductionNL/.github/.github/workflows/quality.yml@main\n"
    "    with:\n      app-name: demo\n      enable-newman: true\n"
)
BUDGET = {
    "app": "demo",
    "pages": [{"name": "Cases", "path": "/index.php/apps/demo/cases"}],
    "exceptions": [
        {"request": "GET /index.php/apps/demo/api/search*", "budgetMs": 250,
         "reason": "Search is unindexed until the index lands", "expires": "2026-12-31"},
    ],
}
COLLECTION = {
    "info": {"name": "demo", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
    "item": [{"name": "List", "request": {"method": "GET", "url": "{{base_url}}/index.php/apps/demo/api/cases"},
              "event": [{"listen": "test", "script": {"exec": ["pm.test('ok', function () {});"]}}]}],
}


def write(root: Path, rel: str, content) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")


def make_app(root: Path, **skip) -> Path:
    write(root, "appinfo/info.xml", "<info><id>demo</id></info>")
    if "budget" not in skip:
        write(root, "tests/performance/budget.json", BUDGET)
    if "spec" not in skip:
        write(root, "tests/e2e/performance.spec.ts", SPEC)
    if "collection" not in skip:
        write(root, "tests/integration/demo.postman_collection.json", COLLECTION)
    if "caller" not in skip:
        write(root, ".github/workflows/code-quality.yml", CALLER)
    return root


def run_check(root: Path) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = perf.check(root)
    return rc, out.getvalue()


class GateTest(unittest.TestCase):
    def setUp(self):
        os.environ["PERF_BUDGET_TODAY"] = TODAY
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("PERF_BUDGET_TODAY", None)

    def test_a_wired_app_passes(self):
        rc, out = run_check(make_app(self.root))
        self.assertEqual(rc, perf.EXIT_PASS, out)
        self.assertIn("checked 1 page(s)", out)
        self.assertIn("1 Postman collection(s) under the request budget", out)

    def test_not_an_app_is_not_applicable(self):
        rc, out = run_check(self.root)
        self.assertEqual(rc, perf.EXIT_NOT_APPLICABLE)
        self.assertIn("not applicable", out)

    def test_a_missing_budget_file_fails(self):
        rc, out = run_check(make_app(self.root, budget=True))
        self.assertEqual(rc, perf.EXIT_FAIL)
        self.assertIn("tests/performance/budget.json is missing", out)

    def test_a_missing_spec_fails(self):
        rc, out = run_check(make_app(self.root, spec=True))
        self.assertEqual(rc, perf.EXIT_FAIL)
        self.assertIn("no Playwright spec", out)

    def test_a_spec_in_node_modules_does_not_count(self):
        make_app(self.root, spec=True)
        write(self.root, "tests/node_modules/x/performance.spec.ts", SPEC)
        rc, _ = run_check(self.root)
        self.assertEqual(rc, perf.EXIT_FAIL)

    def test_newman_switched_off_fails(self):
        make_app(self.root, caller=True)
        write(self.root, ".github/workflows/code-quality.yml", CALLER.replace("true", "false"))
        rc, out = run_check(self.root)
        self.assertEqual(rc, perf.EXIT_FAIL)
        self.assertIn("does not set enable-newman: true", out)

    def test_no_shared_workflow_fails(self):
        rc, out = run_check(make_app(self.root, caller=True))
        self.assertEqual(rc, perf.EXIT_FAIL)
        self.assertIn("no workflow calls the shared quality.yml", out)

    def test_a_direct_newman_run_fails_but_a_comment_does_not(self):
        make_app(self.root)
        write(self.root, ".github/workflows/api.yml", "jobs:\n  a:\n    steps:\n      # newman run is in quality.yml\n")
        self.assertEqual(run_check(self.root)[0], perf.EXIT_PASS)
        write(self.root, ".github/workflows/api.yml", "jobs:\n  a:\n    steps:\n      - run: npx newman run tests/x.json\n")
        rc, out = run_check(self.root)
        self.assertEqual(rc, perf.EXIT_FAIL)
        self.assertIn("runs `newman run` itself", out)

    def test_an_app_without_collections_needs_only_the_page_half(self):
        rc, out = run_check(make_app(self.root, collection=True, caller=True))
        self.assertEqual(rc, perf.EXIT_PASS, out)
        self.assertIn("0 Postman collection(s)", out)

    def test_the_app_id_must_match_info_xml(self):
        make_app(self.root)
        write(self.root, "tests/performance/budget.json", {**BUDGET, "app": "other"})
        rc, out = run_check(self.root)
        self.assertEqual(rc, perf.EXIT_FAIL)
        self.assertIn('appinfo/info.xml declares "demo"', out)


class ExceptionTest(unittest.TestCase):
    now = dt.date(2026, 11, 24)

    def problems(self, **exc):
        entry = {"page": "Cases", "budgetMs": 600, "reason": "The list waits on a slow count", "expires": "2026-12-31"}
        entry.update(exc)
        return perf.validate_budget({**BUDGET, "exceptions": [entry]}, "demo", self.now)

    def test_a_dated_reasoned_exception_is_valid(self):
        self.assertEqual(self.problems(), [])

    def test_an_expired_exception_fails(self):
        self.assertIn("exceptions[0] expired on 2026-11-01", self.problems(expires="2026-11-01")[0])

    def test_an_exception_too_far_ahead_fails(self):
        self.assertIn("more than 92 days ahead", self.problems(expires="2027-06-01")[0])

    def test_an_exception_needs_a_reason_and_one_target(self):
        problems = self.problems(reason="", request="GET /x")
        self.assertIn('exceptions[0] must name exactly one "page" or "request"', problems)
        self.assertIn('exceptions[0] needs a "reason" that says why', problems)

    def test_an_exception_for_an_unknown_page_fails(self):
        self.assertIn('exceptions[0] names page "Nope", which is not in "pages"', self.problems(page="Nope"))


class ChangesNoDataTest(unittest.TestCase):
    """A budget file marks a POST that changes no data, with a reason and nothing else."""
    now = dt.date(2026, 11, 24)

    def problems(self, **entry):
        marked = {"request": "POST /index.php/apps/demo/api/validate", "reason": "Checks a config and stores nothing"}
        marked.update(entry)
        return perf.validate_budget({**BUDGET, "changesNoData": [marked]}, "demo", self.now)

    def test_a_reasoned_marker_is_valid(self):
        self.assertEqual(self.problems(), [])

    def test_a_marker_needs_a_request_and_a_reason(self):
        problems = self.problems(request="", reason="")
        self.assertIn('changesNoData[0] needs a "request"', problems)
        self.assertIn('changesNoData[0] needs a "reason" that says why resending it changes no data', problems)

    def test_a_marker_carries_no_limit_or_expiry(self):
        self.assertIn("a slower limit belongs in \"exceptions\"", self.problems(budgetMs=600)[0])

    def test_a_marker_on_a_read_is_refused(self):
        self.assertIn("names a GET, which is measured again already", self.problems(request="GET /x")[0])

    def test_inject_reads_the_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            budget = Path(tmp) / "budget.json"
            marked = {"request": "POST /api/x", "reason": "Checks a config and stores nothing"}
            budget.write_text(json.dumps({**BUDGET, "changesNoData": [marked]}), encoding="utf-8")
            self.assertEqual(perf._load_changes_no_data(str(budget)), [marked])
        self.assertEqual(perf._load_changes_no_data(None), [])


class ChangesDataTest(unittest.TestCase):
    """A budget file marks a read whose resend changes data, with a reason and nothing else."""
    now = dt.date(2026, 11, 24)

    def problems(self, **entry):
        marked = {"request": "GET /index.php/apps/demo/api/endpoint/*", "reason": "A gateway call is logged and paced"}
        marked.update(entry)
        return perf.validate_budget({**BUDGET, "changesData": [marked]}, "demo", self.now)

    def test_a_reasoned_marker_is_valid(self):
        self.assertEqual(self.problems(), [])

    def test_a_marker_needs_a_request_and_a_reason(self):
        problems = self.problems(request="", reason="")
        self.assertIn('changesData[0] needs a "request"', problems)
        self.assertIn('changesData[0] needs a "reason" that says why resending it changes data', problems)

    def test_a_marker_carries_no_limit_or_expiry(self):
        self.assertIn("a slower limit belongs in \"exceptions\"", self.problems(expires="2027-01-01")[0])

    def test_a_marker_on_a_write_is_refused(self):
        self.assertIn("names a POST, which keeps its single reading already", self.problems(request="POST /x")[0])

    def test_inject_reads_the_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            budget = Path(tmp) / "budget.json"
            marked = {"request": "GET /api/x", "reason": "A gateway call is logged and paced"}
            budget.write_text(json.dumps({**BUDGET, "changesData": [marked]}), encoding="utf-8")
            self.assertEqual(perf._load_changes_data(str(budget)), [marked])
            self.assertEqual(perf._load_changes_no_data(str(budget)), [])
        self.assertEqual(perf._load_changes_data(None), [])


class InjectTest(unittest.TestCase):
    def test_inject_adds_one_budget_test_and_keeps_the_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "c.json", Path(tmp) / "out" / "c.json"
            src.write_text(json.dumps(COLLECTION), encoding="utf-8")
            exc = BUDGET["exceptions"]
            perf.inject(src, out, 300, exc)
            perf.inject(out, out, 300, exc)
            data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(data["item"], COLLECTION["item"])
        budget_events = [e for e in data["event"] if e["script"].get("id") == "adr-124-budget"]
        self.assertEqual(len(budget_events), 1)
        script = "\n".join(budget_events[0]["script"]["exec"])
        self.assertIn("var budget = 300;", script)
        # 250 ms at target scale is 750 ms at the CI ceiling.
        self.assertIn('"limit": 750', script)

    def test_a_method_and_path_pattern_matches_paths_and_a_name_matches_exactly(self):
        rule = perf.request_matcher("GET /index.php/apps/demo/api/search*")
        self.assertEqual(rule["method"], "GET")
        import re
        self.assertTrue(re.match(rule["path"], "/index.php/apps/demo/api/search/objects"))
        self.assertFalse(re.match(rule["path"], "/index.php/apps/demo/api/cases"))
        # The pattern runs in Newman's JavaScript sandbox, which has no inline flags.
        self.assertNotIn("(?", rule["path"])
        self.assertEqual(perf.request_matcher("List cases"), {"name": "List cases"})

    def test_expired_request_exceptions_are_not_applied(self):
        with tempfile.TemporaryDirectory() as tmp:
            budget = Path(tmp) / "budget.json"
            stale = {**BUDGET["exceptions"][0], "expires": "2026-01-01"}
            budget.write_text(json.dumps({**BUDGET, "exceptions": [stale]}), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                live = perf._load_exceptions(str(budget), dt.date(2026, 11, 24))
        self.assertEqual(live, [])
        self.assertIn("expired on 2026-01-01", out.getvalue())


# Runs the injected budget script against a fake `pm`: the request as sent, a
# first reading, and the reading a resend would get. Prints what happened.
PM_HARNESS = r"""
const input = JSON.parse(process.argv[1]);
const out = { tests: [], sent: [], jar: [] };
function expect(value, message) {
    const fail = (ok) => { if (!ok) { throw new Error(message + ' (' + value + ')'); } };
    return { to: { be: { at: { most: (n) => fail(value <= n) } }, not: { equal: (x) => fail(value !== x) } } };
}
let cookies = input.cookies.slice();
const pm = {
    info: { requestName: 'req' },
    request: {
        method: input.method,
        url: { getPath: () => '/api/x', toString: () => 'http://h/api/x' },
        clone: () => ({ method: input.method, auth: { type: 'basic' } }),
    },
    response: { responseTime: input.first, code: input.code },
    test: (name, fn) => {
        try { fn(); out.tests.push({ name, passed: true }); }
        catch (e) { out.tests.push({ name, passed: false, message: e.message }); }
    },
    expect,
    sendRequest: (req, cb) => { out.sent.push({ auth: req.auth === undefined ? null : req.auth, cookies: cookies.length }); cb(null, { responseTime: input.second }); },
    cookies: { jar: () => ({
        getAll: (url, cb) => { const kept = cookies.slice(); cb(null, { all: () => kept }); },
        clear: (url, cb) => { out.jar.push('clear'); cookies = []; cb(null); },
        set: (url, c, cb) => { out.jar.push(c); cookies.push(c); cb(null); },
    }) },
};
new Function('pm', input.script)(pm);
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "the budget script runs in Newman's JavaScript sandbox; node runs it here")
class MeasureAgainTest(unittest.TestCase):
    """A request over its limit is measured again; it fails only when both readings are over."""

    def run_script(self, method="GET", code=200, first=120, second=50, cookies=(), changes_no_data=(), changes_data=()):
        script = "\n".join(perf.build_test_script(300, [], list(changes_no_data), list(changes_data)))
        arg = json.dumps({"script": script, "method": method, "code": code, "first": first,
                          "second": second, "cookies": list(cookies)})
        done = subprocess.run(["node", "-e", PM_HARNESS, arg], capture_output=True, text=True, check=True)
        return json.loads(done.stdout)

    def test_a_request_within_its_limit_is_measured_once(self):
        out = self.run_script(first=120)
        self.assertEqual(out["sent"], [])
        self.assertEqual(out["tests"], [{"name": "[budget] GET /api/x answers within 300 ms", "passed": True}])

    def test_a_read_over_its_limit_passes_when_the_second_reading_is_within_it(self):
        out = self.run_script(first=420, second=90)
        self.assertEqual(len(out["sent"]), 1)
        self.assertIsNone(out["sent"][0]["auth"], "the Authorization header is already in the request as sent")
        self.assertEqual(out["tests"], [{
            "name": "[budget] GET /api/x answers within 300 ms, first 420 ms, measured again 90 ms", "passed": True}])

    def test_a_read_fails_only_when_both_readings_are_over_and_names_both(self):
        out = self.run_script(first=420, second=380)
        [result] = out["tests"]
        self.assertFalse(result["passed"])
        self.assertIn("first 420 ms, measured again 380 ms", result["name"])
        self.assertIn("req took 420 ms, and 380 ms measured again", result["message"])

    def test_a_write_that_changed_data_is_not_sent_twice(self):
        for method, code in (("POST", 201), ("DELETE", 204), ("PATCH", 200), ("POST", 500), ("PUT", 500)):
            with self.subTest(method=method, code=code):
                out = self.run_script(method=method, code=code, first=420, second=10)
                self.assertEqual(out["sent"], [])
                [result] = out["tests"]
                self.assertFalse(result["passed"])
                self.assertIn(f"one reading: 420 ms (a {method} that answered {code} is not sent twice)", result["name"])

    def test_a_post_marked_as_changing_no_data_is_measured_again(self):
        marked = [{"request": "POST /api/*", "reason": "Checks a config and stores nothing"}]
        for code, second, passed in ((200, 90, True), (201, 90, True), (200, 380, False)):
            with self.subTest(code=code, second=second):
                out = self.run_script(method="POST", code=code, first=420, second=second, changes_no_data=marked)
                self.assertEqual(len(out["sent"]), 1)
                [result] = out["tests"]
                self.assertEqual(result["passed"], passed)
                self.assertIn(f"first 420 ms, measured again {second} ms", result["name"])

    def test_an_unmarked_post_keeps_one_reading(self):
        other = [{"request": "POST /api/other", "reason": "Checks a config and stores nothing"}]
        for marked in ((), other, [{"request": "DELETE /api/x", "reason": "Not this method at all"}]):
            with self.subTest(marked=marked):
                out = self.run_script(method="POST", code=200, first=420, second=10, changes_no_data=marked)
                self.assertEqual(out["sent"], [])
                self.assertIn("one reading: 420 ms (a POST that answered 200 is not sent twice)", out["tests"][0]["name"])

    def test_a_read_marked_as_changing_data_keeps_one_reading(self):
        marked = [{"request": "GET /api/*", "reason": "A gateway call is logged and paced"}]
        for code in (200, 404, 429):
            with self.subTest(code=code):
                out = self.run_script(method="GET", code=code, first=420, second=10, changes_data=marked)
                self.assertEqual(out["sent"], [])
                [result] = out["tests"]
                self.assertFalse(result["passed"])
                self.assertIn("one reading: 420 ms (resending this GET changes data)", result["name"])

    def test_a_marked_read_within_its_limit_passes(self):
        marked = [{"request": "GET /api/*", "reason": "A gateway call is logged and paced"}]
        out = self.run_script(method="GET", first=120, changes_data=marked)
        self.assertEqual(out["sent"], [])
        self.assertEqual(out["tests"], [{"name": "[budget] GET /api/x answers within 300 ms", "passed": True}])

    def test_a_put_that_succeeded_is_measured_again(self):
        for code, second, passed in ((200, 90, True), (204, 90, True), (200, 380, False)):
            with self.subTest(code=code, second=second):
                out = self.run_script(method="PUT", code=code, first=420, second=second)
                self.assertEqual(len(out["sent"]), 1)
                [result] = out["tests"]
                self.assertEqual(result["passed"], passed)
                self.assertIn(f"first 420 ms, measured again {second} ms", result["name"])

    def test_a_refused_write_is_measured_again_except_401_and_429(self):
        for code in (400, 403, 404, 409):
            with self.subTest(code=code):
                out = self.run_script(method="DELETE", code=code, first=420, second=10)
                self.assertEqual(len(out["sent"]), 1)
                self.assertTrue(out["tests"][0]["passed"])
        for code in (401, 429):
            with self.subTest(code=code):
                out = self.run_script(method="POST", code=code, first=420, second=10)
                self.assertEqual(out["sent"], [])
                self.assertFalse(out["tests"][0]["passed"])

    def test_the_resend_rides_no_jar_cookie_and_the_jar_is_put_back(self):
        session = {"name": "oc_session", "value": "abc", "domain": "h", "path": "/", "maxAge": 0, "expires": None}
        out = self.run_script(first=420, second=10, cookies=[session])
        self.assertEqual(out["sent"][0]["cookies"], 0, "the jar is empty while the request is resent")
        restored = [op for op in out["jar"] if op != "clear"]
        self.assertEqual(len(restored), 1)
        self.assertEqual((restored[0]["name"], restored[0]["value"]), ("oc_session", "abc"))
        # A session cookie set back with maxAge 0 expires at once; with expires null it breaks the jar.
        self.assertNotIn("maxAge", restored[0])
        self.assertNotIn("expires", restored[0])


class ReportTest(unittest.TestCase):
    def test_the_table_lists_every_request_slowest_first_when_one_is_over(self):
        export = {"run": {"executions": [
            {"item": {"name": "fast"}, "request": {"method": "GET", "url": {"path": ["api", "a"]}},
             "response": {"code": 200, "responseTime": 40},
             "assertions": [{"assertion": "[budget] GET /api/a answers within 300 ms"}]},
            {"item": {"name": "slow"}, "request": {"method": "POST", "url": {"path": ["api", "b"]}},
             "response": {"code": 201, "responseTime": 812},
             "assertions": [{"assertion": "[budget] POST /api/b answers within 300 ms", "error": {"message": "x"}}]},
        ]}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "1.json"
            path.write_text(json.dumps(export), encoding="utf-8")
            summary = Path(tmp) / "summary.md"
            os.environ["GITHUB_STEP_SUMMARY"] = str(summary)
            try:
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    rc = perf.report([path], 300)
            finally:
                os.environ.pop("GITHUB_STEP_SUMMARY", None)
            text = out.getvalue()
            self.assertEqual(rc, 0)
            self.assertIn("2 request(s) timed against 300 ms; 1 over budget", text)
            self.assertLess(text.index("| 812 | OVER | 201 | POST /api/b | slow |"), text.index("| 40 | ok |"))
            self.assertIn("1 of 2 request(s) over 300 ms", summary.read_text(encoding="utf-8"))

    def test_the_table_shows_the_second_reading_of_a_re_measured_request(self):
        # As Newman exports a resend: the execution twice under one id, with
        # the resend's response time in place of the first.
        again_ok = {"id": "e1", "item": {"name": "again ok"}, "request": {"method": "GET", "url": {"path": ["api", "a"]}},
                    "response": {"code": 200, "responseTime": 90},
                    "assertions": [{"assertion": "[budget] GET /api/a answers within 300 ms, first 420 ms, measured again 90 ms"}]}
        both_over = {"id": "e2", "item": {"name": "both over"}, "request": {"method": "GET", "url": {"path": ["api", "b"]}},
                     "response": {"code": 200, "responseTime": 330},
                     "assertions": [{"assertion": "[budget] GET /api/b answers within 300 ms, first 510 ms, measured again 330 ms",
                                     "error": {"message": "x"}}]}
        export = {"run": {"executions": [again_ok, again_ok, both_over, both_over]}}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "1.json"
            path.write_text(json.dumps(export), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                perf.report([path], 300)
        text = out.getvalue()
        self.assertIn("2 request(s) timed against 300 ms; 1 over budget", text)
        self.assertIn("| 510 | OVER (measured again: 330 ms) | 200 | GET /api/b | both over |", text)
        self.assertIn("| 420 | ok (measured again: 90 ms) | 200 | GET /api/a | again ok |", text)


if __name__ == "__main__":
    unittest.main()
