---
name: a-stand-down-is-where-defects-hide
description: "Every e2e skip removed in the 2026-08-24/25 sweep was hiding a real defect, not an environment problem — six apps, six distinct causes"
metadata:
  node_type: memory
  type: project
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-25T05:38:47.461Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

Removing e2e stand-downs across the fleet (gate .github#559) found a **real
defect behind every one**. Not once was the skip reason the actual problem.

**The skip reason described the wrong world, every time:**

| app | the skip said | what it actually was |
|---|---|---|
| learniq | "No Course seeded in this environment" | `?limit=200` vs `?_limit=200` — an unrecognised OR param is applied as a PROPERTY FILTER, so HTTP 200 + empty set. The seed log said `{"course":3,"lesson":5,...}` |
| learniq | "Talk widget missing" | the app never called `registerLeafIntegrations()`; 3 declared widgets rendered nothing, silently |
| decidiq | "leaves PR not deployed yet" | nc-vue never forwarded `useRegistry` → ADR-019 sidebar inert in EVERY app. 10 providers available, 5 tabs rendered (the hard-coded fallback set) |
| dossiq | "Sub-cases tab not present in the deployed build" | no tab ever existed in any build; the spec said SECTION and it was unimplemented |
| integriq | "assumes top-level Export/Import buttons" | true, but the helper also opened `/catalog` — a route the app does not have |
| filinq | "this harness has no cache backend" | TRUE, and the environment was the defect: shared quality.yml configured no cache at all |
| buildiq | "builder UI not functional (buildiq#41)" | #41 is a PR **merged 2026-07-27**; 47 spec files already passed against that UI |

## The load-bearing lessons

🔴🔥 **A "deploy mismatch" excuse on the app's OWN CI is never true** — the app
IS the head commit. That phrasing is the tell.

🔴🔥 **A hollow test that PASSES is worse than a skipped one.** buildiq has 29
tests whose whole body is `goto(/applications)` + `expect(main).toBeVisible()`,
labelled `STUB BODY`. gate-19 treats `skip`/`fixme`/`failing` as off, so they
credit nothing today — **enabling them would start crediting 29 scenarios with
coverage they do not have.** Never "unblock" a stub by flipping its skip.

🔴 **Three faults can stack in front of one bug.** learniq's course builder was
CRASHING (`vuedraggable 4 needs an item slot`), invisible behind: wrong query
param → wrong URL form → the crash. Peel one and you still see nothing.

⚠️ **A hash URL against a history-mode router silently renders the default
route.** learniq: 43 such navigations across 19 spec files, all landing on the
Dashboard. Tell: the passing specs navigate by path, only the failing ones use
`#`.

⚠️ **Checking prettier on a copy in /tmp resolves a DIFFERENT config.** I called
a failure "pre-existing" on that basis and was wrong — the tree was clean and my
edit broke it. Always run the repo's own `npm run format` from inside the repo.

⚠️ **Tests that create objects need per-run unique names.** Fixed names passed
once, then hit `strict mode violation … resolved to 2 elements` on the next run.

## Cross-app: OpenRegister's runAs rule (2026-08-25)

`TriggerScheduleNode::validateActingIdentity()` now REQUIRES an explicit `runAs`
naming an existing account — "authoring a flow is not consent to unattended
execution as its author", and the owner is deliberately **not** a fallback.

Hit **three apps at once**, with three different symptoms:
- integriq PHPUnit: `ArgumentCountError` (constructor gained `IUserManager`), then validateConfig rejection
- buildiq e2e: flow-create returned **400** on `config: {}` fixtures
- integriq's generator had refused jobs *because* they had a `userId`, on the now-reversed premise "a scheduled flow runs as its OWNER"

🔑 **The request shape did not change; the node's contract did.** A sudden 400 on
flow-create, or a mock returning null from `userManager->get()`, is this.

See [[the-instrument-reported-success-four-times]], [[a-check-that-reads-the-source-cannot-see-the-artifact]].
