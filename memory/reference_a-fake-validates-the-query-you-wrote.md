---
name: a-fake-validates-the-query-you-wrote
description: A test double answers whatever shape you ask for, so a filter naming a field the real store does not have passes its tests and returns nothing in production
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

🔴🔥 **A FAKE CANNOT TELL YOU THAT YOU ARE QUERYING A FIELD THE REAL STORE DOES NOT HAVE.** It answers whatever shape the query asks for, so a filter on a non-existent field matches the fixture exactly as well as the correct one.

Shipped 2026-08-25 in decidiq: a slug→UUID resolver filtered `['slug' => $slug]`. Measured on a live instance:

```
filters ['slug' => 'gemeenteraad-amsterdam']               -> 0 rows
scan of all 60 governance bodies for a `slug` FIELD        -> none carry one
filters ['@self' => ['slug' => 'gemeenteraad-amsterdam']]  -> 1 row
```

🔑 **In OpenRegister a seeded `slug:` is an IMPORT-TIME IDENTIFIER kept in `@self` METADATA — never a stored object property.** Filter it as `['@self' => ['slug' => …]]`.

⚠️ **The symptom looked like a failed deploy.** The resolver's deliberate "leave the value as is rather than blank it" fallback re-emitted the ORIGINAL error unchanged, so a fix that ran and silently resolved nothing was indistinguishable from a fix that had not shipped. Confirm the deployed file contains the change (`grep` in the container) BEFORE concluding either way.

🔑 **I verified the half I could see.** `anonymousFailures=0` proved the identity fix; I took the format half on trust because 16 unit tests were green. **Verify each claim you make separately — a green suite is evidence for what the fakes model, nothing more.**

## The three ways a double lied in ONE session

| double | consequence |
|---|---|
| **missing** `runAsSystem()` | 16 green tests over a migration that wrote NOTHING |
| `createMock()` **stubbing** it to return null without invoking the callable | 21 tests red on CORRECT code (hermiq, pipelinq) |
| answering a filter on an **invented field** | a resolver that resolves nothing, green in tests, dead in production |

🔑 Same root cause each time: **a fake that does not model the contract cannot fail when production violates it, and cannot pass when production satisfies it.** Assert against the real shape (the interface signature, the stored keys) — or measure live.

Related: [[a-repair-step-without-an-identity-migrates-nothing]] · [[a-mock-validates-your-fixture-not-your-sql]] · [[one-tool-green-is-not-the-migration-verified]]

## The fourth way, 2026-08-28 (dossiq `StatusTypeLookup`)

🔴🔥 **A DOUBLE ALSO CANNOT TELL YOU THE RELATIONSHIP RUNS THE OTHER WAY.** I read `caseType['statusTypes']` — a property the schema does not have. The link lives on the CHILD: every `statusType` carries a `caseType` back-reference. **Eleven green unit tests**, because I wrote the fixtures to match my assumption instead of the schema. Real effect: `idForName()` returned `''` for every case type, so `SetStatusHandler` refused EVERY status move and the flow could never advance a case. Found only by the **Playwright e2e against a live stack**.

🔑 **Derive the fixture from the SCHEMA or from the code that WRITES the rows** (here: `TemplateLibraryService` doing `$statusData['caseType'] = $caseTypeId`), never from the query you are about to write. If the fixture and the query were authored in the same sitting by the same person, they agree by construction and prove nothing.

🔑 **The e2e found what no unit test could**, because it was the only instrument reading a store *someone else* had populated. Two more defects surfaced the same way in that run: seed data with **no importer at all**, and `SchemaFlowImportListener` never setting `organisation` — while every flow read is organisation-scoped, so an imported flow was invisible in `/api/flows` and could never be adopted.

- The fifth way, from the wave-5 issues (27 Sep 2026):
  - pipelinq#2037: residents could not log in to the customer portal from 5 Sep 2026. The portal read config keys `crmPortalAccount_schema` and a bare `request`, but the install writes only `<slug>_schema` or a pinned key. `FakePortalObjectRepository` and `FakeMainRegisterReader` never ran the real key lookup. In the fix (#2045) the fakes resolve through the real lookup over an app config filled by the real `applySchemaConfig()`; with the old code, 40 of 69 portal tests now fail.
  - buildiq#936: My approvals was empty from 2 Sep. It filtered on `step.role` and sent `status`, while OpenRegister sends `candidateGroups`/`candidateRole` and filters on `state`.
- Fixtures come from the real producer, never from the consumer's assumption.
