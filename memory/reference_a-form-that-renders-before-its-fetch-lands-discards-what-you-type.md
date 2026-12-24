---
name: a-form-that-renders-before-its-fetch-lands-discards-what-you-type
description: "A modal that self-fetches its object and calls resetForm() when the fetch resolves silently throws away anything typed first; it reads as a broken save path, not a render-order bug."
metadata:
  node_type: memory
  type: reference
  originSessionId: cca4decf-4691-4f3d-b405-8aa0e0c27b06
  modified: 2026-09-06T09:40:37.683Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

hermiq's `AgentFormModal` is opened by a manifest `open-modal` action, which passes
**static** props, so there is no `agent` prop and the modal self-fetches from the route
`:id`. The `show` watcher did:

```js
await this.loadRouteAgent()   // async round trip, modal ALREADY VISIBLE + EDITABLE
this.resetForm()              // REPLACES this.form wholesale
```

During the fetch the form rendered, seeded from `blankForm()`. Anything the user changed
in that window was destroyed when `resetForm()` landed. Two silent consequences:

1. **Your edit vanished** with no error and no hint.
2. **An existing object showed empty fields**, so the form claimed the agent had no name.

**🔑 IT PRESENTS AS A BROKEN SAVE PATH.** The e2e set a picker, saved, and read back the
default. That is a *wrong stored value*, which sends you into the save path, the schema
and the API. All three were correct. What proved it: **repeat the same clicks after a
5-second pause and it stores correctly every time.** A timing-sensitive "wrong stored
value" is a render-order bug, not a persistence bug.

**The fix**: one `loadingAgent` flag held across the fetch AND the reseed, fields behind
`v-if`/`<template v-else>`, save disabled while up. Not "guard resetForm if dirty" —
the form should not be editable before it holds the thing it edits.

⚠️ Wrapping the fields in `<template v-else>` moves them one indent level and prettier
reflows everything that then runs long: 65 real insertions rendered as **422 changed
lines**. Tell the reviewer to use `git diff -w`.

Related: [[an-inner-expect-timeout-equal-to-the-test-budget-can-never-fire]] — the same
spec file was ALSO failing for an unrelated budget reason at the same time.
