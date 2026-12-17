---
name: store-pattern
description: Do not use custom Pinia stores or useListView composable — use Options API with direct store access from createObjectStore
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Never create custom Pinia stores for apps. All apps use the shared `createObjectStore('object', { plugins })` from `@conduction/nextcloud-vue`.

**Why:** Webpack alias module duplication causes the library's internal `useObjectStore` and the app's `createObjectStore` to create separate Pinia store instances. The `useListView` and `useDetailView` composables import their own copy of `useObjectStore` internally, so schema fetches and data end up in the wrong store.

**How to apply:**
- Store setup: `export const useObjectStore = createObjectStore('object', { plugins: [...] })` — one line, no custom logic
- List views: Use Options API pattern with `computed: { objectStore() { return useObjectStore() } }` and fetch schema in `mounted()`
- Do NOT use `useListView` composable in `setup()` for schema loading — it has the webpack duplication issue
- Do NOT use Composition API `setup()` with `useObjectStore()` — Vue 2 Pinia injection fails in setup context
- All apps should use the same `@nextcloud/vue` version (^8.16.0+)

## 🔑🔥🔥 gate-57 orphans: the remedy is often a FRONTEND POST, not a backend endpoint

Ruben, 2026-08-11, on pipelinq's 7 orphaned write capabilities: *"pipelinq should
wire directly into OpenRegister, so lets add the missing post actions so that we
can drop the endpoints and wire the frontend correctly."*

🔑🔥 **gate-57 offers two remedies — wire it up, or delete it — and BOTH can be
wrong.** For an app that consumes OR directly (ADR-022), the correct third move
is: **add the missing write to the FRONTEND store, then the backend method is
genuinely redundant and can be dropped.**

Worked case: `WalkInQueueService::createTicket` was flagged as the *only* code
that can create a `walkInTicket` — true, because `WalkInQueuePanel.vue` has
exactly **one GET and one PUT to OR and no POST**. The triage concluded "not safe
to delete". **The real gap was the missing POST in the panel**, not a missing
endpoint. Add it → the service method is redundant → delete it.
🔑 **"Nothing else can do X" does not mean "the backend must keep doing X" — it
may mean the frontend was never finished.**

⚠️ **Open question this raises, to answer per method before dropping anything:**
`createTicket` is also the only caller of `computeEstimatedReadyAt()`. If the
frontend POSTs directly, **something must still compute that value** — an
OR calculation annotation, or client-side. **Do not drop a backend write path
until every side effect it performs has a new home.** Check each of the six for
computed fields, validation and event dispatch before deleting.
