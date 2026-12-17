---
name: the-link-lives-on-the-child-not-the-parent
description: "dossiq caseType has NO statusTypes property — every statusType carries a caseType back-reference; reading the parent for a child list returns empty and refuses every status move, and unit tests written to the assumption pass"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Measured 2026-08-28 (dossiq#1434), found by the e2e, missed by eleven green unit
tests.

```
caseType properties:  title description identifier catalog … initialStatus …
                      ^ there is NO `statusTypes` and no `statusses`
statusType properties: name description caseType order isFinal
                                        ^ the link lives HERE
```

`TemplateLibraryService` shows the intended direction plainly:
`$statusData['caseType'] = $caseTypeId;` — the child is written with a
back-reference to the parent.

🔴 **What reading it the wrong way costs.** `StatusTypeLookup::statusesOf()` read
`caseType['statusTypes']`, which does not exist, so it returned an empty map for
every real case type → `idForName()` always '' → `SetStatusHandler` refused EVERY
status move with `status_not_found_on_case_type`. The shipped flow imported,
showed 18 nodes in the editor, and **could not advance a single case**.

🔑 **The unit tests passed because I wrote the fixtures.** They fed the lookup a
caseType carrying a `statusTypes` array — the shape I assumed, not the shape the
schema has. This is [[a-fake-validates-the-query-you-wrote]] in its
purest form: eleven assertions, all green, all describing a world that does not
exist.

✅ Read the SCHEMA before writing the fixture. `python3 -c "…json.load…
['components']['schemas']['X']['properties'].keys()"` is five seconds and would
have caught it.

⚠️ Note `CaseStatusStore::assertStatusBelongsToCaseType()` reads the same
non-existent `statusTypes`/`statusses` keys — so that pre-existing guard may be
vacuous too. Not fixed here; worth a look.

✅ The corrected lookup filters SERVER-side on the back-reference
(`searchObjects(['caseType' => $id])`), which also stops a same-named status on
another case type from matching — asserted by a test.
