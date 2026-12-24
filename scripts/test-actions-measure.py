"""actions-measure.py counts the organisation's Actions runs and estimates runner time.

These cases cover the arithmetic the daily report rests on: the sample
spread, the per-bucket estimate, a run that never started counting as zero,
the queue wait of a release run, the cancelled share, and the split of a
window whose query hits the API's 1000-run cap.

Usage:
  python3 scripts/test-actions-measure.py
  python3 scripts/test-actions-measure.py --positive-control

`--positive-control` makes the estimate ignore each bucket's run count and
requires the suite to go red. A suite that cannot fail is not evidence.
"""
import datetime as dt
import importlib.util
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("actions_measure", HERE / "actions-measure.py")
am = importlib.util.module_from_spec(spec)
spec.loader.exec_module(am)

BREAK = "--positive-control" in sys.argv
if BREAK:
    sys.argv.remove("--positive-control")

    def broken(buckets, job_seconds):
        flat = {(name, out): runs[:1] for (name, out), runs in buckets.items()}
        return real_estimate(flat, job_seconds)

    real_estimate = am.estimate_minutes
    am.estimate_minutes = broken

UTC = dt.timezone.utc


def run(i, name="Code Quality", conclusion="success", repo="a", event="push", created="2026-12-17T05:00:00Z"):
    return {"id": i, "name": name, "conclusion": conclusion, "status": "completed", "repo": repo,
            "event": event, "created_at": created}


class Arithmetic(unittest.TestCase):
    def test_sample_takes_first_last_and_spread(self):
        runs = list(range(100))
        self.assertEqual(am.pick_sample(runs, 10)[0], 0)
        self.assertEqual(am.pick_sample(runs, 10)[-1], 99)
        self.assertEqual(len(set(am.pick_sample(runs, 10))), 10)
        self.assertEqual(am.pick_sample(runs[:4], 10), [0, 1, 2, 3])

    def test_estimate_is_sample_mean_times_bucket_count(self):
        runs = [run(i) for i in range(20)]
        seconds = {0: 600, 1: 1200}  # two sampled runs, mean 900 s
        est = am.estimate_minutes({("Code Quality", "success"): runs}, seconds)
        self.assertAlmostEqual(est["Code Quality"]["minutes"], 900 * 20 / 60)
        self.assertEqual(est["Code Quality"]["sampled_runs"], 2)

    def test_bucket_without_sample_is_unknown_not_zero(self):
        est = am.estimate_minutes({("Release", "queued"): [run(1, "Release", None)]}, {})
        self.assertEqual(est["Release"]["minutes"], 0)
        self.assertEqual(est["Release"]["unknown_runs"], 1)

    def test_run_that_never_started_uses_no_runner_time(self):
        self.assertEqual(am.run_seconds([]), 0)
        self.assertEqual(am.run_seconds([{"started_at": None, "completed_at": "2026-12-17T05:00:00Z"}]), 0)
        self.assertEqual(am.run_seconds([
            {"started_at": "2026-12-17T05:00:00Z", "completed_at": "2026-12-17T05:10:00Z"},
            {"started_at": "2026-12-17T05:00:00Z", "completed_at": "2026-12-17T05:05:00Z"},
        ]), 900)

    def test_queue_wait_is_creation_to_first_job_start(self):
        jobs = [{"started_at": "2026-12-17T05:07:00Z"}, {"started_at": "2026-12-17T05:03:00Z"}]
        self.assertEqual(am.queue_wait(run(1, created="2026-12-17T05:00:00Z"), jobs), 180)
        self.assertIsNone(am.queue_wait(run(1), [{"started_at": None}]))

    def test_cancelled_share_and_outcomes(self):
        runs = [run(1), run(2, conclusion="cancelled"), run(3, conclusion="cancelled"), run(4, conclusion=None)]
        runs[3]["status"] = "queued"
        per, totals = am.aggregate(runs, dt.datetime(2026, 12, 17, 6, tzinfo=UTC))
        self.assertEqual(totals["outcomes"]["queued"], 1)
        self.assertAlmostEqual(am.cancelled_share(totals["outcomes"]), 0.5)
        self.assertEqual(per["Code Quality"]["runs"], 4)

    def test_window_over_the_cap_is_split(self):
        calls = []

        class Fake:
            truncated = False

            def pages(self, path, key, params=None, limit=100):
                calls.append(params["created"])
                n = am.RUNS_QUERY_CAP if len(calls) == 1 else 3
                return iter([{"id": i} for i in range(n)])

        since = dt.datetime(2026, 12, 16, 5, tzinfo=UTC)
        until = dt.datetime(2026, 12, 17, 5, tzinfo=UTC)
        runs = am.list_runs(Fake(), "o", "r", since, until)
        self.assertEqual(len(calls), 3)
        self.assertEqual(len(runs), 6)
        self.assertTrue(calls[1].endswith("2026-12-16T17:00:00Z"))

    def test_report_totals_add_up(self):
        runs = [run(i) for i in range(4)] + [run(9, name="Release", conclusion="success")]
        per, totals = am.aggregate(runs, dt.datetime(2026, 12, 17, 6, tzinfo=UTC))
        minutes = am.estimate_minutes({("Code Quality", "success"): runs[:4], ("Release", "success"): runs[4:]},
                                      {0: 3600, 9: 1800})

        class C:
            requests = 7
            truncated = False

        rep = am.build_report("o", dt.datetime(2026, 12, 16, 5, tzinfo=UTC), dt.datetime(2026, 12, 17, 5, tzinfo=UTC), 24,
                              per, totals, minutes, [120, 240, 600], {"queued": 0, "oldest_age_minutes": 0, "oldest": None}, C())
        self.assertAlmostEqual(rep["totals"]["runner_hours"], 4.5)
        self.assertEqual(rep["totals"]["release_queue_median_minutes"], 4.0)
        self.assertIn("Code Quality", am.render_markdown(rep))


if __name__ == "__main__":
    result = unittest.main(exit=False).result
    ok = result.wasSuccessful()
    if BREAK:
        print("positive control: the suite " + ("went red, as it must" if not ok else "stayed GREEN with a broken estimate"))
        sys.exit(0 if not ok else 1)
    sys.exit(0 if ok else 1)
