---
name: or-writeonly-render-boundary
description: "OpenRegister writeOnly render-boundary — the full contract, the TWO strip paths, nested dot-paths (x-openregister-writeonly-paths), and every trap that made a 'fixed' leak stay live"
metadata:
  node_type: memory
  type: reference
  originSessionId: 2fc74a26-5249-4d3a-9514-8d6cf82d6f6f
  hub: or-gotchas
  visibility: public
---

`writeOnly: true` = JSON Schema's "client may SEND it, server NEVER returns it" — OR's marker for a
secret on an object. Grew out of ocon#147 (controller-side redaction is bypassed the moment a second
read path exists — and in this fleet one ALWAYS does: the Vue frontends read
`/apps/openregister/api/objects` directly, as do MCP tools). Issue family: or#380/#385/#386 →
**#389** → **#429** → **#459** → **#460**.

## THE CONTRACT (get this right or you ship a live leak)
- **`writeOnly` strips UNCONDITIONALLY on any read-out path — ADMINS INCLUDED. It is NOT `_rbac`-gated.**
  Only property **`authorization.read`** (group-gated) stripping stays `_rbac`/`SystemOperationContext`-gated.
- **The ONLY sanctioned raw read that still returns the secret is `ObjectService::find/findAll(..., _render: false)`**
  (skips rendering entirely) — or the mapper / `ObjectEntity::getObject()`.
- 🔥🔥 **`_rbac: false` does NOT preserve a writeOnly secret.** This confusion has now shipped THREE dead
  fixes. `$doWriteOnly = $schema->hasWriteOnlyProperties()` is gated on the SCHEMA ALONE.

## 🔥 There are TWO strip paths. Fixing one leaves the leak live.
| path | method | gating |
|---|---|---|
| single object | `RenderObject::renderEntity()` | unconditional (since #389) |
| **list / search (cheap path)** | `RenderObject::redactWriteOnlyFromRows()` | **was still pre-#389 bypassed until #460** |

**or#460 (FIXED, PR #462):** `ObjectsController` sets `_rbac:false` **for admins** (`:924-925`) and passed it
straight into `redactWriteOnlyFromRows`, which early-returned ⇒ **every admin LIST/search response returned
every writeOnly secret in cleartext.** #389's fix was only ever applied to `renderEntity`; the sibling's
comment still said *"same bypass as renderEntity"* — a premise that stopped being true when #389 landed.
🔑 **The bypass had ZERO consumers.** Its comment claimed "the sync and credential engines batch-read
sources and need the secret" — unbacked: the method is reachable ONLY via
`searchObjectsPaginated → QueryHandler::searchObjectsPaginatedDatabase`; every internal caller passes
`_rbac:true`; the engines read via `findAll()`/`find()` which never reach it. Its only real-world effect
was handing admins plaintext. **Lesson: a bypass comment asserting a consumer is not evidence — grep for
the caller.**

## 🔥 THE SPEC AMBIGUITY WAS THE ROOT CAUSE (not just the code)
#389's requirement said writeOnly strips on *"every render"* — **but the list cheap path is not a render**
(it exists precisely to skip `renderEntity`). So a literal reading left the leak **spec-conformant**. Fixed
by binding BOTH paths explicitly in the canonical spec. ⚠️ When a security rule names a mechanism
("render"), an optimisation that skips that mechanism silently exits the rule's scope.

## Nested secrets — `x-openregister-writeonly-paths` (or#459, MERGED)
`writeOnly`/property-`authorization` bind to **TOP-LEVEL properties ONLY** → marking a NESTED field
(inside an untyped `object` like `configuration`) writeOnly is a **SILENT NO-OP**. Blanket-writeOnly on the
parent breaks editors that read it back. Fix = schema-level dot-path annotation:
```json
"x-openregister-writeonly-paths": ["configuration.authentication.client_secret", "configuration.authentication.keys"]
```
- Strips the path **and its whole sub-tree** (needed for `...authentication.keys` whose LEAVES are the secrets).
- 🔑 Dot-paths chosen because **the relations mirror is ALREADY dot-path keyed** — `SaveObject::scanForRelations()`
  emits literal `configuration.authentication.client_secret` keys.
- Implemented at the single choke point `PropertyRbacHandler::stripWriteOnlyProperties()` + gate
  `RenderObject::schemaHasWriteOnlyRule()`, so every site inherits it.
- 🔥 **or#419's per-key config isolation would have made this annotation FAIL-OPEN** (a swallowed validation
  throw drops the key ⇒ schema saves, LOOKS annotated, serves the secret). It is the **one config key exempt
  from the drop** — a malformed path aborts the whole save. **Safe degradation for an ordinary annotation is
  fail-open for a SECURITY annotation.**

