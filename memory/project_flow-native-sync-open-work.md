---
name: flow-native-sync-open-work
description: "flow-native-synchronization — CLOSED OUT 2026-08-23"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
# flow-native-synchronization — CLOSED OUT 2026-08-23

## Result

**Coverage 235/240 = 97.9%** (from 67.1%), measured across all 240 with zero
non-runs. No `actions` refusal remains. The five left: targetId shape 4,
sourceType 3, targetType 3, sourceHashMapping 1, conditions 1.

integriq development e2e: **175 passed**, Playwright green.

## Merged (all branches deleted, ancestry verified on each)

integriq #1478 (unmapped e2e + occ resolver), #1480 (run-log links), #1526
(`openconnector.fetch-file`), #1532 (instrument fix), #1541 (rule lookup),
#1530 (docs). openregister #2790, #2804. nextcloud-vue #743 (Vue Flow proposal).
Closed with reasons: or#2698, ncv#732. Filed: or#2801.

## The three lessons worth carrying

1. 🔑 **A LOOKUP FAILURE MUST NOT WEAR THE SAME WORDS AS A JUDGEMENT.**
   `fetch-file` shipped complete and unreachable: `findRule()` read scoped, the
   generator runs under `occ` with no session, and all 74 refusals said "could
   not be resolved" — which reads exactly like "is not supported". A finished
   feature looked unfinished for a day. → #1541.
2. 🔑 **A RUN THAT DIED MID-PIPELINE REPORTED terminal + successful + no error.**
   FlowEngine puts a failed step's message on the STEP entry and leaves the
   run-level `error` null, and `stopped` counts as success. → #1532 asserts no
   step has `status: failed`.
