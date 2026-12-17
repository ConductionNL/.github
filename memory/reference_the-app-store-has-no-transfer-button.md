---
name: the-app-store-has-no-transfer-button
description: "NC app store ownership moves by RE-REGISTERING the app, not by a transfer button; success is HTTP 204, and a secret key you cannot read can still be used"
metadata:
  node_type: memory
  type: reference
  originSessionId: 95367076-de5f-4bc9-bc7a-2bd5c2b85bb7
  modified: 2026-08-29T17:02:30.654Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

The Nextcloud app store has **no "transfer ownership to user X" button and no
co-maintainer concept**. A colleague looked for both and correctly reported that
neither exists. Ownership moves in the opposite direction from what the UI
suggests:

1. the **current owner** unlocks the app: Account > *Transfer app ownership*
   (`Overdragen app eigenaarschap`). This only lifts a restriction; it names no
   recipient.
2. the **new owner** then registers the app again:
   `POST https://apps.nextcloud.com/api/v1/apps` with
   `{"certificate": <app .crt>, "signature": <sha512 over the app id>}` and
   `Authorization: Token <new owner's API token>`.
3. the app is now theirs and **re-locks automatically**.

The app lands with whichever account owns the token used in step 2, so the token
decides the outcome, not who runs it.

**HTTP 204 is the success code for a transfer.** Per the store's API docs:
201 = registered for the first time, **204 = the app was updated, "either owner
or certificate change"**, 400 = bad signature or revoked cert, 401 = not
authenticated, 403 = not the owner (or still locked). On 2026-08-29 a one-off
workflow accepted only `200|201`, so launchpad's transfer went through and the
job still reported **failure**. The API succeeded; the gate's own predicate was
wrong. See [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

**You do not need the `.key` file.** A GitHub Actions secret cannot be read back,
but it can be *used* by a workflow in that repo, and every fleet app already
carries `NEXTCLOUD_SIGNING_KEY` + `NEXTCLOUD_SIGNING_CERT`. So the transfer runs
without anyone handing over a private key. `workflow_dispatch` needs the file on
the default branch, so use `on: push: branches: [<temp branch>]` and delete the
branch afterwards.

**The normal release pipeline cannot do this for an existing app.** The strict
shared `release.yml` skips registration whenever the catalogue already knows the
app id, so it never fires the call a transfer needs. `release-beta.yml` always
attempts registration, so a beta release *does* transfer an unlocked app as a
side effect.

**Posting a DIFFERENT certificate deletes every existing release** (their
signatures stop validating). Posting the same cert changes only the owner:
launchpad and portaliq kept their releases through the 2026-08-29 transfer,
verified against `apps.nextcloud.com/api/v1/apps.json`.

**403 "Only the app owner is allowed to update the certificate" is an OWNERSHIP
error, not a certificate error.** It is what the store returns when the CI token
belongs to an account that does not own the app. On 2026-08-04 it was read as a
broken certificate, so fresh certs were requested for openregister and
opencatalogi (nextcloud/app-certificate-requests#1136, #1137) and issued on
08-17. They were never registered and must never be: adopting one would delete
all 7 releases of each app. The real fix was publishing with the owning account.

**The fleet runs on ONE org token.** The repo-level `NEXTCLOUD_APPSTORE_TOKEN`
overrides on openregister and opencatalogi were deleted 2026-08-29, each proven
redundant by a probe returning 204 (a repo secret always shadows the org one, so
deleting is the only way to address the org value). Rollback is a paste from
apps.nextcloud.com > Account > API token. The store issues **one token per
account**, so regenerating it invalidates every copy in every secret.

Guard added 2026-08-29 to the shared `release-beta.yml` and `release-stable.yml`
(ConductionNL/.github#640): compare the repo cert against the catalogue before
POSTing, refuse on mismatch, register when absent, fail closed when the
catalogue cannot be read.

Related: [[hub_platform]].