## Also cover the `@self.relations` mirror (or#429)
OR mirrors scalars into the `relations` search index, surfaced as `@self.relations` — a secret leaks there
even after the body is redacted. Nested values reach it too (strip by exact key **and** `<path>.` prefix).

## ✅ save-side preserve SHIPPED (or#463, PR#468, CLOSED) — and how the round-trip actually composes
`SaveObject` + `PropertyRbacHandler` now **carry an OMITTED write-only property/path forward** on update instead of nulling it. 🔑 **The decision: ABSENT ⇒ preserved; PRESENT-with-value (incl. `null`, incl. `[]`) ⇒ written as-is (clears).** So the client must OMIT the field to preserve it.
🔑 **The strip UNSETS the key** (`unset($cursor[$leaf])`, not `= null`) ⇒ a rendered read OMITS it. So the full round-trip preserves IFF the editor keeps it omitted:
- **Generic `CnFormDialog` (nc-vue): SAFE.** Edit mode = `JSON.parse(JSON.stringify(item))` of the RENDERED (stripped) object ⇒ field absent in formData ⇒ `{...formData}` PUT omits it ⇒ or#463 preserves. Fixed ocon#245 for source's top-level + nested secrets with NO frontend change. or#463 restores the nested LEAF even when `configuration` is sent whole (descends the incoming sub-tree).
- **Bespoke editors: NOT automatically safe.** `EditRule.vue` (ocon#147) explicitly wrote `keys: this.apiKeys` which defaults `[]` on a stripped load ⇒ PRESENT-`[]` ⇒ or#463 CLEARS ⇒ keys destroyed. Fix = a pure helper (`buildAuthenticationConfiguration.js`) that **OMITS** `keys` unless the operator entered complete rows + an `NcNoteCard` "blank keeps existing". **Any bespoke editor of a write-only schema needs this omit.**

## Adopting a write-only path = 3 layers (ocon#147 template)
1. backend read: every engine reader of the path → `_render:false` (NOT `_rbac:false`); e.g. `EndpointService::getRuleById()`.
2. schema: `x-openregister-writeonly-paths` on the fragment, **bump version**.
3. frontend: generic editor = free; **bespoke editor = must OMIT the field on save** (vitest the payload builder) + UX "blank keeps existing".
⚠️ **The one gap unit+vitest DON'T cover: the built-bundle WIRING** (does the Vue component actually emit the helper's omitting payload) — that needs a live browser round-trip. Destroy-data path ⇒ worth a manual/live check before production trust.
✅ **LIVE-VERIFIED end-to-end 2026-07-18** (isolated NC34 + merged OR@423cf8e + ocon@63a94bb, webpack-built bundle): created a `rule` with `configuration.authentication.keys` → GET strips keys (create resp + rendered read both omit) while DB stores them raw → **backend round-trip**: PUT the rendered object with keys OMITTED **preserves** the keys, PUT `keys:[]` **clears** them (proves omit is the load-bearing move) → **browser round-trip**: drove the actual built `EditRule.vue` (Actions→Edit→change name→Save without touching apiKeys); a `window.fetch`/XHR interceptor captured the PUT = `authKeysPresent:false` (keys OMITTED), and the DB key SURVIVED. Every layer confirmed on real infra. 🔑 **Browser-drive tips**: NC34 first-run + support modals stack and intercept clicks (`.modal-mask` remove or Escape); SPA hash-routing keeps a `window.fetch` interceptor alive across views; magic-table identity is `_uuid` NOT `uuid` (the bare `uuid` col is an empty schema property); match a Vue input by its `.value` + set via the native setter + dispatch `input`/`change` for reactivity.

