---
name: a-pr-marked-ready-after-its-run-stays-red-on-rerun
description: "13 Oct 2026, nextcloud-vue #1569: a PR opened as a draft keeps a red Quality Report after it is marked ready, and re-running does not help; only a new push does"
metadata:
  node_type: memory
  type: reference
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-13T19:31:49.381Z
  hub: hub_ci-run-state
  visibility: public
---

nextcloud-vue #1569 was opened as a DRAFT; its quality run hit the shared workflow's draft "quick lane only" gate, which exits 1 ("Mark it ready for review, then push or re-run all jobs"). I marked it ready and re-ran the failed job: still red. I read the log's first `##[error]` (`Artifact not found for name: coverage-report`) as the cause and sent a lane to chase it. That line is on EVERY nextcloud-vue run (a `continue-on-error` download of an artifact only the skipped PHPUnit leg uploads); the real failure was the quick-lane gate further down.

Two facts: (1) the caller workflow `.github/workflows/code-quality.yml` triggers `pull_request` on `[opened, reopened, synchronize]` only, so marking ready starts NO run; (2) a re-run replays the original event, which still says draft. Only a new push (`synchronize`) gives a fresh run that sees "ready". Fix used: merge origin/development into the branch and push.

**Why:** the first `##[error]` in a log is not necessarily the failing step; continue-on-error steps print errors too.

**How to apply:** for a red required check, read the step that EXITED non-zero (the last `Process completed with exit code`), not the first error line; after un-drafting a PR, push (merge development in) rather than re-run. Proposed (not done): add `ready_for_review` to the caller workflows' pull_request types. Related: [[hub_ci-lies]].
