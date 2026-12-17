---
name: verification-instruments-that-truncate
description: "2026-08-13 — /commits/<sha>/check-runs pages at 30 while PRs carry 33-34 checks, so 'all green' hid a HIGH-severity CodeQL failure; plus cold-vs-safe for disk cleanup"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-15T09:00:10.948Z
  hub: evergreen-refs
  visibility: public
---

## 🔴🔥🔥 `/commits/<sha>/check-runs` PAGES AT 30 — AND `.github` PRs CARRY 32–34

Every "all green" verification I ran on 2026-08-13 returned **13 success + 17
skipped = exactly 30**. The real `total_count` is **32–34**. I merged seven PRs
through an instrument that silently dropped 2–4 checks each time.

🔴 **It hid a HIGH-severity finding.** `#439` had **33** check-runs; the failing
`CodeQL` (`py/redos`, exponential backtracking) sat in the tail. On the 30-row
view I would have shipped it into the package all 18 apps run.

✅ **Always `?per_page=100`, and read `total_count`.**
⚠️ Same family as **`gh pr checks` returns a PARTIAL set** — two different
endpoints, one defect, and I already had the lesson for the other one.

⚠️ **`cancelled` is not `failure` and is not a verdict either.** A jq that lumps
them produced a false alarm on a commit whose post-merge run was superseded 6
seconds later by the next merge. **An intermediate merge commit on `main` can
carry ZERO CI evidence** — 14 checks, all `cancelled`. **Grade the TIP, by name.**

⚠️ **A pipe's exit status is its LAST stage.** `sudo -n true 2>&1 | head -2 &&
echo SUDO_AVAILABLE` prints `SUDO_AVAILABLE` when sudo is unavailable, because
`&&` reads `head`.

## 🔴🔥🔥 DISK: "COLD" AND "SAFE TO DELETE" ARE DIFFERENT QUESTIONS

Disk hit **96%** with three agents live and one agent's suite run already
corrupted by it. Four dirs were **7–20 days untouched**, so by the
reclaim-only-what-you-created rule all four looked deletable:

| dir | size | unpushed commits |
|---|---:|---|
| `hrmq-goal` | 5.8 GB | **0** across 13 git dirs → deleted |
| `wave2-worktrees` | 2.7 GB | **up to 25** → KEPT |
| `spec-worktrees` | 3.1 GB | **up to 25** → KEPT |
| `gatework` | 1.8 GB | **24 of 24 repos** → KEPT |
| `phpmd-burndown` | 2.6 GB | **0** across 22 → deleted |

🔑🔥 **`git log --branches --not --remotes` is the test, and it takes seconds.**
Work that exists nowhere else does not become stale because nobody touched the
directory for twenty days.
⚠️ **`git status --porcelain` is USELESS here** — 6528/7022/7092 "dirty" files,
which is the apps-extra submodule `core.worktree` artefact
([[submodule-worktrees-inherit-core-worktree]]), not real change.
⚠️ **Only 1.7 of 5.8 GB actually freed: 463,819 root-owned files** (container-written
`vendor/`) refuse `rm` and there is no passwordless sudo. **A cleanup's reported
target is not its achieved one — re-measure after.**
⚠️ A dir with **0 git dirs** (loose spec work) cannot be checked at all — leave it.

## 🔴🔥🔥🔥 `/actions/runs/<id>/jobs` ALSO PAGES AT 30 — AND A RUN HAS 36 JOBS (2026-08-15)

A run whose own `conclusion` was **failure** listed **zero** failing jobs:

    gh api .../actions/runs/<id>/jobs --jq '.jobs[]|select(.conclusion=="failure")'
    -> (nothing)

`total_count=36`, the default page returns **30**, and BOTH failures —
`quality / Hydra Gates` and `quality / Quality Report` — sat in the tail. I spent
two exchanges hypothesising a "workflow-level failure with no failing job".
✅ `?per_page=100`, and read `total_count` against `.jobs|length`.

🔑 Same defect as `/check-runs` paging at 30 — **a second endpoint, same trap,
and I already had the lesson for the first one.**

## 🔴🔥🔥🔥 A PR's CHECK ROLLUP CAN HIDE ITS OWN FAILED SUITE (2026-08-15)

`gh pr view --json statusCheckRollup` showed **5 checks, all SUCCESS** on
openregister#2500. The `quality /` suite had run and FAILED.

For a `pull_request` event the check-runs attach to the **MERGE** sha, not the
branch head — so `commits/<head>/check-runs` returns a small, entirely green set
while the real suite is filed elsewhere. ✅ Cross-check with
`gh run list --workflow=<f> --branch <b>`, which lists runs by branch regardless
of which sha they were filed against.

⚠️ **A tiny check count is the tell.** 5 where the repo normally runs 36-86 means
"a workflow did not report here", never "this PR is clean".

## 🔴🔥🔥 THE BENCHMARK REPORTED A PREVIOUS RUN'S NUMBERS (2026-08-14)

A dry run of `openwoo-filefetch.mjs` with a deliberately wrong key printed
`found:1000 created:1000` and `process_objects 1,464,159 ms` — **24 minutes** —
for a run whose own wall clock was **1,662 ms**. It read the sync's *latest*
`synchronization_log` row without checking that the row belonged to this run.

✅ Filter log rows by `created >= runStart`, and print **"no log row for THIS
run"** rather than falling back to the newest one.
🔑 **A benchmark that quietly reports someone else's numbers is worse than one
that reports none** — the stale figures were plausible, which is what made them
dangerous.

⚠️ Same run: the credential probe called `/api/sources/{id}/test`. The real
openconnector route is **`/api/sources/test/{id}` — id LAST**. It 404'd on every
call, and *"probe: status=404"* reads as **probe done** rather than **probe never
happened**. ✅ A probe needs its own positive control: with the route fixed it
prints `http=200 upstream=401`, proving it can both reach the host and fail.

## ⚠️ Other same-shape traps from the same session

- **`actions/github-script` echoes its ENTIRE script source into the log**, so a
  grep for a string that appears in your own code matches the CODE first. Anchor
  on `##[notice]` / `##[error]` or the timestamp column. (Same family: your PR
  body is echoed into the gates log.)
- **A `push`-on-base vs `pull_request`-on-PR comparison is NOT a before/after** —
  different workflow sets entirely, so the failing job names are disjoint and
  neither can confirm the other. ✅ **The control is another PR to the same base.**
  ⚠️ And a check that is **NEW since your comparison point** looks exactly like a
  check you broke — date the check, not just the run.
- **Two PRs can each merge cleanly onto `main` and still conflict with each
  other.** Testing each against the base cannot surface it; build the combined
  tree. Happened twice in one night.
- **`length` returns the STRING `"0"` for an absent cell, and `-n "0"` is true** —
  a poller "settled" instantly over a job that did not exist yet.
- **Concurrent sessions share one merge authority** — a PR you are still reasoning
  about can already be merged under the same token.
