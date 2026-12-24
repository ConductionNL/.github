---
name: the-app-store-throttles-the-whole-fleets-releases
description: "The release train's beta/main PRs fail at \"Register and upload to Nextcloud App Store\" with HTTP 429 and multi-hour waits — a throttle, not the signing-credentials failure."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-31T05:14:03.661Z
  hub: hub_release-and-branch-protection
  visibility: public
---

Measured 2026-08-31. Six `Release: merge beta into main` PRs (thematiq #518,
shillinq #1408, pipelinq #1596, launchpad #488, opencatalogi #1302,
openregister #3178) all failed `beta / release` at the step
**`Register and upload to Nextcloud App Store`** — with everything else green
(45–92 checks each, 0 pending).

```
##[error]App Store upload returned HTTP 429:
  {"detail":"Request was throttled. Expected available in 23124 seconds."}
```

Waits observed: **23,124s / 27,019s / 22,952s** — 6.4 to 7.5 hours. The
throttle is on the ACCOUNT, so every app in the fleet shares one budget and a
release sweep spends it in minutes.

🔴 **This is NOT [[seven-fleet-apps-cannot-publish-a-release]].** That entry is
about `Prepare signing credentials`, an EARLIER step. These six get past
signing and die later. Two different blockers on the same job; do not read a
red `beta / release` as "the signing thing" without opening the failing step.

⚠️ **Two 429s that look identical and are not.** Match the message, not the code:
- `App Store upload returned HTTP 429` — the app IS registered; the upload was
  throttled (openregister, pipelinq).
- `Registering <app> returned HTTP 429`, preceded by real output
  `<app> is not on the App Store yet — registering...` — the id has NO
  registration at all (thematiq). Renamed ids need their own, since nothing
  about a repo rename registers the new `<id>`.

🔑 **Do not probe `apps.nextcloud.com/api/v1/apps/<id>` in a loop to find out
which is which.** Doing that for 21 apps returned HTTP 500 for the first
eleven and 000 for the rest — the checker gets throttled too, and then reports
"not registered" for apps that are. Read the workflow log instead, and tell
its own `echo` lines from the command listing: GitHub prefixes the listing
with `[36;1m`, so an unprefixed line is real output. I briefly concluded
"renamed apps are unregistered" from a prefixed line.

Fixing this is scheduling, not code: releases must be spaced against one
shared budget. Related: [[the-release-loop-opens-prs-nobody-merges]],
[[the-app-store-accepts-a-downgrade-with-a-200]].

## Re-measured 2026-09-06: it is a BURST limit, not a rate of one per 7 hours

The reading above is right about the account being shared and wrong about the
budget. On 2026-09-06 the fleet published **seventeen beta releases and two
stable releases back to back inside ninety minutes, with no 429 at all.**

🔑 **What actually happened on 08-31 was ~55 attempts fired at once.** Read the
run list: thematiq alone accounts for 14 of them, retried every twenty minutes
against a lockout it kept re-arming. The waits of 23,124s / 27,019s / 22,952s
are what that burst bought, not the standing cost of a release.

So the pacing rule is **do not retry into a 429**, rather than "one app per
window". Batches of six merged a minute apart went through cleanly.

⚠️ **Three of the 08-31 failures were NOT the throttle at all**: versioniq,
learniq and keepiq died at `Prepare signing credentials`, an earlier step. The
entry above already warns about this and the warning was still not enough,
because the sweep's shape made everything look like one cause. Classify by
opening the failing STEP of each run, not by the day they share.

## The App Store feed lags the publish

`apps.nextcloud.com/api/v1/platform/<v>/apps.json` still listed openregister at
stable 1.0.2 minutes after 2.1.0 published, and did not yet carry four apps
registered in the preceding ten minutes. Verify a publish by the workflow's
`Register and upload to Nextcloud App Store` step; the feed catches up later.

⚠️ `max()` over `releases[].version` is a STRING comparison: it ranks
`2.0.9` above `2.0.13-beta…`. Sort with a real version parse or the feed will
tell you a publish went backwards.

## Sharpened 2026-09-06 evening: REGISTRATION and UPLOAD are different budgets

The correction above is right about uploads and wrong to generalise. Two
endpoints, two limits, and only one of them is generous:

- **`POST /api/v1/apps/releases` (upload)** took **30+ calls in an afternoon**
  with no 429 at all: 17 beta releases and 15 stable ones.
- **`POST /api/v1/apps` (registration)** ran out after **eleven new app ids in
  one day**. The twelfth, decidiq, was refused:

```
decidiq is not on the App Store yet — registering...
##[error]Registering decidiq returned HTTP 429:
  {"detail":"Request was throttled. Expected available in 77019 seconds."}
```

🔑 **77,019 s is 21.4 hours**, an order of magnitude past the 6-7 h waits the
upload throttle produced on 08-31. Registration is the scarce call and it is
only ever spent ONCE per app id, so plan first-registrations at roughly ten a
day and leave the rest for tomorrow.

⚠️ **A renamed app spends this budget again.** The id is what the store keys
on, so every rename in the iq programme costs one registration slot even
though the app is not new.

The workflow already skips registration for an app the catalogue reports as
registered, so this only bites the first release of a new id. It cannot be
worked around from CI: the token lives in a secret, so there is no way to
register out of band and then re-run.

## Third and final measurement, 2026-09-06 evening: both budgets are finite

I corrected this entry twice in one day and was still too generous the second
time. The numbers, all measured from the 429 messages themselves:

| endpoint | spent before the 429 | lockout |
|---|---|---|
| `POST /api/v1/apps` (register) | **11 new app ids** | 77,019 s ≈ 21.4 h |
| `POST /api/v1/apps/releases` (upload) | **~50 releases** | 60,635 s ≈ 16.8 h |

Fifty is the count of successful beta+stable release runs across the fleet on
2026-09-06. shillinq's beta was number 51 and was refused.

🔑 **So "uploads are generous" was wrong too.** A whole-fleet promotion —
19 apps × (beta + stable) = 38 uploads, plus re-releases — lands close enough
to the ceiling that the last few apps fail. Plan a full sweep as **two days**,
or promote roughly 15 apps and leave the rest.

⚠️ **The lockout is on the ACCOUNT, so a 429 here stops every app**, including
ones that have published all day. The branch merge still succeeds: only the
store call fails, so the app sits promoted-but-unpublished and a re-run of the
release is all it needs once the window clears.

🔑 The sequence of my three readings is the lesson: 08-31's data said one per
7 h (that was a burst of ~55 attempts, mostly retries into their own lockout),
midday said unlimited (that was 30 uploads in), and only spending the whole
budget twice in one day produced numbers worth writing down.

## A FOURTH limit, and the feed lag spends the scarce one, 2026-09-07

Two more behaviours, both measured on the day decidiq and shillinq finally
published:

**A short spacing limit sits under the daily budgets.** shillinq's beta went
out at 09:53 and its stable at 09:59, and the stable was refused:

```
App Store upload returned HTTP 429: {"detail":"… available in 297 seconds."}
```

297 s, not the 16-21 h lockout. So a beta→main promotion done back to back
fails the stable half. **Leave ~5 minutes between an app's beta and its
stable**, or expect one re-run.

🔴 **THE FEED LAG CAUSES A REDUNDANT REGISTRATION, AND REGISTRATION IS THE
SCARCE CALL.** decidiq registered successfully at 09:56 (`✓ App registered
successfully`). Its stable run three minutes later read the catalogue, still
saw no decidiq, and tried to register AGAIN:

```
decidiq is not on the App Store yet — registering...
##[error]Registering decidiq returned HTTP 429: {"…available in 293 seconds."}
##[error]Rate limited. This should no longer happen for an already-registered
         app; if it does, the catalogue read above disagreed with the store.
```

The workflow's own message names the cause and is right. The guard that skips
registration for an already-registered app is driven by
`steps.store.outputs.registered`, which comes from the catalogue read — and the
catalogue had not caught up. So a first publish costs TWO registration slots
unless the stable is delayed until the feed shows the app.

🔑 **After a first registration, wait for the app to appear in
`apps.nextcloud.com/api/v1/platform/<v>/apps.json` before promoting to main.**
Otherwise the promotion re-registers, and eleven of those in a day is the whole
budget.
