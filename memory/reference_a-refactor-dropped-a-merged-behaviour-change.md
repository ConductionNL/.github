---
name: a-refactor-dropped-a-merged-behaviour-change
description: "A \"one job per tool family\" refactor silently removed a merged behaviour change; the second regression hid inside a condition the refactor KEPT, so the clause looked intact"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-29T14:21:42.434Z
  hub: hub_ci-stale-world
  visibility: public
---

2026-08-29. #618 (merged 08-28) took E2E off pull requests **into
`development`**, leaving it on the promotions into beta/main — one run per merge
instead of one per push per open PR. The next morning `ab021b5b`
("perf(quality): one job per tool family, without losing per-tool …") rewrote
the surrounding jobs in `ConductionNL/.github`'s `quality.yml` and removed every
trace of it. Its message does not mention the change.

**The tell was an occurrence count bisected across commits**, not reading the
diff:

    at bd33ffa3 :  base_ref == 'development'  present 5 times
    at ab021b5b :  present 0 times

A merged PR is not evidence the behaviour still exists. `gh pr view 618` said
`MERGED`, and the behaviour was gone. Check the CURRENT file on the branch the
callers consume (`uses: …/quality.yml@main`), not the PR.

**The symptom that made me look:** two PRs targeting `development`
(pipelinq#1515, decidiq#957) were sitting on `quality / E2E Tests (Playwright)
[IN_PROGRESS]` as their last pending check — a job that should not run there at
all. One of them then failed on it and was blocked from merging.

## The second regression is the one worth remembering

Grepping for the removed clause finds the jobs where the whole condition
vanished. It does **not** find the site where the clause was AND-ed into a
condition the refactor KEPT:

    before:  reduce-pr-matrix && event_name == 'pull_request' && base_ref == 'development'
    after:   reduce-pr-matrix && event_name == 'pull_request'

That line still exists, still looks purposeful, and still reduces the matrix —
so nothing reads as missing. But it now collapses the PHP and Nextcloud matrices
to a single version on EVERY pull request, **including the promotions into beta
and main**. The design was the exact opposite: reduce on the cheap development
PRs, keep the full matrix on the promotion that gates a release. The refactor
cut coverage precisely where it matters most, while looking untouched.

🔑 **When a clause goes missing, diff the OLD file against the NEW one for every
occurrence — do not just grep the new file for what you expect to be absent.** A
surviving-but-weakened condition produces no absence to find.

## Restoring it

Five sites: the playwright job `if:`, the axe-check step `if:` (axe reads the
playwright result, so it must skip in step), the `E2E_PROMOTION_SKIP` env, the
`classify()` declared-reason arm, and the two matrix expressions.

The escape hatch must not be able to swallow a real gap. `classify()` treats a
skip as deliberate ONLY when the reason argument is non-empty — exercised
directly rather than assumed:

    reason declared  ->  "ENABLED, and deliberately NOT RUN — <reason>"     (FILTERED)
    no reason        ->  "ENABLED but result=skipped — NO VERDICT EXISTS"   (MISSING)
    success          ->  "ran, passed."                                      (RAN)

Verify a workflow edit twice: YAML parse for structure, and `bash -n` on each
`run:` block **extracted from the parsed YAML** — a YAML parse says nothing
about the shell inside it. See [[a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction]]
and [[the-gate-runner-judges-nothing-without-a-delta-base]].
