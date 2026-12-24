---
name: fleet-promotion-runbook-2026-08-30
description: "How to promote fleet apps development->beta->main, why it is the only thing that drains the alert backlog, and the two traps that make it go wrong. 10 apps started 2026-08-30; 11 wait on signing certificates."
metadata:
  node_type: memory
  type: project
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-30T18:22:00.344Z
  hub: hub_release-and-branch-protection
  visibility: public
---

**Why promotion is the work, not paperwork.** Dependabot alerts and the `Security (composer)`
gate read the **default branch** (`main`). Every fix lands on `development`. So merging
dependency PRs into development drains nothing measurable, and the fleet's ~1,400 open
alerts, the PHPCSUtils CVE-2026-65954 on 7 apps' mains, and nextcloud-app-template's 13 red
`main` jobs (134 commits stale) are all the *same* backlog seen three ways →
[[security-is-measured-on-main-but-fixed-on-development]].

## Who can promote, and who must not

Read `<id>` in `appinfo/info.xml` on **`main` vs `development`**. If they differ, promoting
lands the new id on main, and Nextcloud issues one signing certificate per id (CN = the id),
so the release breaks the moment it arrives → [[seven-fleet-apps-cannot-publish-a-release]].

**Safe, `<id>` unchanged (started 2026-08-30):** openregister, opencatalogi, hermiq,
launchpad, pipelinq, shillinq, portaliq, zaakafhandelapp, petstore, thematiq.

**Blocked until certs #1197–#1209 land:** dossiq (procest), filinq (docudesk), stackiq
(softwarecatalog), integriq (openconnector), larpinq, keepiq, buildiq, decidiq, learniq,
versioniq (app_versions), planninq (planix). `thematiq` already crossed this line and its
release has been failing since.

## Procedure

1. **Do not create the PR first.** A `Release: merge development into beta` PR usually
   already exists, bot-opened. 9 of the 10 did on 2026-08-30. Check before building.
2. **`--merge`, never squash.** Squashing a promotion rewrites the target's history and
   reverts commits already on it → [[squashing-a-promotion-pr-reverts-the-targets-commits]].
3. **Never `--delete-branch`.** `--admin` bypasses the whole ruleset including `deletion`;
   a beta→main merge once deleted protected `beta` →
   [[an-admin-merge-deletes-the-protected-branch-it-promoted]]. Verified 2026-08-30:
   `delete_branch_on_merge` is `false` on all 11 repos, so it is not armed — but the flag
   is one API call from being flipped back.
4. **Wait for a real verdict.** These merges publish. On 2026-08-30 all 10 sat at **zero**
   passing checks purely from queue depth; `--admin` would have merged 10 releases with no
   CI having run at all.
5. **A CONFLICTING promotion runs no CI and keeps its old green ticks.** petstore#22 showed
   35 passing while `CONFLICTING/DIRTY`, all stale. Resolve on a sync branch cut from the
   **downstream** ref and open that instead.

6. 🔑 **A resolution branch MUST be named `hotfix/*`.** Branch-protection allows into
   `beta` only from `development`, `main`, `hotfix/*`, `release/v*` or `dependabot/*`. A
   sensibly-named `sync/beta-from-development` is refused outright:
   *"Your branch does not match any allowed pattern."* Cost one PR (petstore#77, replaced
   by #78 with the identical commit). The note above says to cut the sync branch off the
   downstream ref, which is right, but the NAME is what the gate reads.

## Resolving a conflict: read it, do not assume

The documented cause is release bumps that never come back down, fixed with `--ours` on
version files. **That was wrong for petstore** and following it would have done harm — see
the counter-example in [[converging-development-beta-and-main]]. All three branches sat at
0.1.7; the conflict was a defensive exact pin from a hotfix about an *unpublished* npm
version, whose cause had since gone away.

🔑 Before preserving a workaround, check whether it still has a cause.
🔑 A promotion that deletes files gets one query, not a shrug: confirm the deletion has a
deliberate commit behind it on `development`.

## Status 2026-08-30

In flight: nextcloud-vue#865 (dev→beta; the library publishes only from `beta`/`main`, so
this is the delivery step for the CnDashboardPage widget-title fix), plus openregister#3138,
opencatalogi#1276, hermiq#684, launchpad#444, pipelinq#1564, shillinq#1381, portaliq#356,
zaakafhandelapp#560, thematiq#496, petstore#77 (replaces the conflicted #22).

Then `beta -> main` for each; 7 of the 10 already had that PR open too.

