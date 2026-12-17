---
name: ci-instruments-that-lie
description: "CI instruments that lie"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---
# CI instruments that lie

Moved out of `MEMORY.md` 2026-08-21 to keep the index under its read limit.
Every entry here is a case where **the instrument reported something other
than what it measured** — the reading was wrong, not the code.

- 🔴🔥**A HEAD SHA CARRIES RUNS FROM MULTIPLE EVENTS** → [beta-base](reference_push-to-development-diffs-gates-against-origin-beta.md) · [detail](evergreen-refs.md#a-head-sha-carries-runs-from-multiple-events). 🔑**filter `event=="push"` BEFORE `sort_by(.run_number)|last`.**
- 🔴🔥**MY OWN WAITER CALLED A PR GREEN OFF 3 OF 34 CHECKS** → [waiter-3of34](reference_my-own-ci-waiter-read-3-of-34-checks-as-green.md). 🔑**wait on the RUN; assert a JOB-COUNT FLOOR.**
- 🔴🔥**"ZERO RED" WITH 13 OF 18 STILL QUEUED** → [in-progress-not-green](reference_in-progress-is-not-green.md). 🔑**a conclusion is a verdict ONLY when `status=="completed"`; merging STARTS new runs.**
- 🔴🔥**A GREEN RUN LIST CAN BE ALL NON-QUALITY WORKFLOWS** → [name-not-conclusion](reference_a-green-run-list-can-be-all-non-quality-workflows.md). 🔑**query the workflow NAME.**
- 🔴🔥**MY MERGE GATE HAS HAD 7 DEFECTS** → [defects](reference_the-merge-gate-had-four-permissive-defects.md): **NOT MEASURED ≠ PASSED**.
- 🔴🔥**A DIFF-SCOPED GATE PRINTS `PASS` WHEN IT CHECKED NOTHING** → [diff-scoped-gate](reference_a-diff-scoped-gate-passes-by-not-looking.md).
- 🔴**`gh` turns ABSENCE into SUCCESS** → [gh-absence](reference_gh-cli-reports-absence-as-success.md) · [detail](evergreen-refs.md#gh-turns-absence-into-success--including-in-my-own-code). ⚠️**`gh` contents reads the DEFAULT branch — pass `?ref=`** · **BADGES FILTER `event=push`** → [event-push](reference_badges-filter-event-push-so-a-sweep-is-invisible.md).
- 🔴🔥**`gh pr checks` KEEPS SUPERSEDED ENTRIES** — it reported Playwright as `fail` from the PREVIOUS commit's run while the current run's job was green, and reported the same check name as both pass and fail. 🔑**resolve a verdict on the LATEST run for the head sha, filtered by event; `gh pr checks` is a rollup, not a run.**
- 🔴🔥**A GREEN PAGES DEPLOY SERVED A STALE PAGE FOR *ONE PATH* — a pinned Fastly object, `age: 1004` beside a control file's `age: 55`** → [pages-stale](reference_a-queued-pages-deploy-republishes-an-older-tree.md). 🔑**diagnose with the `age` header + a CONTROL FILE from the same deploy before blaming the deploy** · 🔑**served bytes matching NEITHER the commit NOR its parent = cache, not rollback** · ⚠️**query-string cache-busting does NOT work on GitHub Pages** · ⚠️**I got this wrong twice first: I sliced `updatedAt` to `[11:19]` and dropped the DATE, reading Aug-18/21 runs as landing after an Aug-23 one — NEVER order events on time-of-day.**
- 🔴**`gh run list` reports an in-progress run's `conclusion` as `""`, NOT `null`** — my own waiter tested `!= null`, treated running jobs as settled, and reported 4 healthy PRs as RED. 🔑**treat `(.conclusion//"") == ""` as still running**; this is the same family as [[in-progress-is-not-green]].
- 🔴🔥**AN EXPERIMENT AND A VALIDATION MUST NOT SHARE A WORKING TREE** → [contaminated](reference_my-own-checkout-contaminated-my-measurement.md). 🔑**READ THE GATE'S CHECKER.**
- 🔴🔥**"QUEUED" WITH *ZERO* IN PROGRESS = INFRA STALL** → [queue-stall](reference_actions-queue-stalls-with-zero-in-progress.md). ⚠️**only if NOTHING has finished.**
- 🔴🔥**DELETING *COVERED* DEAD CODE FAILS THE RATCHET** → [deletion-neutral](reference_deleting-covered-dead-code-reads-as-a-coverage-drop.md). ⚠️**`--deletion-neutral` only excuses DELETED METHODS.** 🔑**refresh `coverage-guard.php` from `.github@main`, never baseline.**
- 🔴🔥**PARITY IS A FAILING *TEST* SET, NOT A FAILING *JOB* SET** → [test-set-parity](reference_parity-is-a-failing-test-set-not-a-failing-job-set.md). 🔑**a CANCELLED run reports FEWER failures and masquerades as parity.**
- 🔴**phpcs 4 EXIT CODES ARE A BITMASK** (moved in 4.0; `exit 3` ≠ "could not run") → [detail](evergreen-refs.md#silent-feature-loss--dead-declarations-2026-08-21). Fixed fleet-wide in .github#528.
- 🔴🔥**ACTIONS ECHOES THE STEP'S SOURCE INTO THE LOG** → [actions-echo](reference_actions-echoes-script-source-into-the-log.md): a failing job's log was full of `::error::` strings the workflow was merely *printing from its own source*, none of which had fired. 🔑**read the failed STEP NAME, not grepped error text**; `grep -c ERROR` counts summary lines.
- More: [parity-gate](reference_parity-not-green-is-the-merge-gate.md) · [gates-that-lie](reference_gates-that-lie-about-their-own-subject.md) · [ratchet](reference_coverage-guard-fails-on-measurement-noise.md) · [sync-beta](reference_sync-to-beta-opens-a-pr-it-does-not-merge.md) · [format-gate](reference_prettier-check-is-a-separate-ci-gate-from-eslint.md) · [412-csrf](reference_nextcloud-412-is-csrf-not-a-precondition.md).
