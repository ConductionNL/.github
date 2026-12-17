---
name: a-guard-must-be-checked-in-the-positive-direction
description: "getCurrentUser() resolves at module-eval time and returns null in an init script — a session guard built on it suppressed the companion on EVERY page, and only the positive check found it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-19T16:14:48.220Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

🔴 **A GUARD THAT SUPPRESSES SOMETHING MUST BE CHECKED IN BOTH DIRECTIONS —
"it no longer appears where it shouldn't" is half a test.**

2026-08-19. The hermiq companion was mounting on the **login page**: a floating
assistant button in front of the login form, a **1.9 MB** bundle downloaded
before anyone authenticated, and `/api/conversations` + `/api/agents` both
answering **401**.

The obvious fix:

```js
import { getCurrentUser } from '@nextcloud/auth'
if (getCurrentUser() === null) { return }   // ← WRONG here
```

Login page: companion gone. ✅ Ship it?

**No.** On a signed-in `/apps/files/` page it was ALSO gone — 0 roots, 0
buttons, on every page in the instance. The guard suppressed the feature
everywhere, which is a worse bug than the one it fixed, and it looks like
success if you only check the page you were fixing.

## Why the helper lied

`getCurrentUser()` resolves **once, at module-evaluation time**. `companion.js`
is registered via `Util::addInitScript`, so it evaluates before the value it
caches is readable. Measured live on a signed-in page:

```
head[data-user]      "admin"
OC.currentUser       "admin"
getCurrentUser()      null
```

The fix is to read the DOM signal directly:

```js
return (document.head?.getAttribute('data-user') ?? '') !== ''
```

⚠️ `OC.currentUser` carries the same uid but is **deprecated since NC 19** and
the repo's eslint rule flags it — one honest source beats a fallback the
project has already retired.

## The general shape

🔑 **For any change of the form "stop doing X in situation S", the test set is
TWO cases**: X no longer happens in S, **and X still happens in not-S**. The
second is the one that catches an over-broad predicate, and it is the one
people skip because the bug report only mentions S.

Same family as [[a-first-open-modal-covers-the-canvas-in-every-ci-run]]
(assertions that pass because they never reach the thing) and the companion
singleton's own near-miss, where claiming the slot before the health probe
answered could leave a page with NO companion at all.

## Bonus: a `window`-scoped guard cannot cross a frame

The same file needed a second guard. The Files app opens a document by
embedding a FULL Nextcloud page, same-origin, inside itself, so the init script
runs again in the inner document — and the library's singleton flag lives on
`window`, which the inner document has its own copy of. **A frame boundary
defeats a window-scoped singleton by construction.** The inner mount is
invisible (clipped by the frame), so it survived until an e2e assertion looked
inside the iframe for it.
