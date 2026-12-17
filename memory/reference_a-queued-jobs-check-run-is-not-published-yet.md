---
name: a-queued-jobs-check-run-is-not-published-yet
description: A queued GitHub job is missing from a PR's statusCheckRollup, so "no E2E row" reads identically to "E2E never runs on a PR here".
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

`gh pr view --json statusCheckRollup` does NOT list a job whose check run has
not started. So a job that is merely QUEUED is indistinguishable, in that
listing, from one whose `if:` evaluated false and from one the workflow does not
define at all.

On 2026-09-08 I read a missing `quality / E2E Tests (Playwright)` row on dossiq
#2009 as proof that E2E does not run on a pull request in that repo, and said so
to a peer session and to the user. It was wrong. Listing the RUN's jobs showed
it plainly:

```
gh api "repos/<org>/<repo>/actions/runs/<id>/jobs?per_page=100" \
  -q '.jobs[]|select(.name|test("E2E"))|"\(.name): \(.status)/\(.conclusion // "-")"'
# quality / E2E Tests (Playwright): queued/-
```

🔑 **Ask the RUN for its jobs, never the PR for its rollup**, whenever the
question is "does this job exist". The rollup answers "what has reported", which
is a different question and looks the same when the answer is nothing.

🔑 **Two decoys made the wrong reading feel supported.** Sibling PRs DID show
the row, because their jobs had already started; and the repo really does use
`enable-path-filtering`, so "my diff is e2e-only, the filter excluded me" was an
available story. Both were checks I could have run and did not: the filter had
already emitted "Heavy tier WILL run", and its globs include `tests/**` anyway.

This is the same class as [[a-red-e2e-job-that-never-started-playwright]] and
[[a-pr-check-can-be-skipping-so-the-pr-cannot-prove-the-fix]]: an absent verdict
renders exactly like a passing one. Here the absence was temporary, which is the
new part, and waiting sixty seconds would have answered it.