3. 🔑 **FOUR PASSES AT ONE BUG IN ONE DAY** (or#2790/#2792/#2803/#2804) — a
   leaked pending schema ref from openregister#2774. Each author fixed what they
   could see. Worth one owner reconciling.

## Both former blockers are now DONE

**App-id rename DEPLOYED 2026-08-23.** `occ integriq:*` is live, `openconnector:`
gone. Done WITHOUT renaming the host dir — `openconnector` is a git submodule of
apps-extra, so only the compose mount destination moved
(`../openconnector` -> `/var/www/html/custom_apps/integriq`, in
`.github/docker-compose.yml`, both occurrences). One-line revert if needed.
⚠️ Compose project is **`openregister`**, not `github` — use
`docker compose -p openregister -f .github/docker-compose.yml`, or it creates a
stray `github_nextcloud` volume and collides on container names.
⚠️ Delete the empty `custom_apps/<oldname>` dir left behind, or a later run hits
`Cannot redeclare class`.
**Sweep re-run post-rename: 235/240 = 97.9%, identical.** The rename cost nothing.

**Vue Flow task 0.1 MEASURED (ncv#744).** `@vue-flow/core@1.48.2` builds against
`vue ^3.5.13`: exit 0, **272 errors -> 0**. Corrections recorded: consumer cost is
**71 KB gz** (not the ~50 KB guessed; the lib externalises it so dist/ does not
grow), and the build is **rollup with preserveModules, NOT webpack**.
🔑 The first build passed WITHOUT COMPILING THE PROBE — `src/index.js`
re-exports a NAMED LIST, so exporting only from `components/index.js` got it
tree-shaken. It counted only once `dist/esm/components/<X>/` existed AND still
carried `from '@vue-flow/core'`. **Verify the artefact, not the exit code.**

## Remaining: Vue Flow tasks 1.1-5.1 (implementation)

De-risked and unblocked. Start at 1.1 (adds the dependency AND the real canvas
together — neither is committed yet, a dep with no consumer is dead weight).
⚠️ The no-downgrade constraint is KEYBOARD OPERATION, especially repeated `c`
stepping through a multi-exit node's ports; without it every branch but the
first is mouse-only. Task 4.4 asserts it keyboard-only.

## Box state at close

openconnector + openregister checkouts on `development`; nextcloud-vue left on
its own session's branch. openregister `l10n-work` intact — 93 unique commits,
tip unchanged. The one uncommitted openconnector file is another session's
`endpoint-runtime/spec.md`, preserved throughout. Instance healthy.

## Merged and verified (nothing to redo)

| PR | What | Verified |
|---|---|---|
| integriq #1478 | e2e for unmapped generation + `occ()` resolver fix | 41 CI checks, full file green |
| integriq #1480 | run-log links on 6 nodes (`SynchronizationLogActions`), tasks.md corrected | 41 checks; e2e ran green in CI |
| integriq #1526 | `openconnector.fetch-file` + `SynchronizationActionRules` | 41 checks |
| openregister #2790 | pending schema ref no longer hijacks `find()` | 41 checks |

**Closed as unnecessary:** openregister #2698 and nextcloud-vue #732 — a `reference` field type built on a false premise (`optionsFrom` already solved it). Reasoning posted on both.

All of sections 0, 1, 2 and 3.1–3.3 of `openspec/changes/flow-native-synchronization/tasks.md` are done and their checkboxes now match the tree.

## OPEN ITEM 1 — the coverage sweep (blocked on a deploy)

3.4's number is still unmeasured. `openconnector.fetch-file` exists; all 74 blocked synchronizations reference exactly one rule and **all 74 are `fetch_file`/`after`** (measured across all 240 syncs / 61 rules).

**Blocked because:** the dev instance's openregister checkout is on `l10n-work` with 10+ unmerged commits from another session. Ruben decided (2026-08-22) **not** to disturb it.

**To finish once openregister development is deployed:**
```bash
docker exec conduction-postgres psql -U nextcloud -d nextcloud -tAc \
  "SELECT _uuid FROM oc_openregister_table_65_221 WHERE _deleted IS NULL ORDER BY _id;" > uuids.txt
# then per uuid:
docker exec -u www-data nextcloud php occ openconnector:synchronization-to-flow <uuid> --json
```
⚠️ **RECORD WHAT COMES BACK. Do not derive it, do not scale a sample.** Both wrong numbers this task has carried (8.3%, ~99%) came from treating a partial or non-running measurement as proportional. A non-run is NOT a refusal — bucket it separately.

## OPEN ITEM 2 — integriq development RED (root cause FOUND and FIXED, PR open)

`flow-native-sync.spec.ts:876` fails deterministically on development. Root cause
is openregister#2774 ("make {register} a hard boundary on every path that names
one"), bisected by JOB timestamps: passed 07:48-08:07 UTC, failed 08:46-09:05
UTC, and #2774 is the only behavioural change in that window. NOT #2790 (merged
10:57, ~2h after the first failure).

**THE MECHANISM.** `setSchema()` leaves a raw pending ref so a later
`setRegister()` can re-resolve it inside the named register (order-independence).
The ref is instance state on a service reused across operations, so it outlives
its chain and the NEXT `setRegister()` consumes it — and is refused with a slug
it never asked for. On the flow that was:
`Schema slug "synchronization_contract" is not carried by register "fns-…-reg"`.

**FOUR PASSES AT ONE BUG, ALL ON 2026-08-22 — this is the thing to reconcile:**
| PR | who | what it guarded |
|---|---|---|
| #2790 | me | `find()` entry |
| #2792 | other session | made the ref single-use (bounds blast radius; does not remove the victim) |
| #2803 | other session | `setContextFromParameters()` — found via a docudesk/buildiq failure |
| **#2804** | me | **OPEN** — `discardPendingSchemaRef()` at all 7 public entry points |

#2804 CI: **41 pass, 0 fail**. Merge hit a conflict because #2803 landed
mid-flight; development merged in and resolved (kept BOTH test sets — 3 tests,
all pass). Verification of the merged tree was interrupted and should be redone
before merging: `phpunit tests/Unit/Service/` (baseline 10674 tests / 7
pre-existing errors), phpcs, phpmd (needs `--baseline-file phpmd.baseline.xml`),
psalm.

**Still NOT fixed, recorded in openregister issue #2801:**
`GET /api/objects/{register}/…` answers `Register not found` by slug AND by id,
while `GET /api/registers/65` resolves the same register fine. Also reproduced
by the e2e: a register it just created comes back `Register not found: '4895'`.

**Open PRs of mine:**
- openregister **#2804** — the fix above. Merge first; it unblocks the rest.
- integriq **#1532** (`diag/flow-run-truncated`) — the instrument fix below.
  Re-run its CI after #2804 merges; expected to go green.
- integriq **#1530** — docs recording the sweep as owed.

## The instrument fix worth keeping (in #1532)

`FlowEngine` logs a throwing step as `status: 'failed'` with the message in *that entry's* `error`, then returns a run whose status is `stopped` and whose **run-level `error` is null**. `stopped` is in `SUCCESSFUL_STATUSES`, so a run that **died mid-pipeline** passed "terminal", "successful" and "no error" all three. `driveRunToTerminal()` now asserts no step has `status: 'failed'` and interpolates the engine's message — the run object carries it nowhere else.

Same family as [[a-conflicted-pr-silently-gets-no-ci]] and [[shared-service-context-leaks-between-callers]]: a check that reports success without verifying the thing.

## Box state

- openconnector checkout: **development** (switched with Ruben's approval; the other session's uncommitted `endpoint-runtime/spec.md` preserved byte-identical).
- openregister: `l10n-work` — **do not touch**. nextcloud-vue: `hotfix/cn-fetch-http-client` — do not touch.
- Instance healthy: `maintenance: false`, `needsDbUpgrade: false`. Containers were restarted in place after a daemon/WSL kill (never `clean-env.sh` — it wipes volumes).
- My worktree: `/home/rubenlinde/gate19-worktrees/oc-unmapped` (+ `or-schemaref` for openregister).
