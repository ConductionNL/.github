---
name: a-partial-vi-mock-is-silent-under-cjs-and-fatal-under-esm
description: "vi.mock factories that omit exports work under CJS and throw under ESM, so an ESM major surfaces years-old incomplete mocks"
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-21T05:47:25.574Z
  hub: hub_build-deps-e2e
  visibility: public
---

**A `vi.mock` FACTORY THAT OMITS AN EXPORT IS INVISIBLE UNDER CJS AND FATAL UNDER ESM.**

openbuild, `@nextcloud/router` 2 → 3 (2026-08-21). 33 spec FILES failed:

```
Error: [vitest] No "imagePath" export is defined on the "@nextcloud/router" mock.
```

57 specs mocked the module with only what each personally used:

```js
vi.mock('@nextcloud/router', () => ({ generateUrl: (p) => p }))
```

But **a `vi.mock` factory replaces the module for the WHOLE module graph of that test**, not just the spec's own imports. Any component reachable from the test that imports `imagePath` gets a module where it does not exist. `src/` had been importing `imagePath` all along — the mocks were incomplete from the day they were written.

🔑 **THE UPGRADE DID NOT BREAK THE MOCKS; IT STOPPED HIDING THAT THEY WERE BROKEN.** v2 resolved as CJS, where vitest models a mocked module as a proxy answering `undefined` for anything omitted. v3 declares `"type": "module"` and resolves as ESM, where a missing named export throws.

**Fix with `importOriginal`, not by adding the one missing export:**

```js
vi.mock('@nextcloud/router', async (importOriginal) => ({
    ...(await importOriginal()),
    generateUrl: (p) => p,
}))
```

Adding `imagePath` fixes today and leaves the same trap for the next export a component starts using. Spreading the original cannot rot. Validate on ONE file first — `importOriginal()` loads the real module, which can need browser globals.

⚠️ **READ THE TEST COUNT, NOT THE FILE COUNT.** A file that errors during collection reports as one red FILE while taking all its tests with it:

```
before: 33 files failed,  1125 tests ran
after:  141 files passed, 1378 tests ran
```

253 tests were not running. Nothing in the failure output says "253". Same family as [[a-test-class-below-unittest-main-never-runs]] — **read `Ran N tests`, not the verdict.**

Resist the config-level escape (forcing CJS interop / `server.deps.inline`) — it restores the lenient behaviour and re-hides genuinely wrong doubles.

Related: [[test-doubles-pinned-to-a-signature-that-moved]], [[an-esm-only-major-needs-an-explicit-entry-alias]]
