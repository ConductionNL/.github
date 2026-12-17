---
name: the-unfixed-spec-passed-locally-39-of-39-too
description: "A CI-only e2e race where running the suite locally proves nothing, because the broken version passes too; only forcing CI's ordering separates them."
metadata:
  node_type: memory
  type: reference
  originSessionId: 365c3c40-3880-4386-af4f-3e012b91d330
  modified: 2026-09-06T08:45:35.985Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

nc-vue `flow-messages.e2e.js` was red on CI and green on every developer
machine. 133 tests, 129 passed, 2 flaky, **2 failed**, all presenting as a
palette click timing out after 30s.

**The race.** The e2e harness seeds a node catalogue, because there is no
Nextcloud behind it and `useFlowStore.loadNodeCatalog()`'s failure path sets
`nodeCatalog = []`. Its defence was `this.$watch(() => store.catalogLoading)`
that re-seeded **once** and then called `stopWatching()`.

The spec seeded a catalogue of its own AND set `store.catalogLoading = false`.
That **disarmed the one-shot watcher**: on CI the request is still in flight,
so the order becomes spec-seeds → forces flag false → request fails and empties
the catalogue → the flag never CHANGES again → nothing re-seeds → the palette
is empty for the rest of the test. Locally the request fails *before* the spec
runs, so the seed survives.

🔑🔴 **THE FIX'S LOCAL GREEN WAS WORTHLESS EVIDENCE, AND SO WAS THE BUG'S.**
I ran the fixed spec `--workers=2 --repeat-each=3` → 39/39. Then I ran the
**unfixed** one identically → **also 39/39**. A local run cannot distinguish
them, which is exactly why it shipped.

🔑 **What actually separated them:** force CI's ordering with a route that
makes the request settle LATE.

```js
await page.route('**/flow/node-catalog*', async (route) => {
  await new Promise((r) => setTimeout(r, 2000))
  await route.abort()
})
```

Old behaviour ✘, new behaviour ✓. Write the repro as two tests in one throwaway
file, run once, delete it. Do not commit it.

**Two fixes, instance and class.** The spec stops seeding a catalogue and uses
the harness's own entries. The harness watches `store.nodeCatalog.length === 0`
and re-seeds, never stopping — it cannot loop because the re-seed writes a
non-empty array, and specs that assert an EMPTY catalogue are jest's, where no
harness runs. Check that before widening any such watcher.

⚠️ Two writers over one reactive variable, where latency picks the loser, is
the general shape. When a harness owns state, a spec must consume it, not
re-seed it.

Related: [[a-pr-check-tests-the-merge-not-your-commit]],
[[a-red-e2e-job-that-never-started-playwright]] (this one DID start — one match
for `Running .* tests using`), and the rule that a PR into `development` skips
e2e while the PUSH run has it, which is why #1004 was "26/26 green" and still
broken.
