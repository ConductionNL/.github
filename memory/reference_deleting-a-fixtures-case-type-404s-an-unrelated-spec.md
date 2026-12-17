---
name: deleting-a-fixtures-case-type-404s-an-unrelated-spec
description: "An e2e afterAll that deletes the caseType it created leaves dangling references; the failure lands in an UNRELATED spec asserting the dashboard mounts without console errors"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

**A fixture that tidies up its own reference data breaks its neighbours.** The
tidy-looking `afterAll`:

```js
await cleanupRunObjects(api, token, ['caseProperty', 'case', 'propertyDefinition', 'caseType'])
```

deletes a `caseType` that other objects still point at. Anything resolving that
id afterwards — a case another spec filed, a dashboard table rendering a
`caseType` label — fetches an object that is gone.

## Why it is so hard to attribute

The red lands **in a different file, about a different page**:

```
✘ spec-coverage/ui-pages.spec.ts › Dashboard page render
    › dashboard mounts without dossiq console errors
  Received: ["Failed to load resource: … 404", …]
```

The console message carries **no URL**, and the job log does not print one, so
the failure reads as "the dashboard is broken" and points nowhere near the
fixture that caused it.

🔑 **Run the same sha twice FIRST.** It reproduced, which ruled out flakiness
and justified the trace download. Had it been flaky, the trace would have been
wasted effort.

🔑 **The URL is in the Playwright trace, not the log.** Download it and walk the
network snapshots — `unzip` may not exist, so read the zip in Python:

```python
z = zipfile.ZipFile('trace.zip')
for line in z.read('0-trace.network').decode().splitlines():
    s = json.loads(line)['snapshot']
    st = s.get('response', {}).get('status')
    if st and int(st) >= 400:
        print(st, s['request']['url'])
```

That named it in one shot:
`404 /apps/openregister/api/objects/dossiq/caseType/7bf85ae4-…`

## The fix

Delete what the spec FILED (cases, answers); keep the reference data it
declared (case type, property definitions). CI throws the instance away after
the run, so a leftover type costs nothing while a dangling reference costs a
red suite blaming the wrong file.

⚠️ Also note `cleanupRunObjects` matches on the run prefix appearing in the
row's JSON. A `caseProperty` row holds only ids and an answer, so it never
matches and is never deleted — do not assume a prefix-based sweep reaches
join rows.

Same family as [[an-e2e-fixture-that-cannot-clean-up-breaks-its-neighbours]].
