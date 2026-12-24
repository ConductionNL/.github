#!/usr/bin/env python3
"""Record the last 24 hours of GitHub Actions for one organisation.

Reads the REST API only (no GraphQL) and writes two things:
  * a Markdown summary, appended to $GITHUB_STEP_SUMMARY when it is set;
  * one JSON file (--out), uploaded by the workflow as an artifact.

What it measures, per workflow name across the organisation's repositories:
  * runs created in the window, by conclusion and by trigger (event);
  * the cancelled share;
  * runner-minutes, SAMPLED: up to --sample runs per workflow name and
    conclusion, each run's jobs summed as completed_at minus started_at,
    then the sample's mean multiplied by that bucket's run count;
  * queue wait for release workflows (job started_at minus job created_at,
    from the same sample).
Plus, at the moment of measurement: how many runs are queued, and the age
of the oldest.

Sampling exists because the job lists cost one request per run; a full
count of jobs for every run of a busy day would not fit the API budget.
Figures marked "sampled" are estimates and the JSON says how many runs
each estimate rests on.

Usage:
  actions-measure.py --org ConductionNL --out actions-measure.json
  actions-measure.py --org ConductionNL --hours 24 --sample 10 --repos thematiq,dossiq
Token: $GH_TOKEN or $GITHUB_TOKEN.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")

# Targets shown beside the figures (CI backlog report, Dec 2026).
TARGET_RUNNER_HOURS_PER_DAY = 350
TARGET_CANCELLED_SHARE = 0.20
TARGET_RELEASE_QUEUE_MINUTES = 5


def parse_time(value):
    """Parse a GitHub timestamp ('2026-12-17T05:00:00Z'); None stays None."""
    if not value:
        return None
    return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def seconds_between(start, end):
    """Seconds from start to end, or None when either is missing or end < start."""
    a, b = parse_time(start), parse_time(end)
    if a is None or b is None or b < a:
        return None
    return (b - a).total_seconds()


class Client:
    """A minimal REST client that counts its requests and honours rate limits."""

    def __init__(self, token, max_requests):
        self.token = token
        self.max_requests = max_requests
        self.requests = 0
        self.truncated = False

    def get(self, path, params=None):
        if self.requests >= self.max_requests:
            self.truncated = True
            return None
        url = path if path.startswith("http") else API + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "actions-measure",
            **({"Authorization": f"Bearer {self.token}"} if self.token else {}),
        })
        for attempt in range(3):
            self.requests += 1
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    return json.load(resp)
            except urllib.error.HTTPError as err:
                remaining = err.headers.get("X-RateLimit-Remaining")
                if err.code in (403, 429) and remaining == "0":
                    print(f"::warning::rate limit reached after {self.requests} requests; the figures are partial", file=sys.stderr)
                    self.truncated = True
                    return None
                if err.code in (404, 409, 410):
                    return None
                if err.code >= 500 and attempt < 2:
                    time.sleep(5 * (attempt + 1))
                    continue
                raise
            except urllib.error.URLError:
                if attempt < 2:
                    time.sleep(5 * (attempt + 1))
                    continue
                raise
        return None

    def pages(self, path, key, params=None, limit=100):
        """Yield the items of a paginated list endpoint, page by page."""
        params = dict(params or {})
        params["per_page"] = 100
        for page in range(1, limit + 1):
            params["page"] = page
            data = self.get(path, params)
            if data is None:
                return
            items = data.get(key, []) if isinstance(data, dict) else data
            yield from items
            if len(items) < 100:
                return


def list_repos(client, org):
    return [r["name"] for r in client.pages(f"/orgs/{org}/repos", key=None, params={"type": "all"})
            if not r.get("archived")]


# The runs endpoint returns at most 1000 runs for a filtered query, and a busy
# repository can create more than that in a day; such a window is split in two.
RUNS_QUERY_CAP = 1000


def list_runs(client, org, repo, since, until, depth=0):
    """Runs created between `since` and `until` (datetimes), splitting at the API cap."""
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    created = f"{since.strftime(fmt)}..{until.strftime(fmt)}"
    runs = list(client.pages(f"/repos/{org}/{repo}/actions/runs", key="workflow_runs",
                             params={"created": created}, limit=RUNS_QUERY_CAP // 100))
    if len(runs) >= RUNS_QUERY_CAP and depth < 8 and (until - since).total_seconds() > 120:
        middle = since + (until - since) / 2
        first = list_runs(client, org, repo, since, middle.replace(microsecond=0), depth + 1)
        second = list_runs(client, org, repo, middle.replace(microsecond=0) + dt.timedelta(seconds=1), until, depth + 1)
        return first + second
    return runs


def list_queued(client, org, repo):
    return list(client.pages(f"/repos/{org}/{repo}/actions/runs", key="workflow_runs",
                             params={"status": "queued"}, limit=10))


def run_jobs(client, org, repo, run_id):
    return list(client.pages(f"/repos/{org}/{repo}/actions/runs/{run_id}/jobs", key="jobs",
                             params={"filter": "latest"}, limit=5))


def run_seconds(jobs):
    """Runner seconds of one run: each job's completed_at minus started_at.

    A run whose jobs never started (cancelled or skipped before a runner took
    them) used no runner time, so it counts as 0, not as unknown.
    """
    return sum(s for s in (seconds_between(j.get("started_at"), j.get("completed_at")) for j in jobs) if s is not None)


def queue_wait(run, jobs):
    """Seconds from the run's creation until its first job started, or None."""
    starts = [j.get("started_at") for j in jobs if j.get("started_at")]
    if not starts:
        return None
    return seconds_between(run.get("created_at"), min(starts))


