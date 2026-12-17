---
name: or-find-register-schema-args-do-not-scope
description: "ObjectService::find(id, register:, schema:) does NOT scope when id is a uuid — it resolves cross-table; this made HermiqFlowResolver claim EVERY OR flow and silently drop fields"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-07-27T12:41:44.260Z
  hub: or-gotchas
  visibility: public
---

🔥🔥 **`ObjectService::find(id, register: X, schema: Y)` does NOT filter by register/schema when `$id` is a UUID.** It resolves cross-table and returns whatever object carries that uuid. The arguments *read* like a filter and *behave* like a hint. Proven live on 8080 (2026-07-27):

```
find(id: <OR flow uuid>, register: 'hermiq', schema: 'agentflow')
  -> ObjectEntity(register: 2487, schema: 5077)   // OpenRegister's flow store, NOT hermiq's
```

**What it broke.** `HermiqFlowResolver` trusted those args, so it claimed **every flow on the instance** — including flows in OpenRegister's own store. `FlowResolverRegistry::resolveFlow()` takes the **FIRST non-null** answer and hermiq is registered first, so this didn't merely return a wrong document: **OR's own resolver was never asked**, and every field hermiq doesn't copy into its return array was silently dropped.

```
BEFORE: HermiqFlowResolver       -> ANSWERS keys=id,nodes,edges,limits          ← wins, wrong owner
        OpenRegisterFlowResolver -> ANSWERS keys=id,nodes,edges,limits,executionMode
AFTER:  HermiqFlowResolver       -> null (declines)
        OpenRegisterFlowResolver -> ANSWERS ...,executionMode                   ← wins
```

Surfaced only because openregister#2161 added `executionMode` to the flow document: a flow marked `sync` kept running **async**, nothing logged. **Every unit test on both sides passed throughout** — each app's mocks were internally consistent. Only a live Playwright run caught it. Classic green-but-dead, same family as [[or-findall-limit-zero-and-nested-filters]] ("mocks more-permissive-than-reality = root enabler").

**Fix (hermiq#53):** a resolver must VERIFY OWNERSHIP before claiming — compare the object's register/schema **ids** against its own store (this class names its store by **slug**, objects carry **ids**, so it's a slug→id resolution via RegisterMapper/SchemaMapper). Unresolvable store ⇒ decline: declining is always safe (another resolver may own it), claiming wrongly is not.

🔑 **Generalise:** any caller passing register/schema to `find()` as if they scope has the same latent bug. And any "first non-null wins" registry turns an over-claim into *silent suppression of the real owner* — when adding a field to a shared document contract, verify WHICH resolver actually answers, don't assume the owning app's does.

Related: cross-app slug collisions are rampant — **nine** apps ship a schema with slug `flow` (OR's real one is id 5077 in register 2487 `flows`). Never resolve a schema by global slug; go through the register. Same trap as the register-scoped fix in OR #2150.
