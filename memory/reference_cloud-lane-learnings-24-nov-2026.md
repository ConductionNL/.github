---
name: cloud-lane-learnings-24-nov-2026
description: "What running ~38 cloud routines (builders, OR fix/review lanes, integrator) taught on 23-24 Nov 2026: shallow state clone, overlap guard, integrator filter, churn, idle builders, account switches, API limits, save-often."
metadata:
  node_type: memory
  type: reference
  hub: hub_agent-orchestration
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-24T15:47:49.658Z
  visibility: public
---

Lessons from running the cloud fleet (19 app builders, 10 OpenRegister fix lanes, 8 reviewers, 1 integrator) through two account switches, 23-24 Nov 2026. Lane briefs live on the `sig-pipeline/state` branch of ConductionNL/openregister (BUILDER-LANE.md, OR-FIX-LANE.md, OR-REVIEW-LANE.md, INTEGRATOR-LANE.md, FINISH-ORDER.md, PERF-HANDOFF.md).

**Throughput killers (measure these first when merges are low):**
1. **Full clone of the state branch costs ~7 min per run.** It carries the whole openregister history (573k commits, 434 MB). Routine prompts must clone with `--depth 1`; merges still work because each lane only merges commits that descend from its clone point.
2. **A candidate filter that excludes most of the queue.** The integrator only selected `cloud/*` branches; ~150 approved, mergeable PRs on `build/`, `perf/`, `fix/`, `dependabot/` were invisible for 4+ hours. Compare "candidates selected" with "PRs approved at head". See [[main-merges-into-approved-prs-starve-the-integrator]].
3. **Churn:** fix lanes merging main into already-approved, clean PRs reset their approval; 114 of 162 PRs sat at REVERIFY. Rule: never merge main into an approved, cleanly merging PR; reviewers fast-path re-approve when the PR-side diff is unchanged.
4. **Overlap guard too strict:** "end if a cloud/b-APP PR changed in the last 50 min" let a PR touched by a session that died at the account switch block the new lane for most of the hour. Now 20 min (lanes push every ~15 min).
5. **Integrator lease outlives its usefulness:** a running integrator keeps its startup copy of `bin/` and a 4-hour lease; after changing integrate.sh, delete `leases/integrator.lease` and fire the routine, or nothing changes for hours.
6. **A merge lane that tests untested PRs in batches spends its day on solo retries.** On 24 Nov every OpenRegister tree of 5 to 8 PRs came out RED (one bad PR each), then each PR was retried alone at ~12 min: ~5 merges/hour. The fix was already in the repo but unused since 12 Nov: `bin/precheck.sh` (solo pre-test without the lease, results in `queue/prechecked.txt`, which `select` already sorts first). Idle fix lanes now run it, and red trees are blamed or halved instead of retried PR by PR. Check for an existing unused tool before designing a new one.
7. **Builders that report "idle" are blocked, not done:** other repo first, a decision, a live instance, or PHP 8.3.16+ for psalm 7. The UNBLOCK rule (build the dependency there, decide product questions yourself per Ruben's 22 Nov delegation, write tests that run in the nightly, try installing PHP 8.4) turns those into work. Release-bump PRs waiting for the coordinator also park builders: sweep them each round, but never in zaakafhandelapp, and OpenRegister only via the integrator.

**Account switches:**
- Routines belong to the account that created them; when it hits its limit, all of them stop. On the new account: recreate the routines with the same prompts on that account's environment, delete ALL `leases/*.lease` on the state branch first (325 dead leases on 24 Nov), and disable that account's own older routines (17 Nov WORKER.md workers) so two systems do not work the same apps.
- `RemoteTrigger list` returns 20 per page and ignores the cursor here: older routines beyond page 1 stay invisible; ask Ruben to disable them in claude.ai/code/routines.
- Create is rate-limited to ~6 per minute (HTTP 429 "try again in Ns"): batch 5-6 creates per round. Updates and runs are not limited the same way.
- Sub-agents spawned in this session do NOT have RemoteTrigger; the coordinator must do routine work itself (each call returns ~5 KB, so 40 calls cost ~200 KB of context).
- SAVE OFTEN rule in every brief: commit + push every step, draft PR with a live checklist, push before long checks, so a limit hit loses at most ~15 min.

**Daily account switch (Ruben 25 Nov 2026):** accounts are switched every day; a new one is ready each day (25 Nov: 12:00). Full cloud load (56 routines) exhausted acct3's WEEKLY limit in ~15 h (24 Nov 14:30 to ~05:00), so plan one account per day. Switch procedure that worked on 25 Nov (acct4, env env_01Wjsu1ZPKwtVve24SGSSQm2): release every lease on the state branch (`git rm leases/*.lease`), resume local sub-agents with SendMessage (their work is saved), recreate routines in batches of 6 (wait ~60 s between batches with a background `sleep`; foreground sleep loops are blocked by the no-polling hook), fix lanes paired two K per routine (0+5, 1+6 ...) to save creations, fire the integrator at once. Each create result costs ~7 KB of context: ~44 creates is ~300 KB, so keep prompts identical and short.

**Budget behaviour:** trimming idle lanes at 93% was premature; Ruben wanted the budget burned on useful work up to 100%, with no work lost at the wall. Lanes ended within ~8 min when idle, so the hourly cron leaves most capacity unused unless the lanes have unblocked work.

**A cloud session can only push to the repo it was started for (25 Nov 2026):** a routine whose source is an app repo gets its pushes to ConductionNL/openregister (where the state branch lives) refused. `bin/state.sh` hid the refusal (`2>/dev/null`) and `lease_acquire` retried it 150 times, so new live lanes spent their first ~10 minutes failing to take a lease. Fix: the lane calls `mcp__Claude_Code_Remote__add_repo` (owner ConductionNL, repo openregister, access push) before any lease; every brief now opens with that FIRST STEP line, and `_st_push` returns 4 with "STATE PUSH REFUSED" on an access error. When a routine hangs on its first state write, check push access before suspecting contention.

**The account has a cap on concurrent sessions (25 Nov 2026):** with 56 routines on acct4, a manual run at 12:41Z failed before provisioning with `env[error]: Too many tasks at once. Try again in a few minutes.`; the session shows as archived with no work. At that point more routines add no capacity: the cap, not the routine count, is the ceiling. A fire that hits it is lost until its next cron slot, so stagger cron minutes and do not fire many routines by hand at once.

Related: [[cloud-lane-rules-must-be-in-the-routine-prompt]] [[finish-apps-one-at-a-time]] [[speed-is-a-failing-test]] [[coordinator-merges-release-bump-prs]]
