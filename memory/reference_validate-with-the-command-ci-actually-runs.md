---
name: validate-with-the-command-ci-actually-runs
description: "Two fixes bounced in one night because I validated with a weaker command than CI uses — npm install instead of npm ci, and a plausible API seed instead of a UI-openable one"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-21T00:27:00.291Z
  hub: hub_platform
  visibility: public
---

Twice in one session I pushed a fix that passed my local check and failed CI, for the
same underlying reason: **the thing I ran locally was weaker than the thing CI runs.**

## Case 1 — `npm install` is not `npm ci`

I bumped the stylelint family in openbuild and scholiq, validated with
`npm install`, and every frontend job then failed at "Install dependencies":

```
npm error ERESOLVE could not resolve
npm error While resolving: @nextcloud/stylelint-config@3.2.2
npm error Found: stylelint-config-recommended-vue@2.0.0
npm error   peer stylelint-config-recommended-vue@"^1.6.1" from @nextcloud/stylelint-config@3.2.2
```

`npm install` **warns and overrides** a peer conflict. `npm ci` **refuses** it. So a
green `npm install` says nothing about CI. Reproduce with `npm ci` — it fails locally
too, immediately.

Worse, the investigation reversed the conclusion: openbuild and scholiq were already
peer-clean (`vue-config@1.6.1` satisfies the `^1.6.1` pin), so the "fix" was
introducing the violation. **Both PRs closed.** Check whether the app has the problem
before fixing it.

⚠️ Related trap: an app CAN ship the violating combination if its LOCKFILE encodes it
(decidesk, pipelinq, hermiq, larpingapp all run vue-config 2 and pass `npm ci`,
because `npm ci` installs the lock without re-resolving). Green CI there is not
permission to introduce it elsewhere.

## Case 2 — a seed the API accepts but the UI cannot open

To de-couple a doriath e2e test from ambient state I seeded a secret via
`POST /api/v1/secrets` with `{ name, key: btoa('opaque-ciphertext') }`. The API took
it. The UI would not open it:

```
- note "Cannot open secret":
  - paragraph: Failed to load secret
```

The app decrypts client-side, so a placeholder blob is correctly refused and
`.secret-detail__card` never renders. The existing helper had even said so —
*"Skip blocked secrets (their detail renders a 'locked' empty state, not a card)"* —
and I did not take the hint before writing the seed. **PR closed**: the original
failure was intermittent, mine failed every run, which is strictly worse.

## The rule

**Validate with the command the gate runs, against a fixture the product accepts.**
- Dependency changes: `npm ci`, never `npm install`.
- Seeded fixtures: seed the way the APPLICATION creates the thing, not the way the
  API will merely accept. "The POST returned 200" is not "the UI can use it".
- A fix that turns an intermittent failure into a deterministic one is a regression,
  even when its reasoning is right.

Same family as [[a-gate-that-supplies-the-condition-it-tests]] (a probe must reach its subject the way SHIPPING
code does) and [[my-own-checkout-contaminated-my-measurement]] (an experiment and a validation must not share a
working tree).
