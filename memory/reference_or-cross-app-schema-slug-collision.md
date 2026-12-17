---
name: or-cross-app-schema-slug-collision
description: "OpenRegister resolves schemas by GLOBAL lower(slug); a generic slug collides with another app's schema"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4bab192c-7322-425b-9b06-72d2f35d21ae
  modified: 2026-07-23T17:21:22.895Z
  hub: or-gotchas
  visibility: public
---

OpenRegister resolves a schema by **lower(slug) GLOBALLY across all registers**, not
per-app. Importing an app register with a generic schema slug that another app already
uses **binds to that other app's existing schema** (and pollutes your register's `schemas`
array with the foreign schema id) instead of creating your own.

Hit in hermiq: `session` → resolved to **scholiq**'s schema id 1286; `skill` → another
app's schema id 21. Symptoms: your objects land in the wrong table/tenant, and the foreign
schema can get union-merged/corrupted.

🔥🔥 **07-22 (shillinq#503) — it can OVERWRITE, not just bind, and the match is CASE-INSENSITIVE.**
`SchemaMapper::find()` matches `LOWER(slug) = LOWER($id)` (so `Order` and `order` collide), and
`ImportHandler::importSchema()` calls `find($slug, _multitenancy: false)` — deliberately
bypassing org context, so **a slug is unique INSTANCE-WIDE, not per-app/per-org**. If the
existing (foreign) schema's version is OLDER, import proceeds to `updateFromArray()` — a full
**OVERWRITE of the other app's live schema**, worse than the union-merge/bind case. Real hit:
shillinq's abstract-order `Order` primitive would have overwritten **decidesk's** live `order`
schema (id 1585, same org). Fix was to rename the slug to `OrderPrimitive`.

**Fix:** namespace app-specific schema slugs (e.g. `agentsession`, `OrderPrimitive` — not the
bare `session`/`order`). Before adding a schema, check instance-wide + case-insensitive:
`SELECT id, slug, application FROM oc_openregister_schemas WHERE LOWER(slug)=LOWER('<slug>')`;
ANY hit your app doesn't own = collision → rename (do NOT rely on org/register scoping to save you).

**Cleanup if already polluted:** remove the foreign schema id from YOUR register's `schemas`
array only — `UPDATE oc_openregister_registers SET schemas='[...]' WHERE id=<yourReg>` — do
NOT touch the schema row or the owning app's register (it keeps its reference). Re-import
with the namespaced slug. Related: [[or-register-import-union-merge]],
[[scholiq-env-and-or-gotchas]] (resolves by lower(slug)),
[[hermiq-nextcloud-hermes-port]].

**🔥 07-23 — code-confirmed + fleet-quantified (why it RECURS).** `SchemaMapper::find($id)` (lib/Db/SchemaMapper.php) WHERE = `uuid = $id OR LOWER(slug) = lower($id) OR id = $id` with **NO register/org scope** (and `_multitenancy:false` — used by import + ~all slug callers — removes org filtering too). So the slug namespace is **FLAT instance-wide** across all ~20 fleet apps on the ONE shared OR instance. Root causes it recurs: (1) flat global namespace + many apps; (2) apps ship **bare common-noun slugs** — a source scan of 56 register.json/20 apps found **17+ real cross-app collision-prone slugs**: `task`(pipelinq/planix/procest), `order`(decidesk/scholiq), `schedule`(hermiq/OR), `notification`(decidesk/OR), `skill`(larpingapp/pipelinq), `product`(decidesk/pipelinq), `application`(openbuild/scholiq), `decision`(decidesk/procest), `project`(planix/shillinq), `organization`(opencatalogi/softwarecatalog), + procest↔OR gov schemas (vergadering/agendapunt/…) — and understated (pipelinq `conversation`/`message`/`contact` collide LIVE but weren't in scan roots); (3) **silent** bind/overwrite on import (no fail-loud, no gate); (4) first-app-wins → **env-dependent/non-deterministic** (works where your app installed first, breaks where another claimed the slug); (5) invisible in single-app tests (clean instance makes your own schema) — only bites on the shared multi-app instance.
**LIVE hit (hermiq agent execution 100% broken on 8080):** hermiq ships bare `conversation`+`message`; **pipelinq owns `conversation`#701/`message`#700** (channel enum `[email,web-form,chat,whatsapp,sms]`, required). hermiq's import BOUND to 701/700 (hermiq has NO own conversation schema; register#2428 lists 701/700). Every hermiq agent run `saveObject(schema='conversation')` → resolves to 701 → demands pipelinq's `channel` → `ValidationException` → ALL agent runs fail (schedule/flow-agent/chat/graph). Fix here = namespace hermiq slugs (`agentconversation`/`agentmessage`, like it already did `agentsession`/`agentskill`/`agentflow`) + de-pollute register#2428.
**Systemic fix ladder:** (a) tactical — namespace colliding slugs per app; (b) preventive — a hydra gate rejecting bare-generic slugs / instance-wide collision check before ship + audit the 17; (c) architectural (root) — scope slug resolution by register/app in `SchemaMapper::find`+import (resolve WITHIN register context, not global), OR make import **fail-loud** on a cross-app collision instead of silently binding. Convention alone won't hold across 20 teams — the durable fix is (c).

**🔥🔥 07-23 — TRUE FIX (c) BUILT + LIVE-VERIFIED → OR PR #2047 (`fix/schema-slug-cross-app-collision`).** The ROOT is DEEPER than resolution: a **DB UNIQUE INDEX `schemas_organisation_slug_unique` on `(organisation, slug)`** (+ `registers_organisation_slug_unique`) PHYSICALLY forbids two apps in one org owning the same slug — so the importer's only options were bind/overwrite. `application` column already exists on both tables but wasn't in the key. **4-part fix:** (1) **migration `Version1Date20260723000000`** widens both unique indexes to `(organisation, application, slug)` — strictly MORE permissive (no dedup, cannot fail on existing rows), idempotent. (2) **app-scoped import**: `SchemaMapper::findByApplicationAndSlug($slug,$appId)`; `ImportHandler::importSchema` uses it when appId present → an app only updates a schema IT owns → colliding slug CREATES the app's own (never binds/overwrites foreign). (3) **register-scoped resolution**: `SchemaMapper::findBySlugInIds($slug,$ids)`; `ObjectService::setSchema` + `searchObjectsBySlug` resolve WITHIN the register's `schemas[]` first, global fallback. (4) **self-heal**: `ImportHandler::autoCreateRegisterIfApplication` PRUNES a register's schema id shadowed by a freshly-imported same-slug app-owned schema (heals pre-fix pollution on re-import). All 4 are **no-ops without an app/register context** → backward compatible; behaviour changes ONLY in genuine collision (bug) cases. 🔑 `SchemaMapper::find()` does `$result->fetch()` (FIRST row, NO MultipleObjectsReturned) → after two same-slug schemas exist, global find silently returns the lower-id one → register-scoping is REQUIRED, not optional. 🔑 hermiq register #2428 had NO `components.registers` in its register.json → its schemas[] is wired by `autoCreateRegisterIfApplication` (x-openregister.type=application) which UNIONS (never pruned) → that's why pollution accumulated. **LIVE PROOF on shared 8080** (patched mounted OR + SQL index swap + forced re-import via `POST /apps/hermiq/api/settings/load`): hermiq now owns `conversation`#5018/`message`#5019 (app=hermiq); pipelinq #701/#700 UNTOUCHED; #2428 pruned of 701/700; `setRegister('hermiq')->setSchema('conversation')`→#5018 (was #701); a conversation object PERSISTS in #5018 — the `channel`-enum ValidationException is GONE, hermiq agent execution unblocked. OpenSpec `schema-slug-cross-app-scoping` (validated) in the PR. ⚠️ shared-8080 mounted checkout left in the FIXED state (reverting code while keeping the widened index + new schemas = WORSE/ambiguous, so leave it coherent until PR merges to development).