## 🔥🔥 writeOnly is READ-SIDE ONLY — a load→edit→save round-trip DESTROYS the secret (or#463, now FIXED above)
`getWriteOnlyProperties()`/`getWriteOnlyPaths()` have **only read-path consumers**; there is **ZERO**
`writeOnly` handling in `SaveObject`/`SaveObjects`. Combined with [[or-saveobject-put-semantic-nulls-omitted]]
(**saveObject is PUT-semantic — an omitted schema prop is NULLED**): GET (secret stripped) → client re-sends
without it (it never saw it) → **stored secret gone**. The read boundary is airtight; the write boundary
silently deletes. writeOnly's semantic ("client may SEND it") assumes the client re-sends — but a client
that was never given it *cannot*.
- **Blocks ocon#147's last residual**: `rule.configuration.authentication.keys` cannot be marked write-only
  because `EditRule.vue` loads `keys` → form → writes `keys: this.apiKeys` back ⇒ **saving any authorization
  rule would destroy every API key on it.**
- The 5 existing top-level writeOnly `source` fields carry the same latent risk — survivable today only
  because current editors don't author them as fields. **Luck, not a guarantee.**
- Needed: a save-side **preserve** rule (omitted ⇒ carry stored value forward), with a deliberate decision on
  absent-vs-explicit-null (else clearing a secret becomes impossible), covering nested paths too.
⇒ **writeOnly is only safe on a field NO editor round-trips — an invariant nothing enforces.**

## ⚠️ Adopting a write-only path can BREAK live auth — verify EVERY consumer's read mode first
Marking a path write-only strips it from **rendered** reads. Any consumer reading it *rendered* fails closed:
- `EndpointService::getRuleById()` reads `_rbac:false` but **NOT** `_render:false` ⇒ marking the rule keys
  breaks **every inbound apiKey endpoint** (the strip is schema-gated, not rbac-gated).
- **6 direct-Guzzle clients** (IStandaarden/Dso/Kiss/StufZkn/Fsc/NotifyNL) bypass `CallService` and read
  `encryptedToken`/`mtls.*` via **rendered `findAll()`** ⇒ marking those takes six bridges down (ocon#242).
- ✅ Safe: `CallService::call()` re-resolves `_render:false` (ocon#236), and `renderValue()` feeds Twig the
  **raw** source, so operator templates `{{ source.configuration.authentication.client_secret }}` still resolve.
**Rule: before declaring a path write-only, trace every reader's read mode. Rendered reader ⇒ do not ship.**

## Testing rules (this family keeps shipping green-but-dead fixes)
- **Test through the REAL path** (the controller/list response), NOT the helper — testing
  `stripWriteOnlyProperties` directly is exactly what let #460 hide while the endpoint leaked.
- **Mutation-test every strip**: restore the bypass ⇒ a test MUST fail printing the plaintext.
- ⚠️ **A test can be RED AT HEAD asserting the pre-fix contract** — `testSystemContextReadIsNotRedacted`
  documented the leak as intended, and the canonical spec agreed with it. Diff failing test NAMES vs a
  pristine baseline worktree; never trust exit codes.
- ⚠️ **A scripted (python/sed) mutation that silently no-ops looks EXACTLY like a passing test.** Caught live
  on #460. Use the Edit tool — this is why the no-scripting rule exists.

Related: [[credential-appside-injection]] (ADR-064 — the durable fix is to keep the secret OFF the
object entirely: store a `credentialRef`, secret lives in Doriath), [[fleet-mcp-adoption-lessons]],
[[orphaned-capability-defect-class]].
