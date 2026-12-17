---
name: nc-tables-runs-on-itself-and-grows-only-on-api-v2
description: "Ruben's design rules for the buildiq-to-Nextcloud-Tables parity work: Tables depends on the server only, every new capability lands on api/2, api/1 stays frozen, everything goes upstream and stays backwards compatible."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: a82dd860-d5ce-4378-8991-b01ecd628a35.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Rules Ruben set or confirmed on 8 Oct 2026 while planning buildiq parity in the ConductionNL/tables fork (plan docs on PR #6, `docs/project/`):

- **Tables runs on itself.** It CANNOT and MUST NOT depend on another app (no OpenRegister, no nextcloud-vue at runtime, no Deck, Talk, Forms, Analytics classes). New column types only for things the server itself offers through `OCP` (users, groups, files, system tags, comments, shares, calendar and contacts via dav). Other apps integrate by registering into hooks Tables publishes (the Flow model: the app provides the integration point). Tables reaching `OCA\Circles` directly is an existing exception to raise with Nextcloud, not a pattern to copy.
- **Everything new on `api/2`.** Three APIs exist: `api/1` OCS (40 routes), `api/2` OCS (~36 routes, NO rows endpoint), and ~48 internal `/apps/tables/...` routes the frontend uses that are not in OpenAPI. Decision wanted (P16): no new internal route ever, frontend store points at `api/2`, internal routes retire in 2.0.
- **`api/1` is frozen.** Nextcloud Analytics, Nextcloud Forms, the n8n node and integriq consume it, so response shapes never change; new behaviour comes as new routes or parameters with defaults.
- **Everything goes upstream** (that is the point of the project) and **everything is backwards compatible**. Fork work counts as a proposal until merged in nextcloud/tables. Customers such as Schleswig-Holstein run their own apps on Tables.
- `format` on columns is a proposal (folds in the regex validation, adds email, phone, postal code etc.), not an open question. Delete behaviour of relation and file cells is property configuration.
- Tables already HAS a relation column type (Ruben had to correct this); the gap is inverse lookup and `extend`, not relations themselves.

**Why:** the goal is to land the builder in Nextcloud Tables itself; any dependency or third API surface would be refused upstream or create drift.
**How to apply:** check every Tables design or code change against these rules before proposing it; mark fork-only behaviour as proposed in docs.

Related: a private note, [[nextcloud-ai-contribution-policy]]
