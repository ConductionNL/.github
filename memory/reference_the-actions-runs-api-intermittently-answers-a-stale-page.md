---
name: the-actions-runs-api-intermittently-answers-a-stale-page
description: The GitHub Actions runs API intermittently returns a stale or arbitrarily ordered page, so ONE read of "the newest run" can be days old — it produced four wrong fleet-green readings in a single session.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

2026-09-10. Reading "is `development` green?" across 21 repos, I got four
different wrong answers in one session from the same endpoint:

```
GET /repos/{o}/{r}/actions/workflows/code-quality.yml/runs?branch=development&event=push
```

- reported **dossiq and keepiq red** — keepiq's last four runs were all success
- reported **pipelinq red** — its newest completed run was success with zero
  failing jobs
- `?per_page=1` answered with a run from **2026-08-28**, thirteen days old,
  presented as the newest
- moments later the identical query answered correctly

🔑 **It is INTERMITTENT, not a fixed ordering bug.** `per_page=1` and
`sort_by(.created_at)|last` are both usually right, which is exactly what makes
a single read dangerous: it is right often enough to trust and wrong often
enough to matter.

## The mitigation that worked

**Read twice, a couple of seconds apart, and require the two to agree.**
Disagreement means the instrument, not the fleet:

```bash
a=$(gh api ".../runs?branch=development&event=push&per_page=25" \
      --jq '[.workflow_runs[]|select(.conclusion=="success" or .conclusion=="failure")][0]
            |"\(.conclusion) \(.id) \(.created_at)"')
sleep 2
b=$(… same …)
[ "$a" = "$b" ] || echo "UNSTABLE — do not report this as a verdict"
```

Also: **print the run id and its `created_at` in the verdict.** Every one of the
four wrong readings was obvious the moment the timestamp was visible — a
"current" verdict dated last week names itself. A bare `red`/`green` hides it.

🔑 And filter in the READING, never in the query: ask for a page of 25 and pick
with `max_by(.created_at)`, so a bad page ordering cannot silently choose for
you. Same rule as [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]].

## Cost

Three false "the fleet is red" reports to Ruben in one session, each followed by
an investigation of a repo that was fine. The fleet was 21 of 21 green the whole
time.

## The CONTENTS api does it too, and it put a wrong claim in a PR body (2026-09-11)

Same class, different endpoint. An agent read `repos/ConductionNL/openregister/contents/lib/Db/TaskInboxCriteria.php` **without pinning a ref**, got a cached page missing two parameters, and wrote a confident paragraph into a security PR about a cross-app contract gap **that does not exist**. Pinning the read to the branch tip sha showed both parameters present, CI was green, and the stub was byte-identical to the real class. The agent found it itself and corrected the PR body.

🔑 **Pin every cross-repo read to a sha or ref**: `gh api "repos/<o>/<r>/contents/<path>?ref=<sha-or-branch>"`. An unpinned read is a cache lottery, and the loss is not a failed command, it is a false statement published under your name.

🔑 Corollary seen the same day: a LOCAL sibling checkout is the same hazard frozen in time. The matching test failed locally against a three-day-old clone and passed in CI, which clones fresh. See [[three-verifier-traps-that-fail-for-reasons-that-are-not-the-code]].
