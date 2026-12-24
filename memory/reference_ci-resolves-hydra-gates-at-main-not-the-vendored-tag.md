---
name: ci-resolves-hydra-gates-at-main-not-the-vendored-tag
description: the shared workflow defaults hydra-gates-ref to @main, so a locally-vendored tag can pass a gate that CI fails, and vice versa
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  visibility: public
---

Apps deliberately set **no** `hydra-gates-ref`. The shared workflow defaults it
to `@main`, and `code-quality.yml` is itself consumed at `@main`, so both sides
move together. openregister's own comment explains the history: 22 repos sat on
v1.0.1 with 16 gates dead while every one reported PASS (.github#159).

🔑 **So the vendored `composer` copy is NOT what CI runs.** `gate-67`
(`openregister-contract-parity`) compares `lib/Contract/` against
`hydra-gates/contracts/` **from .github main**. Locally the vendored v1.15.0
copy matched and the gate passed; CI failed, because .github main had moved
hours earlier (#689 mirrored `ObjectServiceInterface`'s run-scoped lock
parameters).

🔑 When a gate fails only in CI, diff against
`gh api repos/ConductionNL/.github/contents/hydra-gates/… ?ref=main`, not
against `vendor/`.

🔑 The usual cause is a stale BRANCH, not a stale app: cut a branch, someone
lands a contract change on `development`, and CI tests your branch merged into
the new base. `gh api -X PUT repos/<o>/<r>/pulls/<n>/update-branch` fixes it.

Same day, same change: dossiq's `tests/Stubs/Contract/ObjectServiceInterface.php`
went stale and `StubApiDriftTest` failed all six PHPUnit cells. ⚠️ That test
reads a SIBLING `../openregister` checkout, which in this workspace is another
session's working tree — so it reported the FIX as the drift. Ask the remote.

Related: [[a-stale-vendored-gate-package-invents-failures-and-hides-one]],
[[a-test-reading-a-sibling-checkout-is-not-evidence]].

## 2026-09-05: a gate that did not exist locally, and could not be found by re-running

decidiq PR #1196 failed on `gate-110 migration-version-bump` while a local
`hydra-gates run .` reported **ALL 76 APPLICABLE GATES PASSED**.

The counts are the tell, and they are printed on every run:

| | declared | applicable |
|---|---|---|
| local, lockfile v1.15.0 | 88 | 76 |
| CI, `@main` | **90** | **83** |

Gate-110 was not "failing locally and passing in CI". **It was not in my
package at all**, so nothing about my run could have surfaced it — re-running,
widening the scope, or reading the log more carefully would all have reported
the same green.

🔑 `composer update conduction/hydra-gates` is NOT enough on its own: the
constraint (`^1.14.0`) had already resolved to the newest tag that existed the
first time I ran it. A newer tag (v1.16.0) landed later in the same session.
**Compare the COUNTS between your run and CI's before concluding anything from
a local green** — a smaller applicable count means CI is judging you on gates
you never ran.

What gate-110 actually caught was real and silent: two repair steps added
without moving `<version>` in `appinfo/info.xml`, so `occ upgrade` answers
"No upgrade required." and runs neither. Registered, shipped, never executed.
See [[hub_ci-lies]].

⚠️ The same omission shipped in #1191 (`MigrateMemberOnboarding`) and was
closed **incidentally** by the release-bump PR that merged after it. Luck, not
design: a migration merged without a version bump only runs if some later
commit happens to move the version before anyone upgrades.

## 2026-09-06: the same drift, inverted — a stale local gate FAILED a valid file

First time, local was MISSING a gate CI had, and the false verdict was a PASS.
This time local had an **older schema** than CI, and the false verdict was a
**FAIL**.

Running the gates from `apps-extra/.github/hydra-gates/scripts/` on shillinq
gave `70 PASS / 2 FAIL`. gate-22 (manifest-validation) and gate-53
(effective-manifest-crossref) both reported the *same* 3 violations in
`src/manifest.json`:

    at /:               must NOT have additional properties      (the `store` key)
    at /pages/0/type:   must be equal to one of the allowed values (`store`)
    at /setup/steps/1:  must NOT have additional properties      (`optionsSource`)

All three are shillinq's **store surface**, shipped in `feat(chrome): give
shillinq a Store`. I nearly filed it as "pre-existing: the vendored schema
predates the feature, CI is green because it resolves at `@main`". Half right,
and the half that was wrong mattered.

🔑 **`apps-extra/.github` was 43 commits behind `origin/main`.** `origin/main`'s
`hydra-gates/scripts/schemas/app-manifest-v2.schema.json` already carries
`store` in the root properties AND in the page-`type` enum. Re-validating the
UNCHANGED manifest against that schema: **0 errors**. There was no finding at
all, in the repo or in its history.

    git -C apps-extra/.github fetch -q origin main
    git -C apps-extra/.github rev-list --count HEAD..origin/main   # 43

🔑 **Do that fetch BEFORE reading any gate verdict**, and re-validate against
`git show origin/main:<schema>` rather than the working copy. Nothing in the
gate output hints that the schema is stale: the violation text is identical to
a genuine one.

⚠️ Do NOT `git checkout` to update it. `.github` is shared with every other
session; extract the one file with `git show origin/main:<path>` instead.

🔑 The corroborating signal was there and I should have led with it: **the app's
own `npm run check:manifest` agreed with the stale gate**, because it validated
against the sibling clone's `@conduction/nextcloud-vue` 2.31.1. The checkout at
2.32.0 has `store`. Two instruments agreeing means nothing when both are
pinned behind the feature. See
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

## ⚠️ MEASURED AGAIN 2026-09-09, AND THE MISSING SUBSET IS THE WORST ONE

```
vendored copy in a fleet app   90 declared gates
origin/main                    93
working tree (main + a new gate) 94

in main, absent from the vendored copy:   111  112  113
```

🔑 So `composer gates` and `composer check:strict` **in a fleet app** measure
against a gate set **three smaller than CI's**, and the missing three are the
NEWEST — including both report-only gates, which are precisely the ones nobody
has worked down yet.

**Three paths to "the gates passed", all disagreeing about which gates exist.**
Only `main` is the answer, and only the `COVERAGE: N of M declared gates` block
makes the difference visible.

⚠️ Same day, a related one: a gate that is **not deployed at all** produces the
same green as a gate that passed. A branch's green said nothing about the
findings its own new gate reported, because CI had never run it.
→ [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]]

- 15 Oct 2026, openregister #4641: openregister's own `scripts/check-migration-version-bump.php` looks only at `lib/Migration/`. A new repair step (`lib/Repair/...`) without a `<version>` bump passes locally and fails gate-110 in CI. Run `vendor/conduction/hydra-gates/hydra-gates/scripts/lib/check_migration_version_bump.py` against origin/development before pushing a repair step.
