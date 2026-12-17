---
name: unpinned-shared-workflow-fails-every-repo
description: "Every repo does `uses: ConductionNL/.github/.github/workflows/quality.yml@main` — unpinned. One bad push there fails the whole fleet's CI at once, with a signature (0 jobs, run named by file path) that reads as though each repo broke itself."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-12T13:25:03.716Z
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---

2026-08-12. Cost about an hour of misattribution, twice — first blaming my own
merges, then building a monitor that repeated the mistake.

## The signature

Every app's `code-quality.yml` does
`uses: ConductionNL/.github/.github/workflows/quality.yml@main` — **unpinned**.
While that shared file was unparseable (repaired by `4118bca8 fix(quality):
repair the quality.yml splice`), callers failed like this:

    total_count = 0      ← the jobs API returns NO jobs
    conclusion  = failure
    name        = .github/workflows/code-quality.yml   ← the FILE PATH

🔑🔥 **GitHub names a run by its path when it cannot parse the workflow.** All
three together are the tell. A run with zero jobs cannot have failed a test, so
per-job analysis finds nothing — and the timing frames whoever merged during the
window. hydra went `success → failure` exactly at my merge; it was not my merge.

✅ **Proof it was upstream:** after the repair, a fresh dispatch of the SAME
commit came back named `Code Quality` with 22 jobs and `conclusion=success`.

⚠️ `gh run rerun` REFUSES these — *"cannot be rerun; its workflow file may be
broken"* — because the run recorded the broken reference. Use
`gh workflow run code-quality.yml --ref development` for a new one.

## The second trap, found the same hour

⚠️ **`gh run list --branch development` also returns `pull_request` runs whose
SOURCE branch is development** — the standing development→beta PR. Those were
being read as "development is red". **Add `--event push`.**

Same family as [[gh-run-list-branch-returns-any-workflow]]: constrain
what you asked for, or the answer is about something else. That entry says add
`--workflow`; this one adds `--event`. Both are needed.

## 🔑 The self-inflicted half

I built a monitor to watch this and it produced TWO false alarms before it
produced a true one:

1. it reported a run created **2026-05-26** as current, because
   `gh run list --limit 1` transiently returned a stale row and I had no
   recency check → **always bound "is this news?" to a timestamp, not to
   "differs from last poll"**;
2. it reported those PR-event runs as development.

🔑🔥 **An instrument built to catch a class of error is not exempt from that
class.** The monitor now: filters `--event push`, ignores anything older than 6
hours, tracks the last id per repo, and recognises the path-named/zero-job
shape and says "workflow unparseable, check the shared quality.yml@main"
instead of blaming the repo.

Related: [[gh-run-list-branch-returns-any-workflow]],
[[my-own-measurements-outran-their-evidence]].
