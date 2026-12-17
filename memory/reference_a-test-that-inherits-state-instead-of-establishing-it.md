---
name: a-test-that-inherits-state-instead-of-establishing-it
description: "Three e2e runs over IDENTICAL code gave three different answers — a leaked grant decided the refusal baseline, and a dead fixture uid wore the guard's own refusal message."
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-27T05:08:08.338Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

Running openregister's three delegation e2e suites back to back against merged
`development` produced **18 passed → 8 failed → 2 failed over identical code**
(2026-08-27, #2901). Nothing was wrong with the code or the assertions. The
suites were **inheriting state instead of establishing it**, and each of the two
causes is a shape that can make a suite pass for the wrong reason.

## 1. A leaked grant decides the refusal baseline

Every delegation suite opens by asserting the save is REFUSED — that baseline is
the thing the later "and now it saves" assertion is measured against. **Grants
outlive a run.** A suite killed mid-way (a `head` closing the reporter's pipe is
enough to SIGPIPE it before `afterAll`) leaves a `granted` row behind, and the
next run's baseline gets a cheerful `201`.

🔑 **The failing direction was the lucky one.** A leaked *granted* row made the
baseline fail loudly. Had the leak been a *revoked* row, the refusal baseline
would have passed **for the wrong reason** — the suite would have proved nothing
and said `0 failed`.

> A precondition a test depends on is a precondition that test must establish.
> Asserting "X is refused" is only a measurement on an instance you PUT into the
> no-grant state yourself.

## 2. A dead fixture uid wearing the guard's own refusal message

The specs named a partner account: `NEXTCLOUD_OTHER_USER || 'ddauth-alice'`. The
dev instance was rebuilt, the uid stopped existing, and the failure read:

```
"ddauth-alice" resolves to no account you may ask
```

That is **the delegation guard's own refusal sentence**. A rotted fixture is
indistinguishable from the guard correctly refusing a real colleague, and I spent
a diagnosis cycle on the guard before checking `occ user:list`. A hardcoded
fixture uid is a fixture with an expiry date nobody wrote down — **discover it**
from `/ocs/v2.php/cloud/users`, and skip with a sentence naming what went
unverified when the instance has only one account.

## 3. The catch that turned an auth failure into a fixture fact

The first draft of the account probe was `catch { return null }`. When the probe
came back as **Nextcloud's login page — HTTP 200, HTML body, `.json()` throws**,
the catch reported "no second account": **11 specs skipped citing a
single-account instance, and the run said `0 failed`.** An auth failure had put
on a fixture's clothes. See [instrument-if-broken](reference_would-the-instrument-say-the-same-thing-if-it-were-broken.md)
and [skip-absent-vs-broken](reference_a-skip-cannot-tell-absent-from-broken.md) —
this is both at once.

**A probe that cannot answer must SAY so.** It now throws with the status and a
body excerpt.

## The tell

🔑 **Run the suite TWICE back to back before believing either result.** Two
identical answers is the property that was missing; one green run over inherited
state proves nothing. That is now the acceptance bar for these suites.

Related: [fake-validates-query](reference_a-fake-validates-the-query-you-wrote.md) ·
[e2e-vs-edits](reference_an-e2e-run-over-a-tree-you-are-editing-describes-no-commit.md)