def is_release_workflow(name):
    return "release" in (name or "").lower()


def outcome(run):
    """The run's conclusion, or its status while it has none (queued, in_progress)."""
    return run.get("conclusion") or run.get("status") or "unknown"


def pick_sample(runs, size):
    """Up to `size` runs spread over the list (first, last and evenly between)."""
    if len(runs) <= size:
        return list(runs)
    step = (len(runs) - 1) / (size - 1) if size > 1 else 0
    return [runs[round(i * step)] for i in range(size)]


def aggregate(runs, now):
    """Count runs per workflow name: outcome and trigger. `runs` carry a 'repo' key."""
    per_workflow = defaultdict(lambda: {"runs": 0, "outcomes": defaultdict(int), "events": defaultdict(int), "repos": set()})
    totals = {"runs": 0, "outcomes": defaultdict(int), "events": defaultdict(int)}
    for run in runs:
        name = run.get("name") or "(unnamed)"
        w = per_workflow[name]
        w["runs"] += 1
        w["outcomes"][outcome(run)] += 1
        w["events"][run.get("event") or "unknown"] += 1
        w["repos"].add(run["repo"])
        totals["runs"] += 1
        totals["outcomes"][outcome(run)] += 1
        totals["events"][run.get("event") or "unknown"] += 1
    return per_workflow, totals


def cancelled_share(outcomes):
    total = sum(outcomes.values())
    return (outcomes.get("cancelled", 0) / total) if total else 0.0


def estimate_minutes(buckets, job_seconds):
    """Estimated runner-minutes per workflow name.

    buckets: {(workflow, outcome): [runs]}; job_seconds: {run_id: seconds or None}.
    Each bucket's sampled mean times its run count; a bucket without a usable
    sample counts as unknown rather than zero.
    """
    per_workflow = defaultdict(lambda: {"minutes": 0.0, "sampled_runs": 0, "unknown_runs": 0})
    for (name, out), runs in buckets.items():
        sampled = [job_seconds[r["id"]] for r in runs if job_seconds.get(r["id"]) is not None]
        w = per_workflow[name]
        if not sampled:
            w["unknown_runs"] += len(runs)
            continue
        mean = sum(sampled) / len(sampled)
        w["minutes"] += mean * len(runs) / 60.0
        w["sampled_runs"] += len(sampled)
    return per_workflow


def queue_summary(queued, now):
    ages = [(now - parse_time(r["created_at"])).total_seconds() for r in queued if parse_time(r.get("created_at"))]
    oldest = max(ages) if ages else 0.0
    oldest_run = None
    if ages:
        r = queued[ages.index(oldest)]
        oldest_run = {"repo": r["repo"], "workflow": r.get("name"), "id": r["id"], "created_at": r["created_at"]}
    return {"queued": len(queued), "oldest_age_minutes": round(oldest / 60.0, 1), "oldest": oldest_run}


def verdict(ok):
    return "within target" if ok else "over target"


