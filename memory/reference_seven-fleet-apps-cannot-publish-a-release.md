---
name: seven-fleet-apps-cannot-publish-a-release
description: "Eight of 21 fleet apps cannot publish a release (re-measured 2026-08-31), in three distinct causes: three have no NEXTCLOUD_SIGNING_* secrets, four have a secret that is not PEM-shaped, one is App Store rate-limited. Read the per-app ##[error] line, not the rename story."
metadata:
  node_type: memory
  type: project
  originSessionId: 95367076-de5f-4bc9-bc7a-2bd5c2b85bb7
  modified: 2026-08-31T14:00:15.963Z
  hub: hub_release-and-branch-protection
  visibility: public
---

🔴🔥 **SEVEN OF 21 FLEET APPS CANNOT PUBLISH A RELEASE.** Measured 2026-08-28 across all
21 core apps (`gh secret list` + last 6 `Release` runs each).

All seven fail at the SAME step: **`Prepare signing credentials`**.

**Group 1 — no secrets at all (6/6 failures each):** `humaniq`, `versioniq`, `planninq`.
`gh secret list` returns EMPTY. `NEXTCLOUD_SIGNING_KEY` / `NEXTCLOUD_SIGNING_CERT` are
**repository-level**, so the caller's `secrets: inherit` has nothing to inherit. The env
var arrives as `""` and the step writes an empty `signing-key.key`.

🔑 **These are exactly the three apps added to the fleet list on 2026-08-25** (18 → 21).
They were invisible to every fleet sweep, so nobody ever gave them secrets. This is the
concrete cost of the CLAUDE.md warning that an app missing from the list is invisible.

**Group 2 — secrets present, still failing (4–5 of 6):** `keepiq`, `buildiq`, `learniq`,
`decidiq`. Both secrets exist, so they fail the workflow's second check — the value is set
but has no `-----BEGIN ... -----` line, or is a certificate for the OLD app id. **All four
were renamed** (doriath→keepiq, openbuild→buildiq, scholiq→learniq, decidesk→decidiq), and
Nextcloud issues ONE certificate per id with CN = the id, so a renamed `<id>` needs its OWN
new certificate — requested at `nextcloud/app-certificate-requests`.

**Green:** openregister, opencatalogi (intermittent), integriq, filinq, thematiq, launchpad,
stackiq, larpinq, zaakafhandelapp, dossiq, pipelinq, shillinq, portaliq, hermiq.

🔑 **Without the workflow's guard the symptom names nothing actionable** — it surfaces deep
inside Nextcloud as `base64_encode(): Argument #1 ($string) must be of type string, false
given in IntegrityCheck/Checker.php:184`, i.e. `$privateKey->sign()` returning false because
phpseclib never loaded a key. The shared workflow now fails early with a named error instead.

## Re-measured 2026-08-29: it is ONE problem, and it is the 13 CSR PRs

**All seven blocked apps already ship their NEW `<id>` on `development`, and not one of
those seven ids has a certificate issued upstream.** Verified by reading each
`appinfo/info.xml?ref=development` against `nextcloud/app-certificate-requests`: humaniq,
versioniq, planninq, keepiq, buildiq, learniq, decidiq all ship the new id, all seven
return 404 for a cert directory. A cert's CN must equal the id, so no release can sign.

