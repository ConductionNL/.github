---
name: list-is-not-an-openregister-action
description: "A `list` key in a SCHEMA-level authorization block makes OpenRegister reject the schema and the importer SKIP it — while still answering HTTP 200 'Configuration imported successfully'. The REGISTER-level block accepts `list` harmlessly, which is what makes the mistake look safe."
metadata:
  node_type: memory
  type: reference
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-20T09:19:43.824Z
  hub: or-gotchas
  visibility: public
---

OpenRegister's **schema** action vocabulary is CRUD — `create`, `read`,
`update`, `delete` — and is **CLOSED by default** (extensible only by
declaring `configuration['x-openregister-action']`). `list` is **not** an
action.

Put `list` in a schema's `authorization` block and
`Schema::validateAuthorization()` rejects it, the importer **skips that
schema**, and `POST /apps/<app>/api/settings/load` still answers **HTTP 200
`{"success":true,"message":"Configuration imported successfully."}`**.

**Measured 2026-08-20 (decidesk#741):** blocks with `read` + `list` on
`decision` and `conflict-of-interest` took both schemas out of a fresh
instance. The e2e job died at the SEED step — `Decidesk schemas missing after
import: ['decision']` — and Newman fell over behind it. Nothing in the import
response said anything was wrong.

🔑 **Listing is governed by the `read` rule.** Every working public block in
the file declares `read` alone (`ParticipatoryBudget`, `PublicConsultation`,
`BoardEvaluation`) — and decidesk's own sentinel test is literally named
`testSchemasWithTheirOwnBlockStillDeclareOnlyReads`. Two signals that were
already there.

⚠️ **The asymmetry is the trap.** The **REGISTER**-level block *does* carry a
`list` key harmlessly: `Db\Register` stores `authorization` as unvalidated
JSON and has **no** `validateAuthorization()` at all. Same key, one level up,
completely different consequence — which is exactly why `list` looked safe to
copy downward.

**Verify a schema change by reading the schema back**, never by the import's
own verdict — the failure mode is a silent skip on a 200:

    GET /apps/openregister/api/objects/<register>/<slug>?_limit=1   # -> @self.query._schema
    GET /apps/openregister/api/schemas/<thatId>                     # -> version + authorization

(The `?slug=` filter on `/api/schemas` is **ignored** — it returns arbitrary
rows, so a miss there proves nothing; see
[[a-filter-on-a-non-property-matches-nothing]]. `/api/schemas` also caps at
500 rows.)

Related: [[declaring-read-only-authorization-denies-writes]],
[[or-empty-authorization-block-is-open-omission-closes]],
[[annotation-only-schema-change-never-deploys]] (bump the version or it never
deploys), [[deferred-register-import-invalidates-every-e2e]].

An expression of [[patterns]]' one lesson: **a check that did not run looks
exactly like one that passed** — here, an import that did not import.
