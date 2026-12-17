---
name: an-e2e-fixture-that-cannot-clean-up-breaks-its-neighbours
description: "dossiq's `case` schema is ARCHIVAL, so DELETE answers 403 — a fixture that created a caseType and deleted it left cases with a dangling reference, and 15 unrelated specs went red"
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-e2e-playwright
  visibility: public
---

The dossiq `case` schema is **archival** (`x-openregister-archival`), so a
user-driven `DELETE` is refused with **403** by design (Dutch archiving law).
`tests/e2e/helpers/fixtures.ts` says so in `tryDeleteObject`'s own docblock.

I wrote a spec that created its own `caseType`, seeded a case against it, and
tore both down in `afterAll`. The case delete 403'd silently; the caseType
delete succeeded. Every run therefore left a case pointing at a **caseType that
no longer existed**.

**Blast radius: 15 unrelated specs.** The dashboard resolves each case's type
and 404'd on the dangling id, so `ui-pages`, `settings-pages` (7 tests),
`workflow-operations`, `deelzaak-support`, `bezwaar-family` and `cases-crud`
all went red. Development was `1 failed / 145 passed`; my branch was
`22 failed`. Nine orphan cases had accumulated on the shared dev instance and
had to be repaired by hand (they cannot be deleted — repoint `caseType` to a
live one with a `PUT`).

🔑 **The suite already solved this: `ensureCaseType()` REUSES an existing case
type** precisely so cleanup cannot dangle. Use it. Create nothing you cannot
delete, and never delete something an undeletable object still references.

🔑 **Check the blast radius by running the neighbours, not just your own spec.**
Mine passed 6/6 in isolation the whole time.

⚠️ Do not reason from "the job was already red". It was not: development's E2E
was 145/146. I nearly used a pre-existing failure to excuse 21 of my own.

Related: [[retiring-a-menu-entry-breaks-the-e2e-that-asserts-it]] —
moving a widget into a tab breaks specs asserting it as a section; grep
`tests/e2e` for the label BEFORE moving it. A lazy tab panel also has no DOM
until the tab is clicked, so a container-visibility assertion passes while the
content never renders.