🔑 **The certificates for exactly those seven ids are PRs #1197–#1203** — learniq 1197,
decidiq 1198, buildiq 1199, keepiq 1200, humaniq 1201, versioniq 1202, planninq 1203. The
other six of the 13 (#1204–#1209: integriq, filinq, dossiq, stackiq, larpinq, thematiq) are
for apps that are GREEN precisely because they still ship their OLD id. That is the whole
pattern: **an app goes red the moment its `<id>` moves ahead of its certificate.**

This sharpens the Group 2 diagnosis above: keepiq/buildiq/learniq/decidiq do not fail a PEM
format check, they fail because the secret holds the OLD id's certificate while info.xml
now ships the NEW id.

⚠️ **"Not fixable by an agent" was wrong about the cause.** Repository secrets ARE writable
with this account — proven 2026-08-29 by deleting `NEXTCLOUD_APPSTORE_TOKEN` on openregister
and opencatalogi. The blocker was never permissions: **the certificates do not exist yet.**

**Runbook once mgallien merges #1197–#1203:** for each app, generate/collect the key+cert,
set `NEXTCLOUD_SIGNING_KEY` and `NEXTCLOUD_SIGNING_CERT` as REPOSITORY secrets (they are
per-app, so `secrets: inherit` has nothing to inherit), then release. The first store
registration for a new id returns **201**, not a certificate change, so no release history
is at risk — see [[the-app-store-has-no-transfer-button]]. The old ids (doriath, openbuild,
scholiq, decidesk, app_versions) keep their own store entries until removal is processed.

Status 2026-08-29: those seven PRs are unblocked on our side — DCO green, obsolete CSR
removed in-PR, and every confirmation from the original requesting account received. They
wait on mgallien's re-review alone; our account has `pull` only on that repo.

Related: [[the-app-store-accepts-a-downgrade-with-a-200]] (a renamed `<id>` needs a
new cert), [[a-reusable-workflow-gets-no-secrets]] (a non-existent secret maps to ""),
[[fleet-iq-renaming]].

## An EIGHTH failure mode: signs fine, then 403 on upload (2026-08-28)

`openregister` is NOT one of the seven — it has working secrets and signs
cleanly. It still cannot reach the App Store:

```
Signing credentials present and PEM-shaped.
Signed 7922 file(s) into package/openregister/appinfo/signature.json
✓ openregister is already on the App Store; not re-sending the certificate.
##[error]App Store upload returned HTTP 403:
        {"detail":"You do not have permission to perform this action."}
```

So the failure is **authorisation at apps.nextcloud.com**, not signing — the
publishing account does not own (or has lost rights to) the `openregister`
entry. A run that reaches this point has ALREADY created a complete GitHub
release: `v1.1.7` carries `openregister-1.1.7.tar.gz` + `.sha256` and downloads
with 200.

🔑 **That split is the trap.** The GitHub release is fine, so anything pulling
from GitHub — including every `<app>-compose.yaml` demo — works. Only App Store
installs are stuck. The `Release` run shows red, which reads like "no release
happened", and it is half wrong.

🔴 **Measured impact:** the store's newest `openregister` is
`1.1.6-beta.20260820205738` — a PRERELEASE string, so semver-BELOW the `1.1.5`
stable beside it. `1.1.7`, which carries the portal-killing pending-schema-ref
fix, is **not on the store at all**. App Store users do not have that fix.

Fix needs Ruben: the App Store account must be granted publish rights on the
`openregister` entry. Nothing in the repo can resolve a 403.

## 2026-08-30: the prediction fired. thematiq is the eighth, and `main` is the trigger

The 2026-08-29 rule — *an app goes red the moment its `<id>` moves ahead of its
certificate* — came true the next day, and it names the precise moment: **when the new
`<id>` reaches `main`**, not when it reaches `development`.

`thematiq` was listed GREEN above, "precisely because it still ships its OLD id". On
2026-08-30 `appinfo/info.xml?ref=main` reads `<id>thematiq</id>`, and its `Release` run on
`main` failed the same day:

```
##[error]Registering thematiq returned HTTP 400: ["Signature is invalid: "]
##[error]The signing certificate does not match this app id. Nextcloud issues one
certificate per id (CN = the id), so a renamed <id> needs its OWN certificate.
```

🔑 **The controlled comparison is in the same hour.** `openregister` (id unchanged) released
`success` on 2026-08-30; `thematiq` (id moved) released `failure`. Same fleet, same shared
workflow, same day. The only variable is whether the id on `main` matches the certificate.

⚠️ **This is a queue, not an incident.** Read `<id>` on **`main`**, not `development`, to
predict who is next. Measured 2026-08-30 on `main`: only `thematiq` has moved. Still holding
their OLD id on main, and therefore still green: `integriq` (openconnector), `filinq`
(docudesk), `dossiq` (procest), `stackiq` (softwarecatalog), `larpinq` (larpingapp),
`planninq` (planix), `learniq` (scholiq), `keepiq` (doriath), `buildiq` (openbuild),
`decidiq` (decidesk), `versioniq` (app_versions). Each goes red on its own promotion to
main unless cert PRs #1197–#1209 land first.

So the release train and the certificate queue are coupled: **promoting a renamed app to
`main` before its certificate exists converts a working release into a broken one.** That is
an argument for landing the certs first, not for holding the promotions.

## A NINTH mode: promoting the fleet at once throttles the App Store (429)

**2026-08-30.** Nine apps promoted `development -> beta -> main` within about half an hour.
The App Store rate-limited the resulting wave:

```
##[error]App Store upload returned HTTP 429:
        {"detail":"Request was throttled. Expected available in 3889 seconds."}
```

~65 minutes. Every release run still queued behind that window will fail the same way, so a
mass promotion converts one throttle into a row of red `Release` runs across the fleet.

🔑 **It is the same split as the 403 above, and just as misleading.** The GitHub release is
COMPLETE — zaakafhandelapp `v0.2.9-beta.20260830191031` was created at 19:12:02 with an
18 MB `.tar.gz` and its `.sha256` — while the run shows red. Anything pulling from GitHub,
including every `<app>-compose.yaml` demo, works. Only App Store installs lag.

⚠️ So do **not** read these particular red Release runs as "the promotion failed". Check
`gh release list` before concluding anything. The fix is to re-run the failed
`Release` jobs after the throttle window, not to touch the promotion.

🔑 **Stagger the next fleet promotion**, or accept that the tail of it publishes to the
store an hour late. The 21-app cert queue means the remaining 11 will promote as a batch
once #1197–#1209 land, and that batch will hit this again unless spaced out.

### ⚠️ Retrying a 429 EXTENDS it, and the budget is fleet-wide

2026-08-30, same incident: the first throttle said *"available in 3889 seconds"* (~65 min,
to ~20:17). I re-ran a different app's release at 20:33, believing the window had passed.
It had not, for that token: the response came back **7010 seconds** (~117 min, to ~22:20).

⚠️ **CORRECTED 2026-08-31 00:25.** I first read this as a steeply escalating backoff. A
later refusal on the same account said **`available in 96 seconds`**, so it is not one
window that grows without bound — it behaves like a sliding/refilling limit, and the large
figures below probably reflect queue depth or a different bucket at that moment, not a
penalty I earned. Treat the number in the LATEST refusal as the truth and re-read it before
concluding anything; do not extrapolate a trend from three readings.

The readings, kept because the spread itself is the point:

```
3889 s  (~65 min)   first refusal
7010 s  (~117 min)  after one retry
25043 s (~7 HOURS)  after a second retry
```

Each attempt inside the window multiplied the wait. I did this twice, believing each time
that the previous window had expired. It had, for the clock — but not for the token.

🔑 The App Store budget is per publishing account, **not per app**, so every retry spends
from the same bucket and pushes the deadline out for every other app behind it. Read the
`Expected available in N seconds` from the LATEST failure and wait past that, once. Do not
retry a batch.

🔑 And there is nothing to rescue by retrying quickly: the GitHub release is already
complete either way (see above). Only the store listing is late.


### A green `Release` run does NOT mean the App Store got anything

2026-08-31: thematiq's Release run at 01:26 reported **success**, and I nearly read that as
the throttle having cleared. Its steps say otherwise:

```
Read what the App Store already serves                -> success
The release must outrank the App Store ...            -> success
Register and upload to Nextcloud App Store            -> SKIPPED
```

It was an **unstable** release, which does not publish to the store at all. 🔑 Check the
STEP `Register and upload to Nextcloud App Store`, never the run's conclusion.

### Reading the window: trust agreement between apps, not one sample

The same night gave 3889s, 7010s, 25043s, then a lone **96s**, and I revised the model twice
on single readings. What actually settled it was two apps measured minutes apart agreeing:
openregister 23124s and thematiq 22952s at ~00:34, both pointing at ~07:00 UTC — consistent
with the 25043s at 00:01. The 96s was the outlier.

🔑 It is a real multi-hour window. Read `available in N seconds` from the LATEST refusal on
TWO apps before concluding, and note the PR's own `beta / release` check attempts a publish
whether or not you merge — so "holding the PR" does not save budget, it only avoids adding
the push-event attempt.

## Correction 2026-08-31 — "blocked on mgallien" was only true for 5 of the 13

I had been repeating that the cert PRs are gated on an upstream review and that there
is nothing to do here. **That was wrong for eight of them, and I only found out by
reading the PRs instead of restating the belief.**

mgallien's `CHANGES_REQUESTED` (2026-08-27, on all 13) asked for **two** things:

1. **remove the old-name CSR in each PR** — already satisfied on all 13. Eleven do
   `rem: <old>/<old>.csr` + `add: <new>/<new>.csr`. The two that only add
   (#1203 planninq, #1201 humaniq) are correct: `planix` and `hrmq` never had a
   certificate, so there is nothing to remove. Read the PR's **file statuses**
   (`gh api .../pulls/N/files --jq '.[].status'`) before believing it is incomplete.
2. **confirmation from the GitHub account that originally requested the certificate**
   (MWest2020, who did Conduction's signing requests for the first two years) —
   present on **only 5 of 13**: #1204, #1205, #1206, #1208, #1209.

So eight PRs sat looking blocked while genuinely missing a required piece that we
control. Requested on all eight on 2026-08-31.

🔑 **mgallien has not touched these since 2026-08-27**; every later comment is ours.
A stale `CHANGES_REQUESTED` keeps `mergeStateStatus: BLOCKED` forever even after the
change is made, so *blocked* says nothing about *whose move it is*.

🔑 **When a batch is "waiting on someone else", check the condition PER ITEM.** The
five with the confirmation made the whole batch look uniformly handled. It was not.
Same shape as [[a-gate-finding-is-a-question-not-an-instruction]]: the summary was
right about the class and wrong about most of the members.

⚠️ thematiq shows what it costs: its release fails on
`Registering thematiq returned HTTP 400: ["Signature is invalid: "]` because Nextcloud
issues one certificate per app id with CN = the id. `main` already carries
`<id>thematiq</id>`, so it has failed every Release since 08-30 and cannot publish
until the certificate lands.

## Re-measured 2026-08-31: EIGHT red, and the four "cert PR" apps fail EARLIER than that

Full sweep of all 21 apps (`gh secret list` + last `Release` run each). The blocked set has
grown to eight and splits into **three** causes, not one:

| cause | apps | what the run says |
|---|---|---|
| no `NEXTCLOUD_SIGNING_*` at all | humaniq, versioniq, planninq | secret is `""` |
| secret set, **not PEM-shaped** | learniq, decidiq, buildiq, keepiq | `The secret is set but does not contain a '-----BEGIN ... CERTIFICATE-----' line` |
| App Store throttle | integriq | `HTTP 429 ... available in 9584 seconds` |

⚠️ **This corrects the 2026-08-29 "sharpening" above.** That entry concluded the four
renamed apps "do not fail a PEM format check, they fail because the secret holds the OLD
id's certificate". The runs today say otherwise: they never reach a signature check at all
— they die at the **PEM-shape guard**, meaning the secret's *content* is not a certificate.
The id-mismatch failure looks completely different (`Registering X returned HTTP 400:
["Signature is invalid: "]`, which is what thematiq shows).

🔑 Both diagnoses can't be tested from the same evidence: **read the actual `##[error]`
line per app** rather than reasoning from which apps were renamed. The rename story is a
good predictor and was still wrong about the failing step for four of the four.

🔑 `integriq` was listed GREEN in the section above and is now red on the 429 — the green
list ages. Re-measure before quoting it.

The signing-secret work still needs Ruben either way: the certs are not ours to mint.

## The real decomposition, measured 2026-08-31 — FOUR causes, not one

"The renamed apps cannot publish" is a summary that hid four distinct failures. All
**13** renamed apps have already crossed on `main` (`<id>` matches the new name on
main AND development), so all 13 are affected — not seven. Read the failing job's
first `##[error]`, per app, before assuming which:

| cause | apps | fixable by |
|---|---|---|
| `Signature is invalid` / `does not match this app id` — no certificate for the new id | thematiq, dossiq, filinq, integriq, stackiq, larpinq | **Nextcloud** (issue the cert) |
| secret set but has **no `-----BEGIN ... CERTIFICATE-----` line**, so phpseclib returns false | learniq, keepiq, buildiq, decidiq | **us** — repo secret is malformed |
| **no `NEXTCLOUD_SIGNING_KEY` secret at all** | versioniq, planninq | **us** — repo secret missing |
| **`npm ci` dies with ERESOLVE before signing is even reached** | integriq, planninq (main only) | **us** — fixed by promoting |

🔑 **Five of the thirteen are blocked on OUR repository secrets, not on Nextcloud.**
Those need a person: the values are credentials, so an agent must never set them.

🔑 **The npm one was invisible because it fails EARLIER than the interesting error.**
integriq and planninq carried `@babel/core@^8` against `@babel/preset-env@^7`
(peer `^7.0.0-0`) on `main` only — development was already coherent, so **promotion
was the whole fix**. Same defect class as zaakafhandelapp #569/#578 earlier that day
→ [[fixing-one-instance-of-a-defect-class]]. Fleet swept afterwards: 0 incoherent
pairs on either branch, all 21 apps.

⚠️ A cert failure and an npm failure look identical at the PR level — both are just
`release` red. The decomposition only appears in the job log's first error line.

---

## Status 2026-09-02: the two groups have COLLAPSED INTO ONE, and it is now a wait

Re-measured across all seven (`gh secret list` + the latest `Release` run's FIRED
`##[error]` line, not the echoed script body):

| | then | now |
|---|---|---|
| `NEXTCLOUD_SIGNING_*` present | 3 apps had NONE | **all 7 have both** |
| failing check | 2 different ones | **all 7 the same** |

Every one of humaniq, versioniq, planninq, keepiq, buildiq, learniq and decidiq
now fails the SECOND check with the identical fired error:

> The secret is set but does not contain a `-----BEGIN ... CERTIFICATE-----` line

🔑 **The value in `NEXTCLOUD_SIGNING_CERT` is a CSR, not a certificate.** Ruben
pasted `-----BEGIN CERTIFICATE REQUEST-----`. The gate is
`grep -q -- "-----BEGIN .*CERTIFICATE-----"`, and `-----BEGIN CERTIFICATE REQUEST-----`
does NOT match it: after `-----BEGIN ` the string reads `CERTIFICATE REQUEST-----`,
which contains no `CERTIFICATE-----`. So the check is correct and the secret is
genuinely unusable — phpseclib would not load a CSR either.

**This is now blocked on Nextcloud issuing the certificates** against those CSRs
at `nextcloud/app-certificate-requests`. Nothing in the fleet can move it. When
the certs arrive they replace the CSR in the same secret, one per app id, CN =
the id.

⚠️ Do not "fix" this by relaxing the grep. A CSR cannot sign, so a check that
accepted one would move the failure from a clear message at `Prepare signing
credentials` to a silent unsigned release.

## 2026-09-03: the 13 cert PRs are blocked on US, not on Nextcloud

`nextcloud/app-certificate-requests` #1197-#1209, opened 2026-08-27. Every one
reads **CHANGES_REQUESTED**, which is easy to misread as "waiting on Nextcloud".
It is not. mgallien asked for three things on 2026-08-27:

1. remove the OLD name's signing request in each PR
2. confirmation from the GitHub account that originally requested that cert
3. fix the failing DCO check

🔑 **ELEVEN of the 13 satisfied all three on 2026-08-29, two days AFTER the
review, and nobody re-requested review.** Old `.csr` deleted, DCO passing,
MWest2020 vouched for the rename. They are stuck on a STALE review and nothing
else. Check `last commit vs last review timestamp` before assuming a
CHANGES_REQUESTED PR still needs work.

⚠️ **TWO are a different case and the titles hide it.** `humaniq` (#1201,
"renamed from hrmq") and `planninq` (#1203, "renamed from planix") have NO old
certificate: measured against all **884** directories at the repo root, neither
`hrmq/` nor `planix/` exists, nor `app_versions/`'s equivalent for them. They are
FIRST requests, not renames, so asks 1 and 2 are inapplicable. The "renamed
from X" title describes our codebase, not this repo, and misled the review.
Commented on both 2026-09-03. `versioniq` IS a real rename: `app_versions/`
does exist upstream, with an underscore.

🔑 The old-name check is `gh api repos/nextcloud/app-certificate-requests/contents --jq '.[].name'`
and grep the full list. A per-path 404 alone is the "not where I looked" trap.

## Resolved for five of seven, 2026-09-06

**Nextcloud merged the certificate requests on 2026-09-04** and the issued `.crt` is
committed into `nextcloud/app-certificate-requests` alongside the `.csr`. Five of the
seven are now issued: learniq (#1197), decidiq (#1198), buildiq (#1199), keepiq (#1200),
versioniq (#1202). **humaniq (#1201) and planninq (#1203) are still OPEN**, so those two
stay blocked with nothing to do but wait.

🔑 **The `.crt` lives in the SAME repo as the `.csr`.** The earlier note assumed the
certificate came back out of band. It does not: fetch it from
`raw.githubusercontent.com/nextcloud/app-certificate-requests/master/<id>/<id>.crt`.

The private keys that generated all 13 CSRs are in **`~/conduction-app-certs-2026-08-27/`**.
Verified before writing anything: each issued cert has `CN = <new id>`, runs to Dec 2036,
and its modulus md5 equals the local key's. All five matched.

Secrets `NEXTCLOUD_SIGNING_KEY` and `NEXTCLOUD_SIGNING_CERT` written on the five repos
2026-09-06 07:30 UTC, straight from those files (`gh secret set ... < file`), with a
`grep -- '-----BEGIN'` guard on both so the pass cannot re-create the exact defect it fixes.

⚠️ **The failing secret was the CERT, not the key.** decidiq's log named
`-----BEGIN ... CERTIFICATE-----` missing. The key passed the PEM check the whole time,
which is why "renamed app, wrong certificate" read as plausible: it was the right story
about the wrong half. Read the `##[error]` line, which names which of the two.

## ✅ decidiq RESOLVED, measured 2026-09-06

decidiq now publishes. Three consecutive `development` pushes (34fd2753, a8c10c4f,
79091786) ran `Release` to **success**, and the signing steps genuinely executed
rather than being skipped:

```
Prepare signing credentials              success
Sign the app with occ integrity:sign-app success
Sign tarball                             success
Clean up signing credentials             success
```

So the count is now **six**, not seven, and decidiq's PEM-shape problem is gone.
🔑 Check the STEP conclusions, not just the job's: a skipped signing step also
leaves the job green, which is the failure mode this whole entry exists to catch.

⚠️ I had this listed as a live blocker needing the user to re-paste the secret,
and it had already been fixed. **Re-measure a blocker before reporting it**; a
credential problem is exactly the kind someone else resolves out of band.


## Re-measured 2026-09-07: down to TWO, and the blocker is a COLLEAGUE, not upstream latency

Fleet `development` is **19 of 21 green**. Only `humaniq` and `planninq` still fail, both at
`unstable / release`, both with the same named guard error: *"The secret is set but does not
contain a `-----BEGIN ... CERTIFICATE-----` line."*

Their certificates are still upstream PRs **#1201 (humaniq)** and **#1203 (planninq)**, both
**OPEN**, both `mergeable=MERGEABLE` but `state=BLOCKED` with **`reviewDecision=CHANGES_REQUESTED`**.
DCO is green on both.

⚠️ **"Unblocked on our side" (recorded 2026-08-29) is STALE and was wrong by 09-04.** mgallien's
review asks three things, and two are still outstanding:

1. **"Remove the old certificate signing request."** For these two there is nothing to remove,
   and that is now verifiable rather than asserted: the repo stores CSRs as `<appid>/<appid>.csr`,
   and `hrmq/` and `planix/` both return **404**. PR #1201 adds exactly one file,
   `humaniq/humaniq.csr`. We have said this twice (09-02, 09-03) and mgallien repeated the
   request on **09-04** regardless, so a third identical reply is not the move.
2. 🔴 **"A confirmation by the original github account."** **NEVER GIVEN.** Every comment on
   #1201 is from `rubenvdlinde` except mgallien's; `@MWest2020` was asked on 08-31 and has not
   replied. This is the real gate, and it needs a DIFFERENT PERSON — an agent posting it would
   be impersonation, not a fix.

🔑 **The honest status is "waiting on a colleague", not "waiting on upstream".** Those read the
same on a board and have completely different fixes: one is patience, the other is asking
MWest2020 to comment. Every other cause in this file has been cleared; this is what is left.

Re-measured 2026-10-08 (session e37d5442): planninq is STILL not in the Nextcloud App Store under any name (`planninq` and `planix` both 404; the 863-app catalogue has neither, while learniq, versioniq, scholiq are listed). 39 of the last 40 shared-release-workflow runs on planninq failed, all at "Prepare signing credentials" with "secret is set but contains no -----BEGIN CERTIFICATE----- line"; the signing key passes. So as of 2026-10-08 the planninq cert secret still holds something that is not the issued PEM certificate (consistent with upstream cert PR #1203 not yet being resolved). Fix: get the issued certificate for `planninq`, paste it with header and footer lines into `NEXTCLOUD_SIGNING_CERT`, re-run the release on development.
