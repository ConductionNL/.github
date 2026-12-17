---
name: consultations-multiselect-and-reactions-table
description: Consultations multi-select type dropdown (nc-vue CnIndexPage/CnQuickFilterBar) + reactions table moved to detail main body + dropped count fields
metadata:
  node_type: memory
  type: project
  originSessionId: ae0cf3a4-034c-44bf-a690-aa6f82212036
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Two shipped changes (live-verified on :8080, 2026-06-24), open as PRs:

**nc-vue PR #40 → beta** (`feature/quickfilter-dropdown-multiselect`): config-driven quick filters on
`type:index` pages, backward-compatible (defaults = single-select chips).
- `CnQuickFilterBar`: `mode` ('chips'|'dropdown' → single NcSelect, empty-filter "All" tab dropped),
  `multiple` (selection via `selectedIndices` array prop + `update:selected-indices` event).
- `CnIndexPage`: `quickFilterMode` + `quickFilterMultiple` props; `useSelfFetchList.unionFilterMaps()`
  collapses same-field values to an array → `buildQueryString` emits `field[]=a&field[]=b` (OR/IN).
- Manifest schema (`app-manifest.schema.json`) + 5 unit tests + docs/generated-partials.
- Landed via a FRESH CLONE of nc-vue `beta` (it's a git submodule — worktrees cross-wire; live tree was
  on WIP `feat/dashboard-embeddable` with 46 dirty files). Live env builds nc-vue from SOURCE alias
  (`apps alias nc-vue→../nextcloud-vue/src`), so the live working-tree edit was what got verified.

**decidesk PR #93 → development** (`feature/consultations-multiselect-and-reactions-table`):
- Consultations list: `quickFilterMode:dropdown` + `quickFilterMultiple:true` (ORs consultationTypes);
  dropped `submissionCount` column. (manifest.d/citizen-participation.json)
- Consultation detail: reactions moved off the sidebar tab onto the MAIN body as a `relatedCollections`
  table (CnDetailPage), scoped via `{"_relations.public-consultation":"@objectId"}`.
  `ConsultationReactionsTab` kept for the hub-wide Moderation queue.
- Schema: dropped denormalized `submissionCount` + `ideaCount` integers from PublicConsultation (the
  existing `reactions` one-to-many ↔ ConsultationReaction.`consultation` many-to-one relation is the
  source of truth — both already existed in `x-openregister-relations`). Register 0.5.0→0.5.1.
- `ReactionIntakeService`: removed `incrementSubmissionCount` + dead `resolveConsultationId`.
- info.xml 0.3.3→0.3.4.

**Gotchas learned:**
- OpenRegister object API ORs multiple values via `field[]=a&field[]=b` (CSV `field=a,b` does NOT work).
- `CnDetailPage.config.relatedCollections[]` renders a titled CnObjectListWidget TABLE on the main body,
  resolving `@objectId`/`@object.<field>` tokens via the `cnObjectContext` inject. Use it for related
  object tables instead of a bespoke tab component.
- Dropping a schema field needs a register RE-IMPORT to clear it from the Data widget (schema-driven):
  bump `decidesk_register.json` info.version, sync into container, `occ maintenance:repair`. The repair
  left maintenance mode ON → 503; clear with `occ maintenance:mode --off`.
- **Dependency:** decidesk #93's dropdown needs nc-vue #40 merged + released first (production consumes
  the published @conduction/nextcloud-vue package; dev uses the source alias).

Pre-existing unrelated console error on the consultation/decision detail: `metadataSource` reads
`@self` of undefined (bundled nc-vue generic-detail metadata computed) — not from this work.

## Fleet rollout (2026-06-24) — both PRs #40 + #93 MERGED
- nc-vue #40 merged to beta → auto-released; `beta` dist-tag now `1.0.0-beta.133` (consumers pin
  `^1.0.0-beta.125`, caret picks it up). Capability is opt-in + backward-compatible — no other app
  changes unless its manifest sets quickFilterMode/quickFilterMultiple.
- **Lockfile gotcha:** decidesk's committed `package-lock.json` resolved nc-vue `beta.125` (pre-feature),
  so a prod `npm ci` would ship WITHOUT the dropdown. Fixed: decidesk **PR #94** bumps the lock to
  `beta.133` (package.json caret unchanged; diff scoped to the one nc-vue entry). Needed
  `--min-release-age=0` to beat the `.npmrc` `min-release-age=1` (24h) cooldown — the .npmrc comment
  sanctions this per-install override for fresh @conduction releases (else self-resolves via dependabot
  in ~24h). Same lock-bump pattern applies to any consumer that needs a fresh @conduction beta before it ages out.
- **Adoption survey:** only procest + softwarecatalog also use quickFilters — both have 4
  mutually-exclusive STATUS filters → chips are the right UX; NO dropdown rollout warranted there.
- **Convention:** **ADR-044** (related-collections placement: primary children → main-body
  `relatedCollections` table; leaf integrations → registry sidebar tabs; cross-object queues → hub
  pages) — hydra PR #51 **MERGED/accepted** 2026-06-24. Codifies the reactions tab→body move.
- **Lockfile bump (decidesk PR #94) MERGED** → dev now resolves nc-vue beta.133 (dropdown ships in prod).

## Fleet ADR-044 conformance audit (2026-06-24)
Read every component-based detail sidebar tab across the 5 apps that use them (~40 components). Fleet is
**already largely conformant** — the "justified" buckets (leaf integration / bespoke interaction /
secondary-context / widget) cover almost everything.
- decidesk, procest, softwarecatalog: **0 violations**.
- **openbuild ExportJobsTab**: agent flagged it, but on close read it's **JUSTIFIED** (live status polling
  `setInterval(fetchJobs,2000)` + an export-trigger dialog — a plain `relatedCollections` table would
  regress both). Did NOT migrate. Lesson: verify agent "violation" findings against the component code.
- **zaakafhandelapp**: ZaakDetail's 7 tabs are 29-line STUBS. Taken/Rollen/Besluiten/Resultaten should be
  **built as `relatedCollections`** (not stub CnDataTable tabs); Statussen=timeline+CTA (keep as tab);
  Berichten/Documenten decide at build (klantcontact log / Files-leaf). Filed
  **zaakafhandelapp issue #26** with this guidance (build-time, no migration since unbuilt).
Net: adopting ADR-044 required **0 migrations of built code** — only steers the zaak stubs.
