---
name: the-app-store-accepts-a-downgrade-with-a-200
description: "apps.nextcloud.com has NO version-ordering rule, so publishing a version lower than the one it already serves succeeds with HTTP 200 and is then never offered to anyone"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1dc07e4d-ce7a-43ea-9609-e468fcb93429
  modified: 2026-08-27T17:12:55.829Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

**`apps.nextcloud.com` will happily accept a version LOWER than the one it already
serves.** `nextcloudappstore/api/v1/views.py::_check_permission` validates only
that the app exists and that your token owns it. There is no monotonicity check
anywhere in the upload path.

So a downgrade is not a rejection — it is a **silent no-op**: HTTP 200, the
release is stored, and it is then never offered to anyone already on a higher
version. Nothing in CI, the API response, or the store UI says anything is wrong.
The only place it can be caught is *before choosing the number*, by reading what
the store already holds.

🔑 **Read `/api/v1/apps.json`** — the unfiltered catalogue. Do NOT use
`/api/v1/platform/<v>/apps.json`: it drops releases that do not match that
platform's requirements, so the max it reports can be BELOW the true max, which
reintroduces exactly the downgrade you were trying to prevent. (Verified
2026-08-27: apps.json agreed with the union of three platform files on 18/18
fleet ids.) It 302-redirects, so `curl` needs `-L`.

🔑 **A release's `<version>` is not the whole story — `isNightly` is a separate
axis.** Beta uploads go up with `nightly: true`; stable with `false`. Take the
max across BOTH when deciding what you must outrank. Semver ordering applies:
`1.0.10-beta.2` < `1.0.10`, and `0.4.0-beta.2` > `0.4.0-beta.1`.

## The store is keyed on the app id, and the certificate is per id

🔴 **Renaming `<id>` in `appinfo/info.xml` creates a BRAND NEW store entry.** The
old entry keeps its versions and its users; nothing links them. Two consequences
that both bite silently:

1. The version line **restarts from nothing** — filinq was about to publish
   `0.0.40` while `docudesk` sat at `0.1.0-beta.3`. See
   [[the-app-id-channel-inventory]] and [[a-cross-app-id-reference-is-a-runtime-lookup]].
2. **The signing certificate does not transfer.** Nextcloud issues one cert per
   app id with `CN = <the id>`, so signing the new id with the old cert gives
   `400 ["Signature is invalid: "]`. A new cert must be requested via a PR to
   `nextcloud/app-certificate-requests` and merged by Nextcloud — days, not
   minutes. Check `gh api repos/nextcloud/app-certificate-requests/contents/`
   for whether an id has one at all.

## Two other failure shapes seen on the same fleet (2026-08-27)

- `403 {"detail":"You do not have permission to perform this action."}` /
  `403 {"detail":"Only the app owner is allowed to update the certificate"}` —
  the `NEXTCLOUD_APPSTORE_TOKEN` account is not the owner/co-maintainer of *that
  app*. It is **per app**, not per token: the same token owned opencatalogi and
  not openregister.
- `429 {"detail":"Request was throttled. Expected available in 62877 seconds."}`
  — `POST /api/v1/apps` is the **certificate-update** endpoint and is rate
  limited hard (~17h lockout). Do not call it on every release "because it's
  idempotent"; ask the catalogue whether the id already exists.

⚠️ All of this was invisible for weeks because the shared release workflow
reported a failed upload as `::warning::` and exited 0 — 18 of 21 apps recorded
**green releases while publishing nothing**. See [[a-verification-step-that-only-warns-is-not-a-check]].

## `apps.json` is a CACHED SNAPSHOT, not the live catalogue (2026-08-29)

After a verified-successful upload, `apps.json` still showed the OLD max and
kept showing it. The upload was fine — the file is static and served with
`cache-control: max-age=14400` and its own `last-modified`, so it lags reality
by **up to 4 hours**. A cache-busting query string does not help; the file
itself is stale.

🔑 **The live surface is the app PAGE**, `https://apps.nextcloud.com/apps/<id>`,
which showed the new version immediately. Use apps.json for the catalogue-wide
sweep, the page to confirm a specific upload landed.

