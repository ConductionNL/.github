---
name: openbuild-v2-channels-parsed-then-discarded
description: "OpenBuild app-repo v2 — publish/fetch/parse all carry the four channels, but BOTH install paths read only slug+manifest and discard them; 4th instance of one-half-of-a-round-trip"
metadata:
  node_type: memory
  type: project
  originSessionId: 038e66ae-f811-4fb6-a5e4-37f9de685447
  modified: 2026-08-01T19:23:18.464Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

**2026-08-01.** OpenBuild app-repo **format v2** adds four channels — `dataRegisters/`,
`connectors/`, `automations/`, `skills/`. Serializer emits them, parser reads them,
and (after openbuild#80) the fetcher fetches them. **No install path applies them.**

Proven with a positive control (essential — see [[spec-wording-a-noop-satisfies]]):

- control: `$template['manifest']` / `['version']` → **7 hits** (grep works)
- `$template['connectors'|'automations'|'skills']` outside parser/serializer/catalog → **0**
- `dataRegisters` → 3 files, but ALL are the **export/zip** path
  (`ExportService`, `DataRegisterExportBundler`, `RunExportJob`) reading
  `Application.dataRegisters` **bindings**, never a parsed repo template.

Both entry points confirmed by reading their bodies:
- `GitHubAppSyncService::pull()` — persists a draft Version of `manifest` + companion
  schemas only.
- `ApplicationsController::installFromTemplateArray()` (used by `ShopController::githubInstall()`)
  — reads exactly `$template['slug']` and `$template['manifest']`.

🔑🔥 **This is the FOURTH instance in one workstream of extending one half of a round
trip and leaving the other behind** — serializer without register.d binding; publish
without install-side aux files; parser without fetcher; now fetch+parse without apply.
**Publish looked perfect from the publish side every time**, because the publishing
half is the half that got extended. When a format grows a new channel, the checklist is
serialize → **bind** → push → **fetch** → parse → **APPLY**, and the last step is the
one that keeps getting skipped because everything upstream of it goes green.

⚠️ Consequence: installing `buildiq-spectr` / `buildiq-hydra` today yields an app with
its manifest and nothing that makes it run — no registers, no connectors, no skills —
and **reports success**. Exactly the "fully working apps at our exposal" goal, unmet.

⚠️ Also found: **openbuild has no `vendor/` checked out**, so the local 40-gate suite
**silently skips phpstan entirely** — "40/40 GREEN" meant "phpstan did not run".
CI is the first place it fires. A pre-existing level-5 error sat on `development`
(`collectConnectors()` docblock omitted `missingCount`). See [[quality-tooling]].

Related: [[manifest-widgetkey-phantom-and-renderer-bypass]] (same green-but-dead
shape), [[api-green-is-not-ui-green]].