## Handoff 2026-08-31 08:40 UTC — the seven reds are STALE, not live

All seven beta→main PRs are `OPEN`, `MERGEABLE`, and carry **one failing check
each**: `beta / release`. Every one of those failures is from **last night**
(23:28, 00:33, 00:36), and the message is the App Store throttle:
`available in 22952 / 23124 / 27019 seconds`. Counting from the newest reading,
that window **expired at ~06:59 UTC**. Nothing has re-run since, so the red marks
describe a limit that is no longer in force.

| PR | passing | note |
|---|---|---|
| openregister#3178 | 81 | throttle only |
| opencatalogi#1302 | 76 | throttle only |
| launchpad#488 | 38 | throttle only |
| shillinq#1408 | 51 | throttle only |
| thematiq#518 | 40 | throttle only |
| zaakafhandelapp#566 | 43 | throttle only |
| pipelinq#1596 | 44 | throttle **plus** `release-management` |

🔑 **Do not re-diagnose these. Re-run them.** `gh run rerun <id> --failed`, then
read the `Release` job's App Store **upload step** — a run can report `success`
with that step **skipped**, which publishes nothing →
[[a-release-that-reports-success-with-the-upload-skipped]].

⚠️ **My own retries extended the window** twice on 2026-08-30 (20:33, 23:55).
Each attempt inside the penalty restarts it. One attempt, then read the result.

**pipelinq#1596's second failure is already fixed on development.** It was
`release-management` from `beta-release.yaml`, which checks out with a **read-only**
`secrets.DEPLOY_KEY` and then pushes, exiting 128. pipelinq was the ONLY app of 21
still carrying `beta-release.yaml` and `release-workflow.yaml`; the fleet had
consolidated to `release.yml` alone, and pipelinq `release.yml` is byte-identical
to shillinq's apart from the app-name input. Both legacy files were removed in
**#1609 (merged)**. So no secret rotation is needed — but #1596 predates that merge,
and its beta branch still has them. Promote development into beta first, or the
same job fails again.

## DONE 2026-08-31 11:10 UTC — all seven beta→main promotions merged

Superseding the handoff above: the seven did not need deferring, they needed the
throttle to decay and **one retry each, sequentially**.

| app | outcome |
|---|---|
| launchpad, shillinq, zaakafhandelapp | merged; App Store upload step `success` |
| openregister, opencatalogi, pipelinq | merged after a second window; upload `success` |
| thematiq | merged **with `beta / release` red**, deliberately — see below |

🔑 **The App Store throttle is per token and DECAYS; it is not one gate that opens.**
Readings went 23124s → 3582s → 1359s → clear. Three apps uploaded, which consumed the
allowance and re-throttled the next three. **Retry one app at a time and read the
result** — firing all six at once just spends the window on 429s.

🔑 **Verify the upload STEP, never the job.** `Register and upload to Nextcloud App
Store = success` is the evidence; a `Release` job can report success with that step
skipped → [[a-release-that-reports-success-with-the-upload-skipped]].

⚠️ **thematiq cannot publish and merging it did not change that.** Its release fails
on `Registering thematiq returned HTTP 400: ["Signature is invalid: "]` because
Nextcloud issues **one certificate per app id, CN = the id**, and the id moved
nldesign → thematiq. `main` already carried `<id>thematiq</id>` and had failed every
Release since 08-30, so the failure is identical before and after. It was merged
anyway because **security is measured on `main` and fixed on `development`**, so the
promotion is what carries the fixes up → [[security-is-measured-on-main-but-fixed-on-development]].
Only a newly issued certificate fixes the publish, gated on #1197–#1209.

**Certificate batch status 2026-09-04 (nextcloud/app-certificate-requests):** all 13 still open.
Everything on our side is done: old CSR removed in each PR, DCO green on all 13, owner
confirmations in (MWest2020 on #1204–#1209, rjzondervan on #1197/#1198/#1199/#1200/#1202/#1207;
#1201 humaniq and #1203 planninq need none). mgallien APPROVED #1204 on 09-04 and commented that
their merge tooling (`merge_request_app_id.yml`, unchanged since 2025-09) must be adjusted for
remove-old-CSR-plus-add-new PRs before merging; the other 12 still show the stale 08-27
CHANGES_REQUESTED. Nothing to do but wait; do not re-ping.

**pipelinq needed development promoted into beta FIRST** (#1585), because its
`release-management` failure came from `beta-release.yaml`, which #1609 removed on
development only. Both legacy workflows are now gone from beta, confirmed by a 404.
