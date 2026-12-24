---
name: share-the-contract-not-just-the-component
description: "Sharing a UI component but NOT the API contract it feeds guarantees drift. OpenBuild + OpenRegister shared CnSchemaFormDialog yet each wrote its own save — the same 409 bug had to be fixed twice. Fixed: nc-vue src/utils/schemaApi.js (beta.206)."
metadata:
  node_type: memory
  type: reference
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**The pattern to recognise:** a shared component that only **emits a payload** (`@confirm(payload)`) and leaves persistence to each consumer. The *presentation* is shared; the *contract* — what a 409 means, when to acknowledge, how to cascade — is reimplemented per app and **free to drift**. It always does.

**How it showed up (2026-07-13).** OpenBuild and OpenRegister both render nc-vue's `CnSchemaFormDialog`. But:

| app | save path | knew `acknowledgeBreaking`? |
|---|---|---|
| OpenBuild | `CnEditDataModal` (nc-vue) | ✅ after ncvue#205 |
| OpenRegister | its own Pinia store, hand-rolled `fetch` | ❌ |

OR's store did `if (!response.ok) throw new Error(\`HTTP error! status: ${response.status}\`)` — **throwing the body away**. So a breaking edit (property `string`→`object` when it becomes a relation) surfaced as a bare `HTTP error! status: 409` and **could not be saved from OpenRegister at all**, while OpenBuild — same editor — could.

**Fix: `nextcloud-vue/src/utils/schemaApi.js` (ncvue#206 → beta.206; OR adopted in or#375).** `saveSchema()` / `deleteSchema()` / `describeSchemaChange()`. The server's two refusals are **typed errors**, because they are *questions for the user*, not faults:

```
SchemaBreakingChangeError  .changes      -> re-save with acknowledgeBreaking
SchemaHasObjectsError      .objectCount  -> re-issue with deleteObjects
```

Two invariants are enforced **inside the contract**, where a consumer cannot forget them:
- **Never set the flag on the user's behalf** — the first call always goes without it, so a lossy/destructive action stays a decision.
- **Do NOT re-raise the typed error once the flag was already sent** → a caller *physically cannot* rebuild the endless-confirm loop (which shipped once on the delete cascade). The bug is designed out, not guarded against.

## The two lessons

1. **Share the contract, not just the component.** If the shared component hands back a payload and each app POSTs it itself, you have shared *nothing that matters*. Put the API semantics next to the component that produces the payload.
2. **A shared library only pays off if consumers actually move.** OR sat on **beta.190 while beta.206 was current** — 16 versions of shared fixes it silently never got (dead enum arrow, "undefined" schema-ref dropdown, nested-dialog z-index). Bump consumers, or the sharing is theoretical. See [[ncvue-fix-needs-every-consumer-rebuilt]].

⚠️ When refactoring a store onto a shared contract, **delete the `catch` that rebuilds the error** (`throw new Error(\`Failed: ${e.message}\`)`) — it strips `.objectCount` / `.changes` and re-creates the dead end you are removing.

Related: [[ncvue-schema-editor-related-object-and-enum-wiring]] (the same editor, documented-but-never-landed fixes — 4th occurrence), [[or-schema-save-breaking-change-gate]].
