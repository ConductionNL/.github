---
name: scholiq-development-push-runs-are-always-cancelled
description: "scholiq's development branch receives release commits faster than Code Quality completes, so every push run is concurrency-cancelled — judge the merge on the PR run, not the branch run."
metadata:
  node_type: memory
  type: reference
  originSessionId: bd5c0ce0-33d2-48cd-9649-94b91e3e1842
  modified: 2026-08-20T11:50:54.973Z
  hub: hub_ci-run-state
  visibility: public
---

**WAITING FOR A GREEN PUSH RUN ON scholiq `development` IS WAITING FOR
SOMETHING THAT CANNOT HAPPEN.** Measured 2026-08-20: semantic-release pushes
`chore(release): …` commits to `development` every few minutes. A full
`Code Quality` run takes longer than that gap, so each push run is superseded
and ends `cancelled` before finishing. Four consecutive runs observed:
`cancelled` (26 jobs), `cancelled` (8 of 35), `cancelled`, `cancelled` — with
**zero `failure` conclusions in any of them**.

🔑 **Count `failure`, not `cancelled`.** A tally that lumps every non-success
into "FAIL" turns a healthy branch into a fake emergency. Concurrency-cancelled
push runs are not failures — see [[sync-to-beta-opens-a-pr-it-does-not-merge]].

🔑 **The decisive evidence is the PR run on the merge sha**, which runs to
completion because nothing supersedes it. For PR #483 that was **35 jobs,
30 success, 5 skipped, 0 failures**, including `Hydra Gates` and
`Quality Report` — the two jobs that were RED on the development baseline.

## Before merging, reproduce the push-event gate base

`push`-to-development sets `HYDRA_GATE_BASE_REF=origin/beta`, and beta was
**402 commits** behind development. Running gates with that base locally
surfaced 2 failures (`gate-16 spec-coverage`, `gate-61 listener-work-placement`)
that the PR run never showed. 🔑 **Attribute them by FILE OVERLAP before
panicking**: both named `lib/**` PHP files, and the change under test touched
only JSON/TS/psalm.xml — `comm -12` of the gate's files against
`git diff --name-only <base> <merge>` was empty, proving they came from the
other 402 commits. Full mechanism: [[push-to-development-diffs-gates-against-origin-beta]].
