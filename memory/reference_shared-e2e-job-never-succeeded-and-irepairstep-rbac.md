---
name: shared-e2e-job-never-succeeded-and-irepairstep-rbac
description: "The shared quality workflow's E2E Tests (Playwright) job has never recorded a single success anywhere in the fleet. ⚠️ CORRECTED 2026-08-02: the IRepairStep-RBAC half of this memory was WRONG — sessionless seeding works via saveObject(_rbac: false)"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-02T08:15:10.044Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

2026-08-01, found finishing planix's CI.

## 1. The shared Playwright job has never worked — anywhere

Enabling `enable-playwright: true` in the shared `ConductionNL/.github` quality workflow
buys a **permanently red job, not signal**. Verified across 9 repos × ~25 recent runs each:

| repo | conclusions seen |
|---|---|
| planix | 1 failure, 1 skipped |
| openconnector | 4 failure, 1 cancelled |
| openregister | 1 cancelled, 6 skipped |
| openbuild, launchpad, larpingapp, petstore, portaliq | skipped only |

**Zero `success` in the entire sample.** Two known blockers:

- the workflow serves NC from single-threaded `php -S 0.0.0.0:8080`, so `globalSetup` times
  out on `input[name="user"]` — API calls answer, *page loads* stall;
- the register never imports (below), so there is nothing to test against.

⚠️ `playwright-test-path` and `playwright-seed-command` **are** valid inputs (an agent
claimed otherwise, then retracted). They are simply unnecessary when specs live in the
default `tests/e2e`.

## 2. 🔴 `IRepairStep` seeding is denied by OpenRegister RBAC on a fresh install

`occ app:enable <app>` runs repair steps **with no user session**. OpenRegister's RBAC then
refuses:

> Failed to import configuration for app planix: User 'Anonymous' does not have permission
> to 'create' objects in schema 'Label'

So the register never imports on a clean instance — no schemas, nothing for a seeder to write
into. **Any app that seeds via an `IRepairStep` has a broken fresh-install path**, and it only
looks fine on long-lived dev boxes that already hold the objects. Same shape as
[[e2e-silently-targeted-shared-nextcloud-container]]: green because of state nobody created
in this run.

## 3. 🔑 The mocking trap that killed 6 PHPUnit legs at once

`getMockBuilder(\stdClass::class)->addMethods([...])` generates the added methods with **no
declared parameters**. Every *named* argument in production code then raises
`Error: Unknown named parameter` — `find(id:)`, `saveObject(object:, register:)`. It presents
as one "failure" plus several errors, and the controller's `catch (\Throwable)` turns the
first into a bland `500 !== 201`.

🔴 **The deeper sibling: a STUB more permissive than the real class makes tests pass for the
WRONG REASON.** opencatalogi's `tests/Stubs/…/ObjectEntity.php` declared the magic getters
explicitly and had `jsonSerialize()` return its payload verbatim; the **real**
`ObjectEntity::jsonSerialize()` *overwrites* `$object['@self']` from declared properties. A
hand-crafted `@self` survived locally, was discarded in CI → **42 errors + 2 failures**, and
two tests had been green for the wrong reason. A stub must be **strictly more faithful, never
more permissive**. 🔑 **Green locally + red in CI → suspect the stub before the code.**
🔑 Prove blame with a **decisive control**: mount the base branch's files read-only over the
tree and re-run. Reproducing with zero branch code exonerates the branch.

🔑 **The production calls were correct; the double was wrong.** Do not "fix" the caller.
Mirror the real signatures in a hand-written double. planix: 111 tests / 471 assertions green.
Contrast with the genuine `searchObjects(filters:)` defect, where OR really has no `$filters`
parameter — see [[or-objectservice-api]].

## 4. The epistemic error worth keeping

The agent saw planix, procest and docudesk failing identically and read it as independent
corroboration that the shared workflow was broken. All three had inherited the **same**
org-rename fault — **correlated evidence dressed up as a control**. The missing question was
*"does this workflow pass anywhere?"* See
[[fleet-ci-dead-two-months-wrong-org-ref]], [[spec-wording-a-noop-satisfies]].

---

## ⚠️ CORRECTION 2026-08-02 — the IRepairStep/RBAC half of this was WRONG

I wrote that "every IRepairStep-seeded app has a broken fresh-install path"
because repair steps run with no user session and OR RBAC denies them. **That is
not true, and I repeated it into a handoff doc and a subagent briefing before it
was checked.**

Measured on the running instance:

    hermiq repair steps calling saveObject(..., _rbac: false)   13
    SeedHydraTriageFlow uses it (lines 200, 386)                yes
    system-owned rows in the agentflow schema (_owner=__system__) 1   <- it worked

`saveObject()` takes `_rbac: false` precisely for this. Sessionless seeding is a
SOLVED problem with an established idiom used 13 times in one app.

🔑 **What actually happened**: I hit
`User 'Anonymous' does not have permission to 'create' objects` while seeding by
hand from `php -r`, and generalised one failing call into a fleet-wide
architectural defect. The call failed because I did not pass `_rbac: false` —
not because the mechanism is broken. The correct fix for a script is either
`_rbac: false` or `IUserSession::setUser()`; both work.

**How to apply:** an error message tells you THIS call failed. It does not tell
you the capability is impossible. Before generalising one denial into a
systemic claim, grep for how existing code does the same thing — 13 working
examples were one grep away. See [[spec-wording-a-noop-satisfies]] on
absence claims manufactured by a wrong lookup.
