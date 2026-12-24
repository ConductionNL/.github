---
name: a-flag-set-but-never-read-is-a-comment-not-a-guard
description: "CnDetailPage set sidebarSeeded and never read it, so the 'seed open only once' paragraph described behaviour the code did not have — the detail page reclosed its own sidebar on every hydration sync, and three e2e specs grew retry scaffolding around it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-20T11:38:58.900Z
  hub: hub_platform
  visibility: public
---

🔴🔥 **A FLAG THAT IS SET AND NEVER READ IS A COMMENT, NOT A GUARD — AND ITS
PARAGRAPH WILL BE BELIEVED FOR MONTHS.**

2026-08-20, nc-vue `CnDetailPage.syncSidebarState()`. The comment was exactly
right about the requirement:

> Seed `open` only on the inactive→active edge (first activation of this
> object). Subsequent syncs must NOT clobber it, otherwise the user's
> close/toggle would be undone on the next reactive change.

The code:

```js
if (!this.sidebarSeeded) {
    this.sidebarSeeded = true      // ← written, never consulted
}
this.assignSidebarState({
    active: true,
    open: this.sidebarOpen,        // ← applied on EVERY sync
```

`sidebarSeeded` was declared, set, and re-armed on deactivate — three
references, zero reads. A detail page emits several syncs while it hydrates
(object resolves, then schema), and each reset `open` to the prop default of
`false`, reclosing a sidebar the user had just opened.

## How it presented, three layers away

openbuild's e2e: `.ob-icon-section` **resolved 30× and stayed `hidden`** —
never "not found". 🔑 **"Resolves but hidden" means the component MOUNTED and
something moved out from under it; "not found" would mean it never rendered.**
That single distinction is what separated this from the obvious wrong reading
(a failed data load leaving a "Loading…" card).

Two spec files had already grown `.toPass()` retry scaffolding and a standing
comment — *"⚠️ THE DETAIL PAGE CLOSES THE SIDEBAR AGAIN WHILE IT IS STILL
HYDRATING"* — plus a note that the twin helper passed on "luck, not a guard".
⚠️ **Retry scaffolding around a UI race is a fossil of a product bug.** Read it
as a pointer to the cause, not as the fix. My first PR moved the assertion
inside the retry; CI then failed one step later at the next click, which is how
I learned the test was never the problem.

## The fix, and why omitting a key was safe

`assignSidebarState()` iterates `Object.keys(fields)`, so leaving `open` out
preserves whatever the shared channel holds:

```js
const seedOpen = (this.sidebarSeeded === false)
...
...(seedOpen ? { open: this.sidebarOpen } : {}),
```

Released as **2.8.2**; all 17 apps rolled. 3 regression tests written against
the unfixed component FIRST (the key one failed: expected `true`, received
`false`); full library suite after: 535 suites, **6408 tests**, all green.

🔑 **grep a flag's read sites before trusting the paragraph next to it** —
`grep -n sidebarSeeded` returned a declaration, an assignment and a reset, and
the absence of a fourth line was the whole bug.

See [[declared-config-enforced-nowhere]] and
[[an-expression-of-a-pattern-matches-the-pattern]].