def render_markdown(report):
    t = report["totals"]
    q = report["queued_now"]
    lines = [
        f"# Actions, {report['org']}: {report['window']['from']} to {report['window']['to']}",
        "",
        "| Measure | Value | Target | |",
        "|---|---|---|---|",
        f"| Runs | {t['runs']} | | |",
        f"| Runner-hours (sampled) | {t['runner_hours']:.1f} | under {TARGET_RUNNER_HOURS_PER_DAY} a day | {verdict(t['runner_hours'] * 24 / report['window']['hours'] < TARGET_RUNNER_HOURS_PER_DAY)} |",
        f"| Cancelled share | {t['cancelled_share']:.1%} | under {TARGET_CANCELLED_SHARE:.0%} | {verdict(t['cancelled_share'] < TARGET_CANCELLED_SHARE)} |",
        f"| Release queue wait, median (sampled) | {_fmt_min(t['release_queue_median_minutes'])} | under {TARGET_RELEASE_QUEUE_MINUTES} min | {verdict(t['release_queue_median_minutes'] is None or t['release_queue_median_minutes'] < TARGET_RELEASE_QUEUE_MINUTES)} |",
        f"| Queued now | {q['queued']} (oldest {q['oldest_age_minutes']} min{_oldest(q)}) | | |",
        "",
        "Triggers: " + ", ".join(f"{k} {v}" for k, v in sorted(t["events"].items(), key=lambda kv: -kv[1])),
        "",
        "| Workflow | Repos | Runs | Success | Failure | Cancelled | Cancelled share | Runner-hours (sampled) | Sampled runs |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for w in report["workflows"]:
        o = w["outcomes"]
        lines.append(
            f"| {w['name']} | {w['repos']} | {w['runs']} | {o.get('success', 0)} | {o.get('failure', 0)} | {o.get('cancelled', 0)} "
            f"| {w['cancelled_share']:.0%} | {w['runner_hours']:.1f}{' +?' if w['unknown_runs'] else ''} | {w['sampled_runs']} |"
        )
    lines += ["", "Runner-hours are estimates: each workflow's sampled mean per outcome times its run count. "
              "'+?' marks a workflow with runs still queued or running, which are not counted yet."]
    lines += ["", f"API requests: {report['api_requests']}." + (" The request budget ran out, so these figures are PARTIAL." if report["truncated"] else "")]
    return "\n".join(lines) + "\n"


def _oldest(q):
    o = q.get("oldest")
    return f": {o['repo']} {o['workflow']} run {o['id']}" if o else ""


def _fmt_min(value):
    return "no release run sampled" if value is None else f"{value:.1f} min"


def median(values):
    vals = sorted(values)
    if not vals:
        return None
    mid = len(vals) // 2
    return vals[mid] if len(vals) % 2 else (vals[mid - 1] + vals[mid]) / 2


def build_report(org, window_from, now, hours, per_workflow, totals, minutes, release_waits, queued, client):
    workflows = []
    for name, w in per_workflow.items():
        m = minutes.get(name, {"minutes": 0.0, "sampled_runs": 0, "unknown_runs": 0})
        workflows.append({
            "name": name,
            "repos": len(w["repos"]),
            "runs": w["runs"],
            "outcomes": dict(w["outcomes"]),
            "events": dict(w["events"]),
            "cancelled_share": round(cancelled_share(w["outcomes"]), 4),
            "runner_hours": round(m["minutes"] / 60.0, 2),
            "sampled_runs": m["sampled_runs"],
            "unknown_runs": m["unknown_runs"],
        })
    workflows.sort(key=lambda w: (-w["runner_hours"], -w["runs"], w["name"]))
    return {
        "org": org,
        "window": {"from": window_from.strftime("%Y-%m-%dT%H:%M:%SZ"), "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "hours": hours},
        "targets": {
            "runner_hours_per_day": TARGET_RUNNER_HOURS_PER_DAY,
            "cancelled_share": TARGET_CANCELLED_SHARE,
            "release_queue_minutes": TARGET_RELEASE_QUEUE_MINUTES,
        },
        "totals": {
            "runs": totals["runs"],
            "outcomes": dict(totals["outcomes"]),
            "events": dict(totals["events"]),
            "cancelled_share": round(cancelled_share(totals["outcomes"]), 4),
            "runner_hours": round(sum(w["runner_hours"] for w in workflows), 2),
            "release_queue_median_minutes": None if not release_waits else round(median(release_waits) / 60.0, 2),
            "release_queue_samples": len(release_waits),
        },
        "queued_now": queued,
        "workflows": workflows,
        "api_requests": client.requests,
        "truncated": client.truncated,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--org", default="ConductionNL")
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--sample", type=int, default=10, help="runs sampled per workflow name and outcome")
    ap.add_argument("--max-requests", type=int, default=4500, help="stop calling the API after this many requests")
    ap.add_argument("--repos", default="", help="comma-separated repositories instead of every repository of --org")
    ap.add_argument("--out", default="actions-measure.json")
    args = ap.parse_args(argv)

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    client = Client(token, args.max_requests)
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    since = now - dt.timedelta(hours=args.hours)

    repos = [r for r in args.repos.split(",") if r] or list_repos(client, args.org)
    runs, queued = [], []
    for repo in repos:
        for run in list_runs(client, args.org, repo, since, now):
            run["repo"] = repo
            runs.append(run)
        for run in list_queued(client, args.org, repo):
            run["repo"] = repo
            queued.append(run)

    per_workflow, totals = aggregate(runs, now)

    # Sample per workflow name and outcome; only finished runs have job times.
    buckets = defaultdict(list)
    for run in runs:
        buckets[(run.get("name") or "(unnamed)", outcome(run))].append(run)
    job_seconds, release_waits = {}, []
    for (name, out), bucket in sorted(buckets.items(), key=lambda kv: -len(kv[1])):
        if out in ("queued", "in_progress", "waiting", "pending", "requested"):
            continue
        for run in pick_sample(bucket, args.sample):
            jobs = run_jobs(client, args.org, run["repo"], run["id"])
            if client.truncated:
                break
            job_seconds[run["id"]] = run_seconds(jobs)
            if is_release_workflow(name):
                wait = queue_wait(run, jobs)
                if wait is not None:
                    release_waits.append(wait)
        if client.truncated:
            break
    minutes = estimate_minutes(buckets, job_seconds)

    report = build_report(args.org, since, now, args.hours, per_workflow, totals, minutes, release_waits,
                          queue_summary(queued, now), client)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, sort_keys=True)
    md = render_markdown(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