⚠️ This weakens the "read what the store serves" baseline step in the shared
release workflow: the floor it computes can be up to 4h low. Impact is small
because the effective floor is `max(repo version, store baseline)` and the repo
version advances on every release — it only bites when the store is genuinely
AHEAD of the repo, which is the one-time legacy case the step exists for.

## The store PAGE exposes the owner, and the fleet is split

`apps.json` has no owner field and `authors` is "Conduction" for every app, so
it cannot answer "whose token is this". The public page can:

```bash
curl -sL "https://apps.nextcloud.com/apps/<id>" \
  | python3 -c "import re,sys,html;s=sys.stdin.read();m=re.search(r'<h2>Owner</h2>\s*<p>\s*(.*?)\s*</p>',s,re.S);print(html.unescape(re.sub(r'<[^>]+>','',m.group(1)).strip()))"
```

Measured across the fleet: **16 apps owned by Ruben van der Linde**, and exactly
**two — launchpad and portaliq — by Mark West**. Those two were registered by our
own CI on 2026-08-27, and they are precisely the two the org-level
`NEXTCLOUD_APPSTORE_TOKEN` could publish to. So **the org token is Mark's
account**, and it owns only what it created. Every 403 the fleet hit was that,
not a misconfiguration. Robert owns nothing.

🔑 **Whoever registers an id becomes its owner.** The 13 renamed ids
(integriq, filinq, …) are not on the store yet; registering them from CI running
the wrong account would recreate this split 13 more times.

## A dispatched release on `development` proves NOTHING about the store

The upload step is gated `if: inputs.release-type != 'unstable'`, and
`development` produces unstable. A `workflow_dispatch` there runs 36 steps,
reports **success**, and SKIPS step 34 entirely. Dispatch on `beta`.
See [[a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction]] and
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

## ⚠️ `apps.json` LAGS ~13 MINUTES — and I got there via TWO wrong turns

**Measured properly 2026-08-29.** openregister published
`1.1.10-beta.20260829221810` at ~22:20 UTC. Polling `apps.json` once a minute
with a real semver comparator:

```
22:23 .. 22:32  present=no
22:33:29        present=YES        # ~13 minutes
```

So the catalogue genuinely trails the upload by roughly a quarter of an hour.

### The part worth remembering is how I got it wrong TWICE

1. **I "found" the lag with a broken instrument.** I took the max with
   Python's `sorted()` on version STRINGS, where `'1.0.9' > '1.0.15-beta...'`
   because `'9' > '1'` at the fourth character. The release was in the file the
   whole time. I wrote the finding into memory as measured fact.
2. **Then I over-retracted.** On spotting the sort bug I concluded "there is no
   lag" and rewrote the entry to say so — *without re-measuring*. Also wrong.

🔑 **A broken instrument can still reach a TRUE conclusion.** Finding the bug
tells you the evidence was worthless; it does not tell you the answer is the
opposite. **Fix the instrument, then RE-MEASURE.** Inverting the conclusion is
just a second guess wearing the costume of a correction.

🔑 **Never rank versions as strings** — `sort -V`, `packaging.version.parse`, or
an explicit semver key. I made this exact mistake a THIRD time an hour later
while reporting the app page (`sort -u | tail -2` → `1.1.5 1.1.8`, hiding
`1.1.10-beta`). It is the single most repeated error of the session.

### What it means for the release workflow

The baseline step reads `apps.json`, so within ~13 minutes of a publish it can
read a version BELOW what the store serves. It is not a live downgrade bug: the
workflow takes `max(version computed from the repo, store baseline)` and a
release bumps `appinfo/info.xml`, so the repo's own value normally wins. It
under-corrects only when the repo version is genuinely BEHIND the store — the
original Codeberg→GitHub defect this file is about. Verified sound in
production: openregister read `max 1.1.8` and published `1.1.10-beta`.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]] ·
[[a-clean-bisect-can-point-at-a-no-op-commit]] ·
[[i-measured-the-wrong-version-three-times]]
